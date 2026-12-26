"""Cadastra o que cada classe e o NEX dão ao personagem, em dados/ordem.db.

As tabelas estão explicadas em docs/tabelas.md.

Pode rodar de novo sem medo: só insere o que falta. Se uma classe já tem linhas
em uma destas tabelas, as linhas dela naquela tabela não são mexidas.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_poderes
from banco import BANCO, conectar, inserir
from classes import CLASSES, ESCOLHER
from poderes import alteracoes, classe as poderes_de_classe

TABELAS = [
    """
    CREATE TABLE IF NOT EXISTS classe_proficiencias (
        classe_id  INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
        alvo_id    INTEGER NOT NULL REFERENCES alvos (id),
        PRIMARY KEY (classe_id, alvo_id)
    ) STRICT, WITHOUT ROWID
    """,
    """
    CREATE TABLE IF NOT EXISTS classe_poderes (
        classe_id  INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
        poder_id   INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        PRIMARY KEY (classe_id, poder_id)
    ) STRICT, WITHOUT ROWID
    """,
    "CREATE INDEX IF NOT EXISTS classes_por_poder ON classe_poderes (poder_id)",
    """
    CREATE TABLE IF NOT EXISTS classe_ganhos (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        classe_id  INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
        nex        INTEGER REFERENCES niveis (nex),
        estagio    INTEGER CHECK (estagio BETWEEN 1 AND 5),
        ganho      TEXT NOT NULL CHECK (ganho IN ('habilidade', 'escolher poder')),
        poder_id   INTEGER REFERENCES poderes (id),
        UNIQUE (classe_id, nex, poder_id),
        UNIQUE (classe_id, estagio, poder_id),
        CHECK ((nex IS NULL) <> (estagio IS NULL)),
        CHECK ((ganho = 'habilidade') = (poder_id IS NOT NULL))
    ) STRICT
    """,
    """CREATE UNIQUE INDEX IF NOT EXISTS uma_escolha_por_vez ON classe_ganhos (classe_id, coalesce(nex, -estagio))
       WHERE poder_id IS NULL""",
    "CREATE INDEX IF NOT EXISTS ganhos_por_poder ON classe_ganhos (poder_id) WHERE poder_id IS NOT NULL",
    """
    CREATE TABLE IF NOT EXISTS exposicao_ganhos (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        nex       INTEGER NOT NULL REFERENCES niveis (nex),
        ganho     TEXT NOT NULL CHECK (ganho IN ('escolher elemento', 'alteração')),
        poder_id  INTEGER UNIQUE REFERENCES poderes (id),
        CHECK ((ganho = 'alteração') = (poder_id IS NOT NULL))
    ) STRICT
    """,
    "CREATE UNIQUE INDEX IF NOT EXISTS uma_escolha_de_elemento ON exposicao_ganhos (ganho) WHERE poder_id IS NULL",
    # A tabela de progressão do livro, montada toda vez que é lida.
    """
    CREATE VIEW IF NOT EXISTS classe_progressao AS
    WITH avancos AS (
        SELECT poder_id, a_partir_do_nex AS nex, nome AS melhora FROM poder_usos WHERE a_partir_do_nex IS NOT NULL
        UNION ALL
        SELECT e.poder_id, e.a_partir_do_nex, a.nome || ' ' || coalesce(e.valor_fixo, e.mais_dados)
        FROM poder_efeitos e JOIN alvos a ON a.id = e.alvo_id WHERE e.a_partir_do_nex IS NOT NULL
    ),
    linhas AS (
        SELECT g.classe_id, g.nex, g.estagio, coalesce(p.nome, g.ganho) AS ganho, g.poder_id
        FROM classe_ganhos g LEFT JOIN poderes p ON p.id = g.poder_id
        UNION ALL
        SELECT DISTINCT t.classe_id, p.ganho_no_nex, p.ganho_no_estagio, 'poder da trilha', NULL
        FROM poderes p JOIN trilhas t ON t.id = p.trilha_id
        UNION ALL
        SELECT DISTINCT g.classe_id, v.nex, NULL, p.nome || ' melhora: ' || v.melhora, p.id
        FROM classe_ganhos g JOIN poderes p ON p.id = g.poder_id JOIN avancos v ON v.poder_id = p.id
        WHERE v.nex > g.nex
    )
    SELECT l.classe_id, c.nome AS classe, l.nex, n.nivel, l.estagio, l.ganho, l.poder_id
    FROM linhas l JOIN classes c ON c.id = l.classe_id LEFT JOIN niveis n ON n.nex = l.nex
    ORDER BY l.classe_id, l.nex, l.estagio, l.poder_id
    """,
]


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta, tudo ou nada, e devolve quantas linhas entraram em cada tabela."""
    cadastrar_poderes.cadastrar(banco)
    novos = {"classe_proficiencias": 0, "classe_poderes": 0, "classe_ganhos": 0, "exposicao_ganhos": 0}

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)

        def classes_com_linhas(tabela):
            return {i for (i,) in conexao.execute(f"SELECT DISTINCT classe_id FROM {tabela}")}

        def novo(tabela, linha):
            novos[tabela] += 1
            inserir(conexao, tabela, linha)

        alvos = dict(conexao.execute("SELECT codigo, id FROM alvos"))
        tipos = dict(conexao.execute("SELECT id, tipo FROM poderes"))
        com_prof, com_poderes, com_ganhos = map(
            classes_com_linhas, ("classe_proficiencias", "classe_poderes", "classe_ganhos"))

        for classe in CLASSES:
            if classe["id"] not in com_prof:
                for codigo in classe["proficiencias"]:
                    novo("classe_proficiencias", {"classe_id": classe["id"], "alvo_id": alvos[codigo]})
            if classe["id"] not in com_poderes:
                for poder in poderes_de_classe.PODERES:
                    if classe["nome"] in poder["classes"]:
                        novo("classe_poderes", {"classe_id": classe["id"], "poder_id": poder["id"]})
            if classe["id"] not in com_ganhos:
                quando = "estagio" if classe["progride_por"] == "estágio" else "nex"
                for momento, ganho in sorted(classe["ganhos"], key=lambda g: (g[0], str(g[1]))):
                    poder_id = None if ganho == ESCOLHER else ganho
                    if poder_id and tipos[poder_id] != "habilidade":
                        raise ValueError(f"{classe['nome']} ganha o poder {poder_id}, que não é habilidade de classe")
                    novo("classe_ganhos", {"classe_id": classe["id"], quando: momento, "poder_id": poder_id,
                                           "ganho": "habilidade" if poder_id else ESCOLHER})

        existentes = {i for (i,) in conexao.execute("SELECT poder_id FROM exposicao_ganhos")}
        exposicao = [(50, "escolher elemento", None)] + [
            (poder["nex"], "alteração", poder["id"]) for poder in alteracoes.PODERES]
        for nex, ganho, poder_id in sorted(exposicao, key=lambda e: e[0]):
            if poder_id not in existentes:
                novo("exposicao_ganhos", {"nex": nex, "ganho": ganho, "poder_id": poder_id})
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
