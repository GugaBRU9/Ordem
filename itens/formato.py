"""Como cada item, modificação e maldição é escrito nos arquivos desta pasta.

Tudo o que um item faz é uma lista de habilidades, e cada habilidade tem:
- quando ela acontece e o que custa: sempre(), ao_ativar() ou quando();
- as consequências, na ordem: soma(), dano(), cura(), condicao(), regra()...

A mesma forma serve para uma faca, uma granada, uma maldição ou um item que
sorteia o efeito. O que só o mestre pode julgar vai em regra(), em texto.
"""

FISICOS = ("balístico", "corte", "impacto", "perfuração")
RESISTENCIAS = "fortitude+reflexos+vontade"
RD_FISICA = "resistencia_balistico+resistencia_corte+resistencia_impacto+resistencia_perfuracao"


# Consequências. Todas aceitam: situacao, saiu (o resultado do sorteio), se ("passou", "falhou" ou
# "falhou por 5") e ao_resistir ("metade" ou "evita").
def muda(alvos, operacao, **campos):
    """Muda um ou mais valores da ficha. Os alvos são códigos de alvos.py, e perícia pode ir sem 'pericia_'."""
    return [{"o_que": "muda a ficha", "alvo": alvo, "operacao": operacao} | campos for alvo in alvos.split("+")]


def soma(alvos, valor, **campos):
    return muda(alvos, "somar", valor=valor, **campos)


def define(alvos, valor=None, **campos):
    return muda(alvos, "definir", valor=valor, **campos)


def multiplica(alvos, valor, **campos):
    return muda(alvos, "multiplicar", valor=valor, **campos)


def dado(alvos, quantidade, **campos):
    """Dados a mais, ou a menos, no teste."""
    return muda(alvos, "dados_no_teste", valor=quantidade, **campos)


def dano(dados, tipo_de_dano, **campos):
    return [{"o_que": "dano", "dados": dados, "tipo_de_dano": tipo_de_dano} | campos]


def cura(dados=None, **campos):
    return [{"o_que": "cura", "dados": dados} | campos]


def recupera(recurso, dados=None, **campos):
    """recurso: 'PE' ou 'Sanidade'."""
    return [{"o_que": f"recupera {recurso}", "dados": dados} | campos]


def temporarios(recurso, dados=None, **campos):
    """recurso: 'PV' ou 'PE'."""
    return [{"o_que": f"{recurso} temporários", "dados": dados} | campos]


def perde(recurso, dados=None, **campos):
    """recurso: 'PV' ou 'Sanidade'."""
    return [{"o_que": f"perde {recurso}", "dados": dados} | campos]


def condicao(nome, **campos):
    return [{"o_que": "dá condição", "condicao": nome} | campos]


def tira(nome, **campos):
    return [{"o_que": "tira condição", "condicao": nome} | campos]


def imune(condicao, **campos):
    return [{"o_que": "imunidade", "condicao": condicao} | campos]


def vulneravel(tipo_de_dano, **campos):
    return [{"o_que": "vulnerabilidade", "tipo_de_dano": tipo_de_dano} | campos]


def ritual(nome=None, **campos):
    """Sem nome, é o ritual escolhido para o item."""
    return [{"o_que": "ritual", "ritual": nome} | campos]


def poder(nome=None, **campos):
    """Sem nome, é o poder escolhido para o item."""
    return [{"o_que": "poder", "poder": nome} | campos]


def acao_a_mais(texto, **campos):
    return [{"o_que": "ação a mais", "texto": texto} | campos]


def guarda(dados=None, **campos):
    """Põe algo dentro do item."""
    return [{"o_que": "guarda", "dados": dados} | campos]


def destroi(**campos):
    return [{"o_que": "destrói o item"} | campos]


def regra(texto, **campos):
    return [{"o_que": "regra", "texto": texto} | campos]


# Habilidades
def quando(momento, *consequencias, exige_treino=None, teste=None, dt=None, quem="alvo", **campos):
    """campos: os da tabela item_habilidades. exige_treino: (perícia, grau). dt: um número ou o atributo que a define."""
    habilidade = {"quando": momento, "consequencias": [c for lista in consequencias for c in lista]} | campos
    if teste:
        habilidade |= {"teste": teste, "quem_testa": quem, "dt_fixa" if isinstance(dt, int) else "dt_atributo": dt}
    if exige_treino:
        habilidade |= {"exige_pericia": exige_treino[0], "exige_grau": exige_treino[1]}
    return habilidade


def sempre(*consequencias, **campos):
    """Vale o tempo todo em que o item está em uso."""
    return quando("em uso", *consequencias, **campos)


def ao_ativar(acao, *consequencias, **campos):
    return quando("ao ativar", *consequencias, acao=acao, **campos)


# Itens
def arma(proficiencia, empunhadura, classe, dano, tipo_de_dano, *, margem=20, multiplicador=2, alcance=None, municao=None,
         duas_maos=None, agil=False, automatica=False, arremessavel=False, soma_forca=None, conta_como_fogo=False):
    """soma_forca vazio segue a regra: só corpo a corpo e arremesso somam Força ao dano."""
    if soma_forca is None:
        soma_forca = classe in ("corpo a corpo", "arremesso")
    return {"proficiencia": proficiencia, "empunhadura": empunhadura, "classe": classe, "dano": dano,
            "dano_duas_maos": duas_maos, "tipo_de_dano": tipo_de_dano, "margem": margem, "multiplicador": multiplicador,
            "alcance": alcance, "municao": municao, "agil": int(agil), "automatica": int(automatica),
            "arremessavel": int(arremessavel), "soma_forca": int(soma_forca), "conta_como_fogo": int(conta_como_fogo)}


def item(item_id, nome, tipo, descricao, *habilidades, categoria=0, espacos=1, modo="empunhado", arma=None, municao=None,
         protecao=None, **campos):
    """municao: (qual, quanto dura, medida). protecao: (peso, Defesa). campos: os outros da tabela itens."""
    return {"id": item_id, "nome": nome, "tipo": tipo, "descricao": descricao, "categoria": categoria, "espacos": espacos,
            "modo": modo, "habilidades": habilidades, "arma": arma,
            "municao": municao and dict(zip(("municao", "dura", "medida"), municao)),
            "protecao": protecao and dict(zip(("peso", "defesa"), protecao))} | campos


def modificacao(modificacao_id, nome, cabe_em, descricao, *habilidades, **campos):
    """Com elemento, é uma maldição."""
    return {"id": modificacao_id, "nome": nome, "cabe_em": cabe_em, "descricao": descricao, "habilidades": habilidades,
            "especie": "maldição" if "elemento" in campos else "modificação"} | campos
