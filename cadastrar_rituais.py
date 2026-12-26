"""Cadastra os rituais, com formas, rolagens e efeitos, em dados/ordem.db.

As tabelas estão explicadas em docs/tabelas.md.

Pode rodar de novo sem medo: só insere o que falta, então correções feitas direto no
banco são mantidas. Formas, rolagens e efeitos entram por ritual: se ele já tem alguma
forma, nada é mexido. Os rituais de um poder também: se ele já tem algum, fica como está.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_poderes
from banco import BANCO, conectar, inserir
from cadastrar_poderes import ELEMENTOS, SIM_OU_NAO
from rituais import circulo_1, circulo_2, circulo_3, circulo_4
from rituais.dos_poderes import DOS_PODERES
from rituais.formato import linha_da_forma

FORMAS = "('básica', 'discente', 'verdadeira')"
TIPOS_DE_DANO = """('balístico', 'corte', 'impacto', 'perfuração', 'eletricidade', 'fogo', 'frio', 'químico',
                                       'veneno', 'mental', 'Conhecimento', 'Energia', 'Morte', 'Sangue', 'Medo',
                                       'o do ritual')"""

TABELAS = [
    """
    CREATE TABLE IF NOT EXISTS rituais (
        id         INTEGER PRIMARY KEY,
        nome       TEXT NOT NULL UNIQUE,
        descricao  TEXT NOT NULL,
        circulo    INTEGER NOT NULL CHECK (circulo BETWEEN 1 AND 4),
        elemento   TEXT NOT NULL CHECK (elemento IN
                       ('Conhecimento', 'Energia', 'Morte', 'Sangue', 'Medo', 'à escolha'))
    ) STRICT
    """,
    # 10, 23 e 28 são Fortitude, Reflexos e Vontade.
    f"""
    CREATE TABLE IF NOT EXISTS ritual_formas (
        ritual_id        INTEGER NOT NULL REFERENCES rituais (id) ON DELETE CASCADE,
        forma            TEXT NOT NULL CHECK (forma IN {FORMAS}),
        pe_a_mais        INTEGER NOT NULL CHECK (pe_a_mais >= 0),
        descricao        TEXT NOT NULL,
        exige_circulo    INTEGER CHECK (exige_circulo BETWEEN 2 AND 4),
        exige_afinidade  INTEGER NOT NULL DEFAULT 0 CHECK (exige_afinidade {SIM_OU_NAO}),
        execucao         TEXT NOT NULL CHECK (execucao IN
                             ('livre', 'reação', 'movimento', 'padrão', 'completa', '1 minuto', '10 minutos', '1 dia',
                              'especial')),
        alcance          TEXT NOT NULL CHECK (alcance IN
                             ('pessoal', 'toque', '1,5m', 'curto', 'médio', 'longo', 'extremo', 'ilimitado', 'especial')),
        onde             TEXT NOT NULL CHECK (onde IN ('alvo', 'área', 'efeito')),
        em_que           TEXT NOT NULL,
        duracao          TEXT NOT NULL CHECK (duracao IN
                             ('instantânea', 'cena', 'sustentada', 'rodadas', '1 hora', '1 dia', 'permanente',
                              'especial')),
        rodadas          INTEGER CHECK (rodadas >= 1),
        resistencia_id   INTEGER REFERENCES pericias (id) CHECK (resistencia_id IN (10, 23, 28)),
        se_resistir      TEXT CHECK (se_resistir IN ('anula', 'parcial', 'reduz à metade', 'desacredita')),
        PRIMARY KEY (ritual_id, forma),
        CHECK ((forma = 'básica') = (pe_a_mais = 0)),
        CHECK (forma <> 'básica' OR (exige_circulo IS NULL AND exige_afinidade = 0)),
        CHECK ((duracao = 'rodadas') = (rodadas IS NOT NULL)),
        CHECK ((resistencia_id IS NULL) = (se_resistir IS NULL))
    ) STRICT, WITHOUT ROWID
    """,
    f"""
    CREATE TABLE IF NOT EXISTS ritual_rolagens (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        ritual_id      INTEGER NOT NULL,
        forma          TEXT NOT NULL,
        opcao          TEXT,
        o_que          TEXT NOT NULL CHECK (o_que IN ('dano', 'cura', 'PV temporários')),
        dados          TEXT CHECK (dados GLOB '[1-9]*d[1-9]*' AND dados NOT GLOB '*[^0-9d]*' AND dados NOT GLOB '*d*d*'),
        mais           INTEGER NOT NULL DEFAULT 0 CHECK (mais >= 0),
        vezes          INTEGER NOT NULL DEFAULT 1 CHECK (vezes >= 1),
        tipo_de_dano   TEXT CHECK (tipo_de_dano IN {TIPOS_DE_DANO}),
        outra_metade   TEXT CHECK (outra_metade IN {TIPOS_DE_DANO}),
        resultado      TEXT CHECK (resultado IN ('falhou', 'passou')),
        quando         TEXT,
        FOREIGN KEY (ritual_id, forma) REFERENCES ritual_formas (ritual_id, forma) ON DELETE CASCADE,
        CHECK (dados IS NOT NULL OR mais > 0),
        CHECK ((o_que = 'dano') = (tipo_de_dano IS NOT NULL)),
        CHECK (outra_metade IS NULL OR (tipo_de_dano IS NOT NULL AND outra_metade <> tipo_de_dano))
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS rolagens_por_ritual ON ritual_rolagens (ritual_id, forma)",
    """
    CREATE TABLE IF NOT EXISTS ritual_efeitos (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        ritual_id  INTEGER NOT NULL,
        forma      TEXT NOT NULL,
        opcao      TEXT,
        alvo_id    INTEGER NOT NULL REFERENCES alvos (id),
        operacao   TEXT NOT NULL CHECK (operacao IN ('somar', 'dados_no_teste', 'definir', 'conceder')),
        valor      INTEGER,
        situacao   TEXT,
        FOREIGN KEY (ritual_id, forma) REFERENCES ritual_formas (ritual_id, forma) ON DELETE CASCADE,
        CHECK ((operacao = 'conceder') = (valor IS NULL))
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS efeitos_por_ritual ON ritual_efeitos (ritual_id, forma)",
    "CREATE INDEX IF NOT EXISTS efeitos_de_ritual_por_alvo ON ritual_efeitos (alvo_id)",
    f"""
    CREATE TABLE IF NOT EXISTS poder_rituais (
        poder_id                    INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        ritual_id                   INTEGER NOT NULL REFERENCES rituais (id),
        o_que_da                    TEXT NOT NULL CHECK (o_que_da IN ('aprende', 'pode conjurar', 'efeito permanente')),
        elemento_da_afinidade       TEXT CHECK (elemento_da_afinidade IN {ELEMENTOS}),
        so_em_voce                  INTEGER NOT NULL DEFAULT 0 CHECK (so_em_voce {SIM_OU_NAO}),
        pe_a_menos_se_ja_conhece    INTEGER NOT NULL DEFAULT 0 CHECK (pe_a_menos_se_ja_conhece >= 0),
        PRIMARY KEY (poder_id, ritual_id)
    ) STRICT, WITHOUT ROWID
    """,
    "CREATE INDEX IF NOT EXISTS poderes_por_ritual ON poder_rituais (ritual_id)",
]

RITUAIS = sorted((r for circulo in (circulo_1, circulo_2, circulo_3, circulo_4) for r in circulo.RITUAIS),
                 key=lambda r: r["id"])


def inserir_formas(novo, ritual: dict) -> None:
    """novo(tabela, linha) grava uma linha."""
    for nome, forma in ritual["formas"].items():
        chave = {"ritual_id": ritual["id"], "forma": nome}
        novo("ritual_formas", chave | linha_da_forma(forma))
        for rolagem in forma["rolagens"]:
            novo("ritual_rolagens", chave | rolagem)
        for efeito in forma["efeitos"]:
            novo("ritual_efeitos", chave | efeito)


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta e devolve quantas linhas entraram em cada tabela. É tudo ou nada."""
    cadastrar_poderes.cadastrar(banco)
    novos = dict.fromkeys(("rituais", "ritual_formas", "ritual_rolagens", "ritual_efeitos", "poder_rituais"), 0)

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)

        def novo(tabela, linha):
            novos[tabela] += 1
            inserir(conexao, tabela, linha)

        existentes = {i for (i,) in conexao.execute("SELECT id FROM rituais")}
        com_formas = {i for (i,) in conexao.execute("SELECT DISTINCT ritual_id FROM ritual_formas")}
        for ritual in RITUAIS:
            if ritual["id"] not in existentes:
                novo("rituais", {campo: valor for campo, valor in ritual.items() if campo != "formas"})
            if ritual["id"] in com_formas:
                continue
            inserir_formas(novo, ritual)

        ids = dict(conexao.execute("SELECT nome, id FROM rituais"))
        com_rituais = {i for (i,) in conexao.execute("SELECT DISTINCT poder_id FROM poder_rituais")}
        for poder_id, nome, o_que_da, opcoes in DOS_PODERES:
            if poder_id not in com_rituais:
                novo("poder_rituais", {"poder_id": poder_id, "ritual_id": ids[nome], "o_que_da": o_que_da} | opcoes)
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
