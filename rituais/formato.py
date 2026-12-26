"""Como cada ritual é escrito nos arquivos desta pasta, e como ele vira linhas do banco.

A forma básica vem completa. As avançadas dizem só o que muda, como no livro, e o
resto é copiado: da básica ou, com como="discente", da discente. No banco, cada
forma fica completa.

Depois da descrição vêm as rolagens e os efeitos. Se uma forma avançada traz alguma
rolagem, elas trocam todas as copiadas. O mesmo vale para os efeitos. Para ficar sem
nenhuma, use sem="rolagens", sem="efeitos" ou sem="tudo".

resistencia é o teste do alvo e o que acontece se ele passar: ("Vontade", "anula").
"""

from poderes import efeitos as dos_poderes
from poderes.efeitos import TESTES_DE_RESISTENCIA
from poderes.requisitos import ID_PERICIA

FISICOS = ("balístico", "corte", "impacto", "perfuração")
A_ESCOLHA = "à escolha"


def _rolagem(o_que, dados, opcoes):
    return [{"o_que": o_que, "dados": dados} | opcoes]


def dano(dados, tipo_de_dano, **opcoes):
    """opcoes: mais, vezes, outra_metade, resultado, quando e opcao."""
    return _rolagem("dano", dados, {"tipo_de_dano": tipo_de_dano} | opcoes)


def cura(dados, **opcoes):
    return _rolagem("cura", dados, opcoes)


def pv_temporarios(dados=None, **opcoes):
    return _rolagem("PV temporários", dados, opcoes)


def _efeitos(linhas):
    return [{"valor" if campo == "valor_fixo" else campo: valor for campo, valor in linha.items()} for linha in linhas]


def soma(alvos, valor, **opcoes):
    """opcoes: situacao e opcao. Os alvos são escritos como em poderes/efeitos.py."""
    return _efeitos(dos_poderes.soma(alvos, valor, **opcoes))


def dado(alvos, quantidade, **opcoes):
    return _efeitos(dos_poderes.dado(alvos, quantidade, **opcoes))


def resiste(tipos, valor, **opcoes):
    """Resistência a dano."""
    return _efeitos(dos_poderes.resiste(tipos, valor, **opcoes))


def define(alvos, valor, **opcoes):
    return _efeitos(dos_poderes.define(alvos, valor, **opcoes))


def _separar(partes):
    linhas = [linha for parte in partes for linha in parte]
    return [x for x in linhas if "o_que" in x], [x for x in linhas if "operacao" in x]


def basica(execucao, alcance, em_que, duracao, descricao, *partes, onde="alvo", rodadas=None, resistencia=None):
    rolagens, efeitos = _separar(partes)
    return {"execucao": execucao, "alcance": alcance, "onde": onde, "em_que": em_que, "duracao": duracao,
            "rodadas": rodadas, "resistencia": resistencia, "descricao": descricao, "rolagens": rolagens,
            "efeitos": efeitos}


def muda(pe_a_mais, descricao, *partes, circulo=None, afinidade=False, como="básica", sem=None, **campos):
    """circulo e afinidade são o que a forma exige. campos: os mesmos nomes de basica()."""
    rolagens, efeitos = _separar(partes)
    if "duracao" in campos:
        campos.setdefault("rodadas", None)
    if rolagens or sem in ("rolagens", "tudo"):
        campos["rolagens"] = rolagens
    if efeitos or sem in ("efeitos", "tudo"):
        campos["efeitos"] = efeitos
    return campos | {"como": como, "pe_a_mais": pe_a_mais, "descricao": descricao, "exige_circulo": circulo,
                     "exige_afinidade": int(afinidade)}


def ritual(id_, nome, circulo, elemento, descricao, basica, discente=None, verdadeira=None):
    """O ritual com as formas já completas."""
    formas = {"básica": {"pe_a_mais": 0, "exige_circulo": None, "exige_afinidade": 0} | basica}
    for forma, mudancas in (("discente", discente), ("verdadeira", verdadeira)):
        if mudancas:
            mudancas = dict(mudancas)
            formas[forma] = formas[mudancas.pop("como")] | mudancas
    return {"id": id_, "nome": nome, "circulo": circulo, "elemento": elemento, "descricao": descricao,
            "formas": formas}


def linha_da_forma(forma: dict) -> dict:
    """As colunas de ritual_formas, com a resistência no ID da perícia."""
    pericia, se_resistir = forma["resistencia"] or (None, None)
    if pericia not in (None, *TESTES_DE_RESISTENCIA):
        raise ValueError(f"{pericia} não é teste de resistência")
    linha = {campo: valor for campo, valor in forma.items() if campo not in ("resistencia", "rolagens", "efeitos")}
    return linha | {"resistencia_id": ID_PERICIA[pericia] if pericia else None, "se_resistir": se_resistir}
