"""Cria conteúdo próprio da mesa. Depois de criado, ele funciona como o do livro.

Os ids começam em 10000. Os do livro ficam abaixo disso, então um lançamento oficial
nunca disputa o id com algo da mesa, e rodar cadastrar_tudo.py não mexe no que está aqui.

O que cada coisa faz é escrito com as mesmas funções dos arquivos do livro:

    from poderes import efeitos as p      # p.soma("defesa", 2), p.treina("Luta"), p.usa(2, ...)
    from poderes import requisitos as r   # r.atributo("FOR", 2), r.treinado("Luta"), r.nex(30)
    from rituais import formato as f      # f.basica(...), f.muda(...), f.soma("defesa", 5)
    from itens import formato as i        # i.sempre(i.soma("defesa", 2)), i.arma(...)

    with closing(conectar()) as conexao, conexao:
        criar_poder(conexao, "Couraça", "geral", "Pele dura.", p.soma("defesa", 4), requisitos=[r.atributo("VIG", 2)])
        criar_item(conexao, "Lâmina do Avô", "arma", "Uma espada velha.", i.sempre(i.soma("ataque", 1)),
                   arma=i.arma("simples", "uma mão", "corpo a corpo", "1d8", "corte"))

Para mudar um número só de um personagem ou de um item dele, use ajustar() em personagens.py.
"""

import re
import sqlite3
from contextlib import contextmanager

from banco import inserir
from cadastrar_itens import Nomes, inserir_item, inserir_modificacao
from cadastrar_poderes import inserir_efeitos, separar_usos
from cadastrar_rituais import inserir_formas
from itens import formato as formato_dos_itens
from personagens import _id
from rituais.formato import ritual as montar_ritual

PRIMEIRO_ID = 10_000
TABELAS = ("condicoes", "itens", "modificacoes", "origens", "pericias", "poderes", "rituais", "trilhas")


def _novo_id(conexao: sqlite3.Connection, tabela: str, id_: int | None = None) -> int:
    """O próximo id livre ou, ao refazer algo, o mesmo de antes."""
    if id_ is not None:
        return id_
    return conexao.execute(f"SELECT max(coalesce(max(id), 0) + 1, {PRIMEIRO_ID}) FROM {tabela}").fetchone()[0]


@contextmanager
def _tudo_ou_nada(conexao: sqlite3.Connection):
    conexao.execute("SAVEPOINT homebrew")
    try:
        yield lambda tabela, linha: inserir(conexao, tabela, linha)
    except BaseException:
        conexao.execute("ROLLBACK TO homebrew")
        conexao.execute("RELEASE homebrew")
        raise
    conexao.execute("RELEASE homebrew")


def criar_poder(conexao: sqlite3.Connection, nome: str, tipo: str, descricao: str, *efeitos, requisitos=(), escolhas=(),
                classes=(), trilha: str | int | None = None, itens=(), id_: int | None = None, **campos) -> int:
    """Devolve o id do poder.

    tipo: 'geral', 'origem', 'classe', 'habilidade', 'paranormal', 'trilha', 'alteração' ou 'extra', que é o que se
    ganha fora das vagas da classe, como uma vantagem ou um poder de divisão.
    escolhas: o que ele pergunta, como ("arma", "simples"). classes: quem pode escolher um poder de classe.
    itens: os que entram na ficha sozinhos com o poder, como garras. Crie antes, com modo="no corpo" e espacos=0.
    campos: elemento, repetivel, afinidade, e ganho_no_nex ou ganho_no_estagio em um poder de trilha.
    """
    poder_id = _novo_id(conexao, "poderes", id_)
    linha = {"id": poder_id, "nome": nome, "tipo": tipo, "descricao": descricao,
             "trilha_id": None if trilha is None else _id(conexao, "trilhas", trilha)} | campos
    linha |= {requisito["coluna"]: requisito["valor"] for requisito in requisitos if "coluna" in requisito}
    with _tudo_ou_nada(conexao) as novo:
        novo("poderes", linha)
        for escolha, regra in escolhas:
            novo("poder_escolhas", {"poder_id": poder_id, "escolha": escolha, "regra": regra})
        for requisito in requisitos:
            if "tabela" in requisito:
                novo(requisito["tabela"], {k: v for k, v in requisito.items() if k != "tabela"} | {"poder_id": poder_id})
        for classe in classes:
            novo("classe_poderes", {"classe_id": _id(conexao, "classes", classe), "poder_id": poder_id})
        for item in itens:
            novo("poder_itens", {"poder_id": poder_id, "item_id": _id(conexao, "itens", item)})
        inserir_efeitos(novo, poder_id, *separar_usos(nome, efeitos))
    return poder_id


def criar_origem(conexao: sqlite3.Connection, nome: str, descricao: str, poder: str | int, pericias=(), *, escolher: int = 0,
                 regra: str | None = None, id_: int | None = None) -> int:
    """poder: um poder do tipo 'origem' que ainda não seja de outra. pericias: os nomes, como em origens.py."""
    if isinstance(poder, str):
        achado = conexao.execute("SELECT id FROM poderes WHERE tipo = 'origem' AND nome = ?", (poder,)).fetchone()
        if not achado:
            raise ValueError(f"não existe poder de origem chamado {poder!r}")
        poder = achado[0]
    origem_id = _novo_id(conexao, "origens", id_)
    with _tudo_ou_nada(conexao) as novo:
        novo("origens", {"id": origem_id, "nome": nome, "descricao": descricao, "poder_id": poder, "pericias_a_escolher": escolher,
                         "regra_da_escolha": regra or ("à sua escolha" if escolher else None)})
        for texto in pericias:
            pericia, profissao = re.fullmatch(r"(.+?)(?: \((.+)\))?", texto).groups()
            novo("origem_pericias", {"origem_id": origem_id, "pericia_id": _id(conexao, "pericias", pericia), "profissao": profissao})
    return origem_id


