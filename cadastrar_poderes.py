"""Cadastra os poderes, com escolhas, requisitos, usos e efeitos, em dados/ordem.db.

As tabelas estão explicadas em docs/tabelas.md.

Pode rodar de novo sem medo: só insere o que falta, então correções feitas
direto no banco são mantidas. Escolhas, requisitos, usos e efeitos entram por poder: se ele
já tem algum, nada é mexido. Para regravar a partir dos arquivos, apague no banco
os requisitos ou os usos e efeitos daquele poder e rode outra vez.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_classes
from alvos import ALVOS
from banco import BANCO, conectar, inserir
from classes import TRILHAS
from poderes import alteracoes, classe, gerais, habilidades, origem, paranormais, trilhas
from poderes.efeitos import EFEITOS
from poderes.escolhas import ESCOLHAS
from poderes.requisitos import REQUISITOS
from tipos_de_ser import TIPOS_DE_SER

ATRIBUTOS = "('AGI', 'FOR', 'INT', 'PRE', 'VIG')"
ELEMENTOS = "('Conhecimento', 'Energia', 'Morte', 'Sangue')"
SIM_OU_NAO = "IN (0, 1)"
DANOS = """('balístico', 'corte', 'impacto', 'perfuração', 'fogo', 'frio', 'eletricidade', 'químico',
                                       'veneno', 'mental', 'Conhecimento', 'Energia', 'Morte', 'Sangue')"""

TABELAS = [
    f"""
    CREATE TABLE IF NOT EXISTS poderes (
        id                          INTEGER PRIMARY KEY,
        nome                        TEXT NOT NULL,
        descricao                   TEXT NOT NULL,
        tipo                        TEXT NOT NULL CHECK (tipo IN
                                        ('geral', 'origem', 'classe', 'habilidade', 'paranormal', 'trilha',
                                         'alteração', 'extra')),
        trilha_id                   INTEGER REFERENCES trilhas (id),
        elemento                    TEXT CHECK (elemento IN {ELEMENTOS}),
        ganho_no_nex                INTEGER REFERENCES niveis (nex),
        ganho_no_estagio            INTEGER CHECK (ganho_no_estagio BETWEEN 1 AND 5),
        nex_minimo                  INTEGER REFERENCES niveis (nex),
        poderes_do_elemento_minimo  INTEGER CHECK (poderes_do_elemento_minimo >= 1),
        repetivel                   INTEGER NOT NULL DEFAULT 0 CHECK (repetivel {SIM_OU_NAO}),
        afinidade                   TEXT,
        CHECK ((tipo = 'trilha') = (trilha_id IS NOT NULL)),
        CHECK (elemento IS NULL OR tipo IN ('paranormal', 'alteração')),
        CHECK (ganho_no_nex IS NULL OR ganho_no_estagio IS NULL),
        CHECK ((tipo = 'trilha') = (coalesce(ganho_no_nex, ganho_no_estagio) IS NOT NULL)),
        CHECK (poderes_do_elemento_minimo IS NULL OR (tipo = 'paranormal' AND elemento IS NOT NULL))
    ) STRICT
    """,
    "CREATE UNIQUE INDEX IF NOT EXISTS poder_unico_na_trilha ON poderes (trilha_id, nome) WHERE trilha_id IS NOT NULL",
    # Habilidade fica de fora: Aumento de Atributo é um para os agentes e outro para o sobrevivente.
    """CREATE UNIQUE INDEX IF NOT EXISTS poder_unico_no_tipo ON poderes (tipo, nome)
       WHERE tipo NOT IN ('trilha', 'habilidade')""",
    f"""
    CREATE TABLE IF NOT EXISTS requisito_atributos (
        poder_id      INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        atributo      TEXT NOT NULL CHECK (atributo IN {ATRIBUTOS}),
        valor_minimo  INTEGER NOT NULL CHECK (valor_minimo BETWEEN 1 AND 5),
        PRIMARY KEY (poder_id, atributo)
    ) STRICT, WITHOUT ROWID
    """,
    """
    CREATE TABLE IF NOT EXISTS poder_escolhas (
        poder_id  INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        escolha   TEXT NOT NULL CHECK (escolha IN
                      ('perícia 1', 'perícia 2', 'atributo', 'elemento', 'arma', 'item', 'ritual', 'outra')),
        regra     TEXT,
        PRIMARY KEY (poder_id, escolha)
    ) STRICT, WITHOUT ROWID
    """,
    # pericia_id vazio: a perícia que o jogador escolher ao pegar o poder.
    """
    CREATE TABLE IF NOT EXISTS requisito_pericias (
        poder_id       INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        pericia_id     INTEGER REFERENCES pericias (id),
        ou_pericia_id  INTEGER REFERENCES pericias (id),
        grau_minimo    INTEGER NOT NULL CHECK (grau_minimo IN (1, 2, 3)),
        UNIQUE (poder_id, pericia_id),
        CHECK (ou_pericia_id IS NULL OR (pericia_id IS NOT NULL AND ou_pericia_id <> pericia_id))
    ) STRICT
    """,
    "CREATE UNIQUE INDEX IF NOT EXISTS uma_pericia_escolhida ON requisito_pericias (poder_id) WHERE pericia_id IS NULL",
    f"""
    CREATE TABLE IF NOT EXISTS requisito_poderes (
        poder_id          INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        poder_exigido_id  INTEGER NOT NULL REFERENCES poderes (id) CHECK (poder_exigido_id <> poder_id),
        mesma_escolha     INTEGER NOT NULL DEFAULT 0 CHECK (mesma_escolha {SIM_OU_NAO}),
        PRIMARY KEY (poder_id, poder_exigido_id)
    ) STRICT, WITHOUT ROWID
    """,
    "CREATE INDEX IF NOT EXISTS requisitos_por_poder_exigido ON requisito_poderes (poder_exigido_id)",
    f"""
    CREATE TABLE IF NOT EXISTS tipos_de_ser (
        id                          INTEGER PRIMARY KEY,
        nome                        TEXT NOT NULL UNIQUE,
        inclui_pessoa               INTEGER NOT NULL CHECK (inclui_pessoa {SIM_OU_NAO}),
        inclui_animal               INTEGER NOT NULL CHECK (inclui_animal {SIM_OU_NAO}),
        inclui_criatura_paranormal  INTEGER NOT NULL CHECK (inclui_criatura_paranormal {SIM_OU_NAO}),
        inclui_objeto               INTEGER NOT NULL CHECK (inclui_objeto {SIM_OU_NAO}),
        CHECK (inclui_pessoa + inclui_animal + inclui_criatura_paranormal + inclui_objeto >= 1)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS alvos (
        id          INTEGER PRIMARY KEY,
        codigo      TEXT NOT NULL UNIQUE,
        nome        TEXT NOT NULL UNIQUE,
        etapa       INTEGER NOT NULL CHECK (etapa BETWEEN 1 AND 6),
        pericia_id  INTEGER UNIQUE REFERENCES pericias (id)
    ) STRICT
    """,
    f"""
    CREATE TABLE IF NOT EXISTS poder_usos (
        id                    INTEGER PRIMARY KEY AUTOINCREMENT,
        poder_id              INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        nome                  TEXT NOT NULL,
        custo_pe              INTEGER CHECK (custo_pe >= 0),
        custo_pe_adicional    INTEGER CHECK (custo_pe_adicional >= 1),
        custo_adicional_por   TEXT CHECK (custo_adicional_por IN
                                  ('alvo adicional', 'categoria do item', 'repetir o efeito', 'sucesso acumulado',
                                   'ataque anterior no turno', 'uso anterior na cena')),
        custo_pe_para_manter  INTEGER CHECK (custo_pe_para_manter >= 1),
        custo_pv              INTEGER NOT NULL DEFAULT 0 CHECK (custo_pv >= 0),
        custo_san             INTEGER NOT NULL DEFAULT 0 CHECK (custo_san >= 0),
        acao                  TEXT CHECK (acao IN
                                  ('livre', 'reação', 'movimento', 'padrão', 'completa', 'rodada', 'interlúdio')),
        duracao               TEXT CHECK (duracao IN
                                  ('teste', 'turno', 'rodada', 'cena', 'interlúdio', 'missão', 'sustentada',
                                   'permanente')),
        uma_vez_por           TEXT CHECK (uma_vez_por IN
                                  ('turno', 'rodada', 'cena', 'interlúdio', 'dia', 'missão', 'sessão')),
        a_partir_do_nex       INTEGER CHECK (a_partir_do_nex BETWEEN 5 AND 99),
        elemento_da_afinidade TEXT CHECK (elemento_da_afinidade IN {ELEMENTOS}),
        UNIQUE (poder_id, nome),
        UNIQUE (id, poder_id),
        CHECK ((custo_pe_adicional IS NULL) = (custo_adicional_por IS NULL)),
        CHECK ((duracao IS 'sustentada') = (custo_pe_para_manter IS NOT NULL))
    ) STRICT
    """,
    # tipo_de_dano: só para dados de dano a mais. Vazio, é o da arma.
    f"""
    CREATE TABLE IF NOT EXISTS poder_efeitos (
        id                     INTEGER PRIMARY KEY AUTOINCREMENT,
        poder_id               INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        uso_id                 INTEGER,
        alvo_id                INTEGER NOT NULL REFERENCES alvos (id),
        operacao               TEXT NOT NULL CHECK (operacao IN
                                   ('somar', 'dados_no_teste', 'definir', 'multiplicar', 'dividir', 'treinar',
                                    'grau_minimo', 'subir_grau', 'usar_atributo', 'usar_pericia', 'conceder')),
        valor_fixo             INTEGER,
        a_cada                 TEXT CHECK (a_cada IN ('5% de NEX', '10% de NEX', 'NEX ímpar')),
        mais_atributo          TEXT CHECK (mais_atributo IN {ATRIBUTOS} OR mais_atributo = 'escolhido'),
        mais_dados             TEXT CHECK (mais_dados GLOB '[1-9]d[1-9]*' AND mais_dados NOT GLOB '*d*[^0-9]*'),
        tipo_de_dano           TEXT CHECK (tipo_de_dano IN {DANOS}),
        atributo_no_lugar      TEXT CHECK (atributo_no_lugar IN {ATRIBUTOS}),
        pericia_no_lugar_id    INTEGER REFERENCES pericias (id),
        afeta                  TEXT NOT NULL DEFAULT 'você' CHECK (afeta IN
                                   ('você', 'aliados', 'você e aliados', 'alvo')),
        tipo_de_ser_id         INTEGER REFERENCES tipos_de_ser (id),
        condicao               TEXT CHECK (condicao IN
                                   ('machucado', 'cena_de_acao', 'etapa_ritualistica', 'protecao_pesada',
                                    'desarmado', 'arma_corpo_a_corpo', 'arma_de_fogo', 'arma_de_disparo',
                                    'arma_de_balas_longas', 'arma_escolhida', 'arma_favorita', 'item_escolhido',
                                    'equipamento_geral', 'elemento_escolhido', 'ritual_escolhido',
                                    'ritual_pessoal', 'treinado_na_pericia', 'sem_sanidade')),
        situacao               TEXT,
        a_partir_do_nex        INTEGER CHECK (a_partir_do_nex BETWEEN 5 AND 99),
        a_partir_do_estagio    INTEGER CHECK (a_partir_do_estagio BETWEEN 1 AND 5),
        elemento_da_afinidade  TEXT CHECK (elemento_da_afinidade IN {ELEMENTOS}),
        so_com_afinidade       INTEGER NOT NULL DEFAULT 0 CHECK (so_com_afinidade {SIM_OU_NAO}),
        acumula                INTEGER NOT NULL DEFAULT 1 CHECK (acumula {SIM_OU_NAO}),
        FOREIGN KEY (uso_id, poder_id) REFERENCES poder_usos (id, poder_id) ON DELETE CASCADE,
        CHECK ((operacao = 'usar_atributo') = (atributo_no_lugar IS NOT NULL)),
        CHECK ((operacao = 'usar_pericia') = (pericia_no_lugar_id IS NOT NULL)),
        CHECK (CASE
            WHEN operacao = 'somar' THEN coalesce(valor_fixo, mais_atributo, mais_dados) IS NOT NULL
            WHEN operacao = 'definir' THEN coalesce(valor_fixo, mais_dados) IS NOT NULL AND mais_atributo IS NULL
            WHEN operacao = 'dados_no_teste' THEN coalesce(valor_fixo, mais_atributo) IS NOT NULL
                                                  AND mais_dados IS NULL
            WHEN operacao IN ('multiplicar', 'dividir', 'treinar', 'grau_minimo')
                THEN valor_fixo >= 1 AND mais_atributo IS NULL AND mais_dados IS NULL
            ELSE coalesce(valor_fixo, mais_atributo, mais_dados) IS NULL END),
        CHECK (operacao <> 'grau_minimo' OR valor_fixo <= 3),
        CHECK (a_cada IS NULL OR (operacao = 'somar' AND valor_fixo IS NOT NULL)),
        CHECK (tipo_de_dano IS NULL OR mais_dados IS NOT NULL),
        CHECK (a_partir_do_nex IS NULL OR a_partir_do_estagio IS NULL)
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS efeitos_por_poder ON poder_efeitos (poder_id)",
    "CREATE INDEX IF NOT EXISTS efeitos_por_uso ON poder_efeitos (uso_id) WHERE uso_id IS NOT NULL",
    "CREATE INDEX IF NOT EXISTS efeitos_por_alvo ON poder_efeitos (alvo_id)",
    """CREATE INDEX IF NOT EXISTS efeitos_por_pericia_no_lugar ON poder_efeitos (pericia_no_lugar_id)
       WHERE pericia_no_lugar_id IS NOT NULL""",
    # O pré-requisito em texto, montado das tabelas toda vez que é lido.
    """
    CREATE VIEW IF NOT EXISTS poder_requisitos_texto AS
    SELECT poder_id, group_concat(texto, '; ') AS texto
    FROM (
        SELECT poder_id, 1 AS ordem, CASE atributo
                   WHEN 'AGI' THEN 'Agilidade' WHEN 'FOR' THEN 'Força' WHEN 'INT' THEN 'Intelecto'
                   WHEN 'PRE' THEN 'Presença' ELSE 'Vigor' END || ' ' || valor_minimo AS texto
        FROM requisito_atributos
        UNION ALL
        SELECT r.poder_id, 2, CASE r.grau_minimo WHEN 1 THEN 'treinado' WHEN 2 THEN 'veterano' ELSE 'expert' END
                   || coalesce(' em ' || p.nome || coalesce(' ou ' || o.nome, ''), ' na perícia escolhida')
        FROM requisito_pericias r
        LEFT JOIN pericias p ON p.id = r.pericia_id
        LEFT JOIN pericias o ON o.id = r.ou_pericia_id
        UNION ALL
        SELECT r.poder_id, 3, e.nome || CASE r.mesma_escolha WHEN 1 THEN ' com a mesma escolha' ELSE '' END
        FROM requisito_poderes r JOIN poderes e ON e.id = r.poder_exigido_id
        UNION ALL
        SELECT id, 4, 'NEX ' || nex_minimo || '%' FROM poderes WHERE nex_minimo IS NOT NULL
        UNION ALL
        SELECT id, 5, elemento || ' ' || poderes_do_elemento_minimo FROM poderes
        WHERE poderes_do_elemento_minimo IS NOT NULL
        ORDER BY 1, 2, 3
    )
    GROUP BY poder_id
    """,
]

POR_TIPO = {
    "geral": gerais.PODERES,
    "origem": origem.PODERES,
    "classe": classe.PODERES,
    "habilidade": habilidades.PODERES,
    "paranormal": paranormais.PODERES,
    "trilha": trilhas.PODERES,
    "alteração": alteracoes.PODERES,
}

ID_TRILHA = {trilha["nome"]: trilha["id"] for trilha in TRILHAS}

OPCIONAIS = {"trilha_id": None, "elemento": None, "ganho_no_nex": None, "ganho_no_estagio": None, "repetivel": 0, "afinidade": None}


def _colunas_de_requisito(poder_id: int) -> dict:
    """nex_minimo e poderes_do_elemento_minimo ficam na própria linha do poder."""
    return {r["coluna"]: r["valor"] for r in REQUISITOS.get(poder_id, []) if "coluna" in r}


def _linha(poder: dict) -> dict:
    """A trilha vira ID. As classes e o NEX das alterações vão para cadastrar_ganhos.py."""
    linha = {k: v for k, v in poder.items() if k not in ("trilha", "classes", "nex")}
    return linha | ({"trilha_id": ID_TRILHA[poder["trilha"]]} if "trilha" in poder else {})


PODERES = [
    OPCIONAIS | _linha(poder) | {"tipo": tipo} | _colunas_de_requisito(poder["id"])
    for tipo, lista in POR_TIPO.items()
    for poder in lista
]


def linhas_de_requisitos(poder_id: int) -> list[tuple[str, dict]]:
    """(tabela, linha) dos requisitos que ficam em tabela própria."""
    return [(r["tabela"], {k: v for k, v in r.items() if k != "tabela"} | {"poder_id": poder_id})
            for r in REQUISITOS.get(poder_id, []) if "tabela" in r]


def usos_e_efeitos(poder_id: int, nome: str) -> tuple[list[dict], list[dict]]:
    """Os usos, cada um com a lista dos seus efeitos, e os efeitos que valem sempre."""
    if poder_id not in EFEITOS:
        return [], []
    nome_esperado, *partes = EFEITOS[poder_id]
    if nome != nome_esperado:
        raise ValueError(f"o poder {poder_id} é {nome!r}, mas os efeitos são de {nome_esperado!r}")
    return separar_usos(nome, partes)


def separar_usos(nome: str, partes) -> tuple[list[dict], list[dict]]:
    """partes: o que soma(), dado(), usa()... de poderes/efeitos.py devolvem."""
    usos, sempre = [], []
    for item in (item for parte in partes for item in parte):
        if "efeitos" in item:
            usos.append({"nome": nome} | {k: v for k, v in item.items() if v is not None or k == "nome"})
            if usos[-1]["nome"] is None:
                usos[-1]["nome"] = nome
        else:
            sempre.append(item)
    return usos, sempre


def inserir_efeitos(novo, poder_id: int, usos: list[dict], sempre: list[dict]) -> None:
    """novo(tabela, linha) grava uma linha e devolve o id."""
    for efeito in sempre:
        novo("poder_efeitos", efeito | {"poder_id": poder_id})
    for uso in usos:
        efeitos = uso.pop("efeitos")
        uso_id = novo("poder_usos", uso | {"poder_id": poder_id})
        for efeito in efeitos:
            novo("poder_efeitos", efeito | {"poder_id": poder_id, "uso_id": uso_id})


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta e devolve quantas linhas entraram em cada tabela.

    É tudo ou nada: se uma linha for inválida, o banco fica como estava.
    """
    cadastrar_classes.cadastrar(banco)
    novos = dict.fromkeys(("poderes", "poder_escolhas", "requisito_atributos", "requisito_pericias", "requisito_poderes",
                           "poder_usos", "poder_efeitos"), 0)

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)

        def com_linhas(*tabelas):
            return {i for t in tabelas for (i,) in conexao.execute(f"SELECT DISTINCT poder_id FROM {t}")}

        def novo(tabela, linha):
            novos[tabela] += 1
            return inserir(conexao, tabela, linha)

        conexao.executemany("INSERT INTO tipos_de_ser VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING",
                            TIPOS_DE_SER)
        conexao.executemany("INSERT INTO alvos VALUES (?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING", ALVOS)
        existentes = {i for (i,) in conexao.execute("SELECT id FROM poderes")}
        for poder in PODERES:
            if poder["id"] not in existentes:
                novo("poderes", poder)

        com_escolhas = com_linhas("poder_escolhas")
        com_requisitos = com_linhas("requisito_atributos", "requisito_pericias", "requisito_poderes")
        com_efeitos = com_linhas("poder_usos", "poder_efeitos")
        for poder in PODERES:
            if poder["id"] not in com_escolhas:
                for escolha, regra in ESCOLHAS.get(poder["id"], []):
                    novo("poder_escolhas", {"poder_id": poder["id"], "escolha": escolha, "regra": regra})
            if poder["id"] not in com_requisitos:
                for tabela, linha in linhas_de_requisitos(poder["id"]):
                    novo(tabela, linha)
            if poder["id"] not in com_efeitos:
                inserir_efeitos(novo, poder["id"], *usos_e_efeitos(poder["id"], poder["nome"]))
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
