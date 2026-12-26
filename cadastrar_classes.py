"""Cadastra os níveis, as classes e as trilhas em dados/ordem.db.

As tabelas estão explicadas em docs/tabelas.md. O que a classe dá (habilidades,
poderes e proficiências) entra em cadastrar_ganhos.py, porque depende dos poderes.

Pode rodar de novo sem medo: só insere o que falta.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_pericias
from banco import BANCO, conectar, inserir
from classes import CLASSES, TRILHAS

# Nível 1 é NEX 5%, e assim por diante até o 20, que é 99%. O 0 é quem não tem treinamento.
NIVEIS = [(nivel, 99 if nivel == 20 else nivel * 5) for nivel in range(21)]

TABELAS = [
    """
    CREATE TABLE IF NOT EXISTS niveis (
        nivel  INTEGER PRIMARY KEY CHECK (nivel BETWEEN 0 AND 20),
        nex    INTEGER NOT NULL UNIQUE CHECK (nex BETWEEN 0 AND 99)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS classes (
        id                      INTEGER PRIMARY KEY,
        nome                    TEXT NOT NULL UNIQUE,
        descricao               TEXT NOT NULL,
        progride_por            TEXT NOT NULL CHECK (progride_por IN ('NEX', 'estágio', 'não progride')),
        pv_inicial              INTEGER NOT NULL CHECK (pv_inicial >= 1),
        pv_ao_subir             INTEGER CHECK (pv_ao_subir >= 0),
        pe_inicial              INTEGER NOT NULL CHECK (pe_inicial >= 0),
        pe_ao_subir             INTEGER CHECK (pe_ao_subir >= 0),
        san_inicial             INTEGER NOT NULL CHECK (san_inicial >= 0),
        san_ao_subir            INTEGER CHECK (san_ao_subir >= 0),
        pd_inicial              INTEGER CHECK (pd_inicial >= 0),
        pd_ao_subir             INTEGER CHECK (pd_ao_subir >= 0),
        soma_atributo_ao_subir  INTEGER NOT NULL DEFAULT 0 CHECK (soma_atributo_ao_subir IN (0, 1)),
        pericias_a_escolher     INTEGER NOT NULL CHECK (pericias_a_escolher >= 0),
        pericias_por_grau       INTEGER CHECK (pericias_por_grau >= 0),
        pontos_de_atributo      INTEGER NOT NULL CHECK (pontos_de_atributo >= 0),
        CHECK ((progride_por = 'não progride') = (pv_ao_subir IS NULL)),
        CHECK ((progride_por = 'não progride') = (pe_ao_subir IS NULL)),
        CHECK ((progride_por = 'não progride') = (san_ao_subir IS NULL)),
        CHECK (pd_ao_subir IS NULL OR (pd_inicial IS NOT NULL AND progride_por <> 'não progride')),
        CHECK (soma_atributo_ao_subir = 0 OR progride_por <> 'não progride')
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS classe_pericias (
        classe_id      INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
        pericia_id     INTEGER NOT NULL REFERENCES pericias (id),
        ou_pericia_id  INTEGER REFERENCES pericias (id) CHECK (ou_pericia_id <> pericia_id),
        PRIMARY KEY (classe_id, pericia_id)
    ) STRICT, WITHOUT ROWID
    """,
    # 22 é a perícia Profissão, a única que se divide em profissões.
    """
    CREATE TABLE IF NOT EXISTS trilhas (
        id                  INTEGER PRIMARY KEY,
        nome                TEXT NOT NULL UNIQUE,
        descricao           TEXT NOT NULL,
        classe_id           INTEGER NOT NULL REFERENCES classes (id),
        pericia_exigida_id  INTEGER REFERENCES pericias (id),
        profissao_exigida   TEXT CHECK (profissao_exigida IS NULL OR pericia_exigida_id IS 22),
        sofre_alteracoes    INTEGER NOT NULL DEFAULT 0 CHECK (sofre_alteracoes IN (0, 1)),
        regra_especial      TEXT
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS trilhas_por_classe ON trilhas (classe_id)",
    # Deixa a ficha exigir que a trilha seja da classe do personagem.
    "CREATE UNIQUE INDEX IF NOT EXISTS trilha_da_classe ON trilhas (id, classe_id)",
]


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta, tudo ou nada, e devolve quantas linhas entraram em cada tabela."""
    cadastrar_pericias.cadastrar(banco)
    novos = {"niveis": 0, "classes": 0, "classe_pericias": 0, "trilhas": 0}

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)

        def existentes(tabela, coluna="id"):
            return {i for (i,) in conexao.execute(f"SELECT {coluna} FROM {tabela}")}

        def novo(tabela, linha):
            novos[tabela] += 1
            inserir(conexao, tabela, linha)

        pericias = dict(conexao.execute("SELECT nome, id FROM pericias"))
        ja = existentes("niveis", "nivel")
        for nivel, nex in NIVEIS:
            if nivel not in ja:
                novo("niveis", {"nivel": nivel, "nex": nex})

        ja = existentes("classes")
        for classe in CLASSES:
            if classe["id"] in ja:
                continue
            novo("classes", {k: v for k, v in classe.items() if k not in ("pericias", "proficiencias", "ganhos")})
            for pericia in classe["pericias"]:
                nome, ou = (pericia, None) if isinstance(pericia, str) else pericia
                novo("classe_pericias", {"classe_id": classe["id"], "pericia_id": pericias[nome],
                                         "ou_pericia_id": pericias[ou] if ou else None})

        ja = existentes("trilhas")
        id_classe = {classe["nome"]: classe["id"] for classe in CLASSES}
        for trilha in TRILHAS:
            if trilha["id"] not in ja:
                exigida = trilha.get("pericia_exigida")
                novo("trilhas", {k: v for k, v in trilha.items() if k not in ("classe", "pericia_exigida")}
                     | {"classe_id": id_classe[trilha["classe"]],
                        "pericia_exigida_id": pericias[exigida] if exigida else None})
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
