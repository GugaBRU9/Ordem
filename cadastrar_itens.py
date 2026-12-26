"""Cadastra itens, modificações, maldições, condições e patentes em dados/ordem.db.

Os dados estão em itens/. Pode rodar de novo: só entra o que falta, e o que foi mudado no banco fica.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_rituais
from alvos import ALVOS
from banco import BANCO, conectar, inserir
from cadastrar_poderes import ATRIBUTOS, ELEMENTOS, SIM_OU_NAO
from itens import amaldicoados, armas, dos_poderes, gerais, modificacoes
from itens.condicoes import CONDICOES
from itens.patentes import PATENTES

TIPOS = """('arma', 'munição', 'proteção', 'acessório', 'explosivo', 'medicamento', 'operacional', 'paranormal',
                             'amaldiçoado')"""
DE_ELEMENTO = "('Conhecimento', 'Energia', 'Morte', 'Sangue', 'Medo', 'à escolha')"
DANOS = """('balístico', 'corte', 'impacto', 'perfuração', 'fogo', 'frio', 'eletricidade', 'químico', 'veneno',
                                 'mental', 'Conhecimento', 'Energia', 'Morte', 'Sangue', 'da arma')"""
ALCANCES = "('adjacente', 'curto', 'médio', 'longo', 'extremo')"
MUNICOES = """('balas curtas', 'balas longas', 'cartuchos', 'combustível', 'flechas', 'foguetes', 'bolinhas',
                                 'dardos', 'sinalizadores'"""
CABE_EM = """('arma', 'arma corpo a corpo', 'arma corpo a corpo ou de disparo', 'arma de fogo', 'arma automática',
                              'arma de fogo ou besta', 'balas curtas ou longas', 'proteção', 'proteção leve',
                              'proteção pesada', 'acessório', 'utensílio ou vestimenta', 'item elétrico',
                              'câmera de aura', 'qualquer item')"""
QUANDO = """('em uso', 'ao ativar', 'ao atacar', 'ao acertar', 'no crítico', 'ao falhar num teste',
                                 'ao sofrer dano', 'ao chegar a 0 PV', 'ao ser alvo de ritual', 'ao entrar na área',
                                 'ao bloquear', 'ao resistir', 'ao conjurar', 'ao tirar 1 no dado', 'no início do turno',
                                 'no fim do turno', 'no interlúdio', 'no fim do dia', 'no fim do efeito', 'no fim da cena')"""
O_QUE = """('muda a ficha', 'dano', 'cura', 'recupera PE', 'recupera Sanidade', 'PV temporários',
                                 'PE temporários', 'perde PV', 'perde Sanidade', 'dá condição', 'tira condição',
                                 'imunidade', 'vulnerabilidade', 'ritual', 'poder', 'ação a mais', 'guarda',
                                 'destrói o item', 'regra')"""
COM_QUANTIDADE = "('dano', 'cura', 'recupera PE', 'recupera Sanidade', 'PV temporários', 'PE temporários', 'perde PV', 'perde Sanidade', 'guarda')"


def _dados(coluna: str) -> str:
    """Aceita '2d8', '16d6' ou '1d10'."""
    return (f"CHECK (({coluna} GLOB '[1-9]d[1-9]*' OR {coluna} GLOB '[1-9][0-9]d[1-9]*')"
            f" AND {coluna} NOT GLOB '*d*[^0-9]*')")


TABELAS = [
    """
    CREATE TABLE IF NOT EXISTS condicoes (
        id         INTEGER PRIMARY KEY,
        nome       TEXT NOT NULL UNIQUE,
        descricao  TEXT NOT NULL,
        tipo       TEXT CHECK (tipo IN ('fadiga', 'medo', 'mental', 'paralisia', 'sentidos')),
        vira_id    INTEGER REFERENCES condicoes (id) CHECK (vira_id <> id)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS patentes (
        id           INTEGER PRIMARY KEY,
        nome         TEXT NOT NULL UNIQUE,
        prestigio    INTEGER NOT NULL UNIQUE CHECK (prestigio >= 0),
        credito      TEXT NOT NULL CHECK (credito IN ('baixo', 'médio', 'alto', 'ilimitado')),
        categoria_1  INTEGER NOT NULL CHECK (categoria_1 >= 0),
        categoria_2  INTEGER NOT NULL CHECK (categoria_2 >= 0),
        categoria_3  INTEGER NOT NULL CHECK (categoria_3 >= 0),
        categoria_4  INTEGER NOT NULL CHECK (categoria_4 >= 0)
    ) STRICT
    """,
    # categoria vazia: é o círculo do ritual escolhido.
    f"""
    CREATE TABLE IF NOT EXISTS itens (
        id                 INTEGER PRIMARY KEY,
        nome               TEXT NOT NULL UNIQUE,
        descricao          TEXT NOT NULL,
        tipo               TEXT NOT NULL CHECK (tipo IN {TIPOS}),
        categoria          INTEGER CHECK (categoria BETWEEN 0 AND 4),
        espacos            REAL NOT NULL DEFAULT 1 CHECK (espacos >= 0),
        modo               TEXT NOT NULL CHECK (modo IN ('empunhado', 'vestido', 'consumido', 'guardado', 'no corpo')),
        elemento           TEXT CHECK (elemento IN {DE_ELEMENTO}),
        escolhe            TEXT CHECK (escolhe IN ('perícia', 'elemento', 'ritual', 'poder', 'ser')),
        guarda             TEXT CHECK (guarda IN ('usos', 'cargas', 'doses', 'PE', 'PV')),
        guarda_ate         INTEGER CHECK (guarda_ate >= 1),
        comeca_cheio       INTEGER NOT NULL DEFAULT 0 CHECK (comeca_cheio {SIM_OU_NAO}),
        vestimenta         INTEGER NOT NULL DEFAULT 0 CHECK (vestimenta {SIM_OU_NAO}),
        vale_no_desarmado  INTEGER NOT NULL DEFAULT 0 CHECK (vale_no_desarmado {SIM_OU_NAO}),
        unico              INTEGER NOT NULL DEFAULT 0 CHECK (unico {SIM_OU_NAO}),
        CHECK (categoria IS NOT NULL OR (escolhe IS NOT NULL AND escolhe = 'ritual')),
        CHECK ((guarda IS NULL) = (guarda_ate IS NULL)),
        CHECK (comeca_cheio = 0 OR guarda IS NOT NULL),
        CHECK ((tipo = 'amaldiçoado') = (elemento IS NOT NULL))
    ) STRICT
    """,
    # dano vazio: a arma não causa dano, ou ele é sorteado em uma habilidade.
    # proficiencia vazia: é uma arma natural, que ninguém precisa aprender a usar.
    f"""
    CREATE TABLE IF NOT EXISTS item_armas (
        item_id         INTEGER PRIMARY KEY REFERENCES itens (id) ON DELETE CASCADE,
        proficiencia    TEXT CHECK (proficiencia IN ('simples', 'tática', 'pesada')),
        empunhadura     TEXT NOT NULL CHECK (empunhadura IN ('leve', 'uma mão', 'duas mãos')),
        classe          TEXT NOT NULL CHECK (classe IN ('corpo a corpo', 'arremesso', 'disparo', 'fogo')),
        dano            TEXT {_dados('dano')},
        dano_duas_maos  TEXT {_dados('dano_duas_maos')},
        tipo_de_dano    TEXT CHECK (tipo_de_dano IN {DANOS}),
        margem          INTEGER NOT NULL DEFAULT 20 CHECK (margem BETWEEN 2 AND 20),
        multiplicador   INTEGER NOT NULL DEFAULT 2 CHECK (multiplicador >= 2),
        alcance         TEXT CHECK (alcance IN ('curto', 'médio', 'longo', 'extremo')),
        municao         TEXT CHECK (municao IN {MUNICOES})),
        agil            INTEGER NOT NULL DEFAULT 0 CHECK (agil {SIM_OU_NAO}),
        automatica      INTEGER NOT NULL DEFAULT 0 CHECK (automatica {SIM_OU_NAO}),
        arremessavel    INTEGER NOT NULL DEFAULT 0 CHECK (arremessavel {SIM_OU_NAO}),
        soma_forca      INTEGER NOT NULL CHECK (soma_forca {SIM_OU_NAO}),
        conta_como_fogo INTEGER NOT NULL DEFAULT 0 CHECK (conta_como_fogo {SIM_OU_NAO}),
        CHECK (dano IS NULL OR tipo_de_dano IS NOT NULL),
        CHECK (dano IS NOT NULL OR dano_duas_maos IS NULL),
        CHECK (classe = 'corpo a corpo' OR alcance IS NOT NULL),
        CHECK (arremessavel = 0 OR alcance IS NOT NULL)
    ) STRICT
    """,
    # municao vazia: o item é a própria munição, como a shuriken.
    f"""
    CREATE TABLE IF NOT EXISTS item_municoes (
        item_id  INTEGER PRIMARY KEY REFERENCES itens (id) ON DELETE CASCADE,
        municao  TEXT CHECK (municao IN {MUNICOES}, 'qualquer bala')),
        dura     INTEGER NOT NULL CHECK (dura >= 1),
        medida   TEXT NOT NULL CHECK (medida IN ('cenas', 'missões', 'disparos'))
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS item_protecoes (
        item_id  INTEGER PRIMARY KEY REFERENCES itens (id) ON DELETE CASCADE,
        peso     TEXT NOT NULL CHECK (peso IN ('leve', 'pesada', 'escudo')),
        defesa   INTEGER NOT NULL CHECK (defesa >= 0)
    ) STRICT
    """,
    f"""
    CREATE TABLE IF NOT EXISTS modificacoes (
        id                  INTEGER PRIMARY KEY,
        nome                TEXT NOT NULL UNIQUE,
        descricao           TEXT NOT NULL,
        especie             TEXT NOT NULL CHECK (especie IN ('modificação', 'maldição')),
        cabe_em             TEXT NOT NULL CHECK (cabe_em IN {CABE_EM}),
        elemento            TEXT CHECK (elemento IN {DE_ELEMENTO}),
        escolhe             TEXT CHECK (escolhe IN ('perícia', 'elemento', 'ritual')),
        escolha_opcional    INTEGER NOT NULL DEFAULT 0 CHECK (escolha_opcional {SIM_OU_NAO}),
        nao_combina_com_id  INTEGER REFERENCES modificacoes (id) CHECK (nao_combina_com_id <> id),
        CHECK ((especie = 'maldição') = (elemento IS NOT NULL)),
        CHECK (elemento IS NULL OR elemento <> 'à escolha' OR (escolhe IS NOT NULL AND escolhe = 'elemento')),
        CHECK (escolha_opcional = 0 OR escolhe IS NOT NULL)
    ) STRICT
    """,
    f"""
    CREATE TABLE IF NOT EXISTS item_habilidades (
        id                INTEGER PRIMARY KEY,
        item_id           INTEGER REFERENCES itens (id) ON DELETE CASCADE,
        modificacao_id    INTEGER REFERENCES modificacoes (id) ON DELETE CASCADE,
        nome              TEXT,
        quando            TEXT NOT NULL CHECK (quando IN {QUANDO}),
        acao              TEXT,
        custo_pe          INTEGER CHECK (custo_pe >= 1),
        custo_varia       TEXT,
        gasta             TEXT CHECK (gasta IN ('o item', 'carga')),
        uma_vez_por       TEXT,
        demora            TEXT,
        em_quem           TEXT,
        alcance           TEXT CHECK (alcance IN {ALCANCES}),
        area              TEXT,
        duracao           TEXT,
        quem_testa        TEXT CHECK (quem_testa IN ('você', 'alvo')),
        teste_id          INTEGER REFERENCES pericias (id),
        dt_fixa           INTEGER CHECK (dt_fixa >= 1),
        dt_atributo       TEXT CHECK (dt_atributo IN {ATRIBUTOS}),
        dt_mais           INTEGER NOT NULL DEFAULT 0,
        dt_mais_o_custo   INTEGER NOT NULL DEFAULT 0 CHECK (dt_mais_o_custo {SIM_OU_NAO}),
        dt_sobe           INTEGER CHECK (dt_sobe >= 1),
        dt_sobe_por       TEXT,
        sorteio           TEXT,
        so_com_peso       TEXT CHECK (so_com_peso IN ('leve ou escudo', 'pesada')),
        exige_pericia_id  INTEGER REFERENCES pericias (id),
        exige_grau        INTEGER CHECK (exige_grau BETWEEN 1 AND 3),
        exige             TEXT,
        CHECK ((item_id IS NULL) <> (modificacao_id IS NULL)),
        CHECK ((teste_id IS NULL) = (quem_testa IS NULL)),
        CHECK ((teste_id IS NOT NULL) = ((dt_fixa IS NULL) <> (dt_atributo IS NULL))),
        CHECK ((dt_sobe IS NULL) = (dt_sobe_por IS NULL)),
        CHECK ((exige_pericia_id IS NULL) = (exige_grau IS NULL)),
        CHECK (quando <> 'em uso' OR (acao IS NULL AND custo_pe IS NULL AND gasta IS NULL AND sorteio IS NULL))
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS habilidades_por_item ON item_habilidades (item_id) WHERE item_id IS NOT NULL",
    """CREATE INDEX IF NOT EXISTS habilidades_por_modificacao ON item_habilidades (modificacao_id)
       WHERE modificacao_id IS NOT NULL""",
    # Em ritual e poder, o id vazio quer dizer o que foi escolhido para o item.
    f"""
    CREATE TABLE IF NOT EXISTS item_consequencias (
        id                    INTEGER PRIMARY KEY,
        habilidade_id         INTEGER NOT NULL REFERENCES item_habilidades (id) ON DELETE CASCADE,
        o_que                 TEXT NOT NULL CHECK (o_que IN {O_QUE}),
        saiu                  TEXT,
        se                    TEXT CHECK (se IN ('passou', 'falhou', 'falhou por 5')),
        ao_resistir           TEXT CHECK (ao_resistir IN ('metade', 'evita')),
        alvo_id               INTEGER REFERENCES alvos (id),
        operacao              TEXT CHECK (operacao IN ('somar', 'dados_no_teste', 'definir', 'multiplicar', 'dividir',
                                                       'conceder', 'treinar', 'somar_dado', 'ignorar_carga')),
        valor                 INTEGER,
        dados                 TEXT {_dados('dados')},
        mais                  INTEGER,
        igual_a               TEXT,
        tipo_de_dano          TEXT CHECK (tipo_de_dano IN {DANOS}),
        multiplica_no_critico INTEGER NOT NULL DEFAULT 0 CHECK (multiplica_no_critico {SIM_OU_NAO}),
        condicao_id           INTEGER REFERENCES condicoes (id),
        ritual_id             INTEGER REFERENCES rituais (id),
        poder_id              INTEGER REFERENCES poderes (id),
        situacao              TEXT,
        texto                 TEXT,
        CHECK (se IS NULL OR ao_resistir IS NULL),
        CHECK ((o_que = 'muda a ficha') = (alvo_id IS NOT NULL)),
        CHECK ((o_que = 'muda a ficha') = (operacao IS NOT NULL)),
        CHECK (operacao IS NULL OR operacao IN ('conceder', 'ignorar_carga')
               OR coalesce(CAST(valor AS TEXT), dados, tipo_de_dano) IS NOT NULL),
        CHECK (operacao IS NULL OR operacao = 'definir' OR (dados IS NULL AND tipo_de_dano IS NULL)),
        CHECK (o_que NOT IN {COM_QUANTIDADE} OR coalesce(CAST(valor AS TEXT), dados, igual_a) IS NOT NULL),
        CHECK (o_que NOT IN ('dano', 'vulnerabilidade') OR tipo_de_dano IS NOT NULL),
        CHECK (o_que NOT IN ('dá condição', 'tira condição') OR condicao_id IS NOT NULL),
        CHECK (o_que <> 'imunidade' OR condicao_id IS NOT NULL OR tipo_de_dano IS NOT NULL),
        CHECK (condicao_id IS NULL OR o_que IN ('dá condição', 'tira condição', 'imunidade')),
        CHECK (ritual_id IS NULL OR o_que = 'ritual'),
        CHECK (poder_id IS NULL OR o_que = 'poder'),
        CHECK ((o_que IN ('regra', 'ação a mais')) = (texto IS NOT NULL)),
        CHECK (multiplica_no_critico = 0 OR o_que = 'dano')
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS consequencias_por_habilidade ON item_consequencias (habilidade_id)",
    # O que um poder põe na ficha sozinho, como uma arma do corpo.
    f"""
    CREATE TABLE IF NOT EXISTS poder_itens (
        poder_id               INTEGER NOT NULL REFERENCES poderes (id) ON DELETE CASCADE,
        item_id                INTEGER NOT NULL REFERENCES itens (id),
        elemento_da_afinidade  TEXT CHECK (elemento_da_afinidade IN {ELEMENTOS}),
        precisa_criar          INTEGER NOT NULL DEFAULT 0 CHECK (precisa_criar {SIM_OU_NAO}),
        dano_com_afinidade     TEXT {_dados('dano_com_afinidade')},
        PRIMARY KEY (poder_id, item_id)
    ) STRICT, WITHOUT ROWID
    """,
    "CREATE INDEX IF NOT EXISTS poderes_por_item ON poder_itens (item_id)",
]

ITENS = sorted(armas.ITENS + gerais.ITENS + amaldicoados.ITENS + dos_poderes.ITENS, key=lambda item: item["id"])
PARTES = {"arma": "item_armas", "municao": "item_municoes", "protecao": "item_protecoes"}


class Nomes:
    """Troca os nomes escritos nas habilidades pelos ids do banco."""

    def __init__(self, conexao):
        self.pericias, self.condicoes, self.rituais, self.poderes = (
            dict(conexao.execute(f"SELECT nome, id FROM {tabela} ORDER BY id DESC"))
            for tabela in ("pericias", "condicoes", "rituais", "poderes"))
        self.alvos = dict(conexao.execute("SELECT codigo, id FROM alvos"))

    def habilidade(self, habilidade: dict) -> tuple[dict, list[dict]]:
        linha = dict(habilidade)
        consequencias = linha.pop("consequencias")
        for campo, coluna in (("teste", "teste_id"), ("exige_pericia", "exige_pericia_id")):
            if linha.get(campo):
                linha[coluna] = self.pericias[linha[campo]]
            linha.pop(campo, None)
        return linha, [self.consequencia(consequencia) for consequencia in consequencias]

    def consequencia(self, consequencia: dict) -> dict:
        linha = dict(consequencia)
        for campo, ids in (("condicao", self.condicoes), ("ritual", self.rituais), ("poder", self.poderes)):
            if linha.get(campo):
                linha[f"{campo}_id"] = ids[linha[campo]]
            linha.pop(campo, None)
        if alvo := linha.pop("alvo", None):
            linha["alvo_id"] = self.alvos[alvo if alvo in self.alvos else f"pericia_{alvo}"]
        return linha


def inserir_habilidades(conexao, nomes: Nomes, dono: str, dono_id: int, habilidades, novo=inserir) -> None:
    """dono: 'item_id' ou 'modificacao_id'. As habilidades são escritas como em itens/formato.py."""
    for habilidade in habilidades:
        linha, consequencias = nomes.habilidade(habilidade)
        habilidade_id = novo(conexao, "item_habilidades", linha | {dono: dono_id})
        for consequencia in consequencias:
            novo(conexao, "item_consequencias", consequencia | {"habilidade_id": habilidade_id})


def inserir_item(conexao, nomes: Nomes, item: dict, novo=inserir) -> None:
    """Um item escrito como em itens/formato.py, com tudo o que ele faz."""
    novo(conexao, "itens", {campo: valor for campo, valor in item.items() if campo not in PARTES and campo != "habilidades"})
    for parte, tabela in PARTES.items():
        if item[parte]:
            novo(conexao, tabela, item[parte] | {"item_id": item["id"]})
    inserir_habilidades(conexao, nomes, "item_id", item["id"], item["habilidades"], novo)


def inserir_modificacao(conexao, nomes: Nomes, modificacao: dict, novo=inserir) -> None:
    linha = {campo: valor for campo, valor in modificacao.items() if campo not in ("habilidades", "nao_combina_com")}
    if modificacao.get("nao_combina_com"):
        linha["nao_combina_com_id"] = conexao.execute("SELECT id FROM modificacoes WHERE nome = ?",
                                                      (modificacao["nao_combina_com"],)).fetchone()[0]
    novo(conexao, "modificacoes", linha)
    inserir_habilidades(conexao, nomes, "modificacao_id", modificacao["id"], modificacao["habilidades"], novo)


def cadastrar(banco: Path = BANCO) -> dict[str, int]:
    """Insere o que falta e devolve quantas linhas entraram em cada tabela. É tudo ou nada."""
    cadastrar_rituais.cadastrar(banco)
    novos = dict.fromkeys(("condicoes", "patentes", "itens", *PARTES.values(), "modificacoes", "item_habilidades",
                           "item_consequencias", "poder_itens"), 0)

    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)
        conexao.executemany("INSERT INTO alvos VALUES (?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING", ALVOS)

        def novo(conexao, tabela, linha):
            novos[tabela] += 1
            return inserir(conexao, tabela, linha)

        def faltam(tabela, linhas):
            existentes = {i for (i,) in conexao.execute(f"SELECT id FROM {tabela}")}
            return [linha for linha in linhas if linha["id"] not in existentes]

        ids = {condicao["nome"]: condicao["id"] for condicao in CONDICOES}
        novas = faltam("condicoes", CONDICOES)
        for condicao in novas:
            novo(conexao, "condicoes", {campo: valor for campo, valor in condicao.items() if campo != "vira"})
        # Só depois que todas existem dá para dizer em qual cada uma vira.
        conexao.executemany("UPDATE condicoes SET vira_id = ? WHERE id = ?",
                            [(ids[condicao["vira"]], condicao["id"]) for condicao in novas if condicao["vira"]])
        for patente in faltam("patentes", PATENTES):
            novo(conexao, "patentes", patente)
        nomes = Nomes(conexao)
        for item in faltam("itens", ITENS):
            inserir_item(conexao, nomes, item, novo)
        for modificacao in faltam("modificacoes", modificacoes.MODIFICACOES):
            inserir_modificacao(conexao, nomes, modificacao, novo)
        ids = dict(conexao.execute("SELECT nome, id FROM itens"))
        com_itens = {i for (i,) in conexao.execute("SELECT DISTINCT poder_id FROM poder_itens")}
        for poder_id, nome, opcoes in dos_poderes.DOS_PODERES:
            if poder_id not in com_itens:
                novo(conexao, "poder_itens", {"poder_id": poder_id, "item_id": ids[nome]} | opcoes)
    return novos


if __name__ == "__main__":
    for tabela, quantidade in cadastrar().items():
        print(f"{tabela}: {quantidade} linhas novas")
