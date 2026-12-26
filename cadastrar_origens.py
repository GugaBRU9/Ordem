"""Cadastra as origens, com o poder e as perícias de cada uma, em dados/ordem.db.

As tabelas estão explicadas em docs/tabelas.md.

Pode rodar de novo sem medo: só entram as origens que faltam. Uma origem que já
está no banco não é mexida, nem as perícias dela.
"""

import re
from contextlib import closing
from pathlib import Path

import cadastrar_poderes
from banco import BANCO, conectar, inserir
from origens import ORIGENS

PERICIAS_POR_ORIGEM = 2

TABELAS = [
    """
    CREATE TABLE IF NOT EXISTS origens (
        id                   INTEGER PRIMARY KEY,
        nome                 TEXT NOT NULL UNIQUE,
        descricao            TEXT NOT NULL,
        poder_id             INTEGER NOT NULL UNIQUE REFERENCES poderes (id),
        pericias_a_escolher  INTEGER NOT NULL DEFAULT 0 CHECK (pericias_a_escolher BETWEEN 0 AND 2),
        regra_da_escolha     TEXT,
        CHECK ((pericias_a_escolher = 0) = (regra_da_escolha IS NULL))
    ) STRICT
    """,
    # 22 é a perícia Profissão, a única que se divide em profissões.
    """
    CREATE TABLE IF NOT EXISTS origem_pericias (
        origem_id   INTEGER NOT NULL REFERENCES origens (id) ON DELETE CASCADE,
        pericia_id  INTEGER NOT NULL REFERENCES pericias (id),
        profissao   TEXT CHECK (profissao IS NULL OR pericia_id = 22),
        PRIMARY KEY (origem_id, pericia_id)
    ) STRICT, WITHOUT ROWID
    """,
    "CREATE INDEX IF NOT EXISTS origens_por_pericia ON origem_pericias (pericia_id)",
]


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta, tudo ou nada, e devolve quantas linhas entraram em cada tabela."""
    cadastrar_poderes.cadastrar(banco)
    novos = {"origens": 0, "origem_pericias": 0}

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)
        existentes = {i for (i,) in conexao.execute("SELECT id FROM origens")}
        poderes = dict(conexao.execute("SELECT nome, id FROM poderes WHERE tipo = 'origem'"))
        pericias = dict(conexao.execute("SELECT nome, id FROM pericias"))

        for origem in ORIGENS:
            escolher = origem.get("escolher", 0)
            if len(origem["pericias"]) + escolher != PERICIAS_POR_ORIGEM:
                raise ValueError(f"{origem['nome']} não dá {PERICIAS_POR_ORIGEM} perícias")
            if origem["id"] in existentes:
                continue
            inserir(conexao, "origens", {
                "id": origem["id"], "nome": origem["nome"], "descricao": origem["descricao"],
                "poder_id": poderes[origem["poder"]],
                "pericias_a_escolher": escolher, "regra_da_escolha": origem.get("regra"),
            })
            novos["origens"] += 1
            for texto in origem["pericias"]:
                nome, profissao = re.fullmatch(r"(.+?)(?: \((.+)\))?", texto).groups()
                inserir(conexao, "origem_pericias", {
                    "origem_id": origem["id"], "pericia_id": pericias[nome], "profissao": profissao})
                novos["origem_pericias"] += 1
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