def criar_trilha(conexao: sqlite3.Connection, nome: str, classe: str | int | None, descricao: str, *, pericia_exigida: str | None = None,
                 id_: int | None = None, **campos) -> int:
    """Sem classe, serve para qualquer uma que avance por NEX.

    Os poderes entram depois, com criar_poder(..., 'trilha', ..., trilha=nome, ganho_no_nex=10).
    """
    trilha_id = _novo_id(conexao, "trilhas", id_)
    inserir(conexao, "trilhas", {
        "id": trilha_id, "nome": nome, "descricao": descricao,
        "classe_id": None if classe is None else _id(conexao, "classes", classe),
        "pericia_exigida_id": _id(conexao, "pericias", pericia_exigida) if pericia_exigida else None} | campos)
    return trilha_id


def criar_ritual(conexao: sqlite3.Connection, nome: str, circulo: int, elemento: str, descricao: str, basica: dict,
                 discente: dict | None = None, verdadeira: dict | None = None, *, id_: int | None = None) -> int:
    """basica vem de basica(), e as outras duas, de muda(), de rituais/formato.py."""
    ritual = montar_ritual(_novo_id(conexao, "rituais", id_), nome, circulo, elemento, descricao, basica, discente, verdadeira)
    with _tudo_ou_nada(conexao) as novo:
        novo("rituais", {campo: valor for campo, valor in ritual.items() if campo != "formas"})
        inserir_formas(novo, ritual)
    return ritual["id"]


def criar_item(conexao: sqlite3.Connection, nome: str, tipo: str, descricao: str, *habilidades, id_: int | None = None, **campos) -> int:
    """campos: categoria, espacos, modo, arma, municao, protecao, elemento... como em item(), de itens/formato.py."""
    item = formato_dos_itens.item(_novo_id(conexao, "itens", id_), nome, tipo, descricao, *habilidades, **campos)
    with _tudo_ou_nada(conexao):
        inserir_item(conexao, Nomes(conexao), item)
    return item["id"]


def criar_modificacao(conexao: sqlite3.Connection, nome: str, cabe_em: str, descricao: str, *habilidades, id_: int | None = None,
                      **campos) -> int:
    """cabe_em: 'arma', 'proteção', 'qualquer item'... Com elemento, é uma maldição."""
    modificacao = formato_dos_itens.modificacao(_novo_id(conexao, "modificacoes", id_), nome, cabe_em, descricao, *habilidades, **campos)
    with _tudo_ou_nada(conexao):
        inserir_modificacao(conexao, Nomes(conexao), modificacao)
    return modificacao["id"]


def criar_condicao(conexao: sqlite3.Connection, nome: str, descricao: str, *, tipo: str | None = None,
                   vira: str | int | None = None, id_: int | None = None) -> int:
    condicao_id = _novo_id(conexao, "condicoes", id_)
    inserir(conexao, "condicoes", {"id": condicao_id, "nome": nome, "descricao": descricao, "tipo": tipo,
                                   "vira_id": None if vira is None else _id(conexao, "condicoes", vira)})
    return condicao_id


def criar_pericia(conexao: sqlite3.Connection, nome: str, descricao: str, atributo: str, *, somente_treinada: bool = False,
                  sofre_carga: bool = False, usa_kit: bool = False) -> int:
    """Entra também nos personagens que já existem.

    Para mudar esta perícia, o alvo é o id dela em um poder ou ritual, e 'pericia_<id>' em um item ou ajuste.
    """
    pericia_id = max(_novo_id(conexao, "pericias"), _novo_id(conexao, "alvos"))
    with _tudo_ou_nada(conexao) as novo:
        novo("pericias", {"id": pericia_id, "nome": nome, "descricao": descricao, "atributo_padrao": atributo,
                          "somente_treinada": int(somente_treinada), "sofre_carga": int(sofre_carga), "usa_kit": int(usa_kit)})
        novo("alvos", {"id": pericia_id, "codigo": f"pericia_{pericia_id}", "nome": f"Perícia: {nome}",
                       "etapa": 3, "pericia_id": pericia_id})
        conexao.execute("""INSERT INTO personagem_pericias (personagem_id, pericia_id, atributo_de_rolagem)
                           SELECT id, ?, ? FROM personagens""", (pericia_id, atributo))
    return pericia_id


def apagar(conexao: sqlite3.Connection, tabela: str, id_: int) -> None:
    """Apaga algo criado aqui. O banco recusa se algum personagem ou outra regra ainda usa."""
    if tabela not in TABELAS or id_ < PRIMEIRO_ID:
        raise ValueError("só dá para apagar o que foi criado aqui")
    with _tudo_ou_nada(conexao):
        if tabela == "pericias":
            conexao.execute("DELETE FROM personagem_pericias WHERE pericia_id = ?", (id_,))
            conexao.execute("DELETE FROM alvos WHERE pericia_id = ?", (id_,))
        if not conexao.execute(f"DELETE FROM {tabela} WHERE id = ?", (id_,)).rowcount:
            raise ValueError(f"não existe {id_} em {tabela}")
