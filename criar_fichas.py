"""Cria as tabelas das fichas em dados/ordem.db. Elas começam vazias.

As tabelas estão explicadas em docs/tabelas.md. Para criar e mudar personagens, use
personagens.py; para calcular a ficha, ficha.py.

A ficha guarda o que o personagem tem e o que foi escolhido. Os totais nunca são
guardados: ficha.py calcula sempre que precisa.
"""

from contextlib import closing
from pathlib import Path

import cadastrar_ganhos
import cadastrar_itens
import cadastrar_origens
from banco import BANCO, conectar
from cadastrar_poderes import ATRIBUTOS, ELEMENTOS, SIM_OU_NAO

# Alvos que um ajuste não pode ter: os "escolhidos" (6, 35, 36 e 59) não dizem o que
# mudar, os atuais (99, 100 e 102) mudam direto na ficha, poder (109) entra em
# personagem_poderes, o tipo de dano (114) não é um número e o 117 é só de uma modificação.
SEM_AJUSTE = "(6, 35, 36, 59, 99, 100, 102, 109, 114, 117)"

TABELAS = [
    # A patente é escolhida (1 é Recruta). O prestígio é só um contador e não muda a patente.
    f"""
    CREATE TABLE IF NOT EXISTS personagens (
        id                     INTEGER PRIMARY KEY AUTOINCREMENT,
        nome                   TEXT NOT NULL,
        jogador                TEXT,
        origem_id              INTEGER NOT NULL REFERENCES origens (id),
        classe_id              INTEGER NOT NULL REFERENCES classes (id),
        trilha_id              INTEGER REFERENCES trilhas (id),
        nex                    INTEGER NOT NULL CHECK (nex BETWEEN 0 AND 99),
        nivel                  INTEGER REFERENCES niveis (nivel),
        estagio                INTEGER CHECK (estagio BETWEEN 1 AND 5),
        agi_inicial            INTEGER NOT NULL CHECK (agi_inicial BETWEEN 0 AND 5),
        for_inicial            INTEGER NOT NULL CHECK (for_inicial BETWEEN 0 AND 5),
        int_inicial            INTEGER NOT NULL CHECK (int_inicial BETWEEN 0 AND 5),
        pre_inicial            INTEGER NOT NULL CHECK (pre_inicial BETWEEN 0 AND 5),
        vig_inicial            INTEGER NOT NULL CHECK (vig_inicial BETWEEN 0 AND 5),
        elemento_de_afinidade  TEXT CHECK (elemento_de_afinidade IN {ELEMENTOS}),
        afinidade              INTEGER NOT NULL DEFAULT 0 CHECK (afinidade {SIM_OU_NAO}),
        sem_sanidade           INTEGER NOT NULL DEFAULT 0 CHECK (sem_sanidade {SIM_OU_NAO}),
        patente_id             INTEGER NOT NULL DEFAULT 1 REFERENCES patentes (id),
        prestigio              INTEGER NOT NULL DEFAULT 0 CHECK (prestigio >= 0),
        pv_atuais              INTEGER NOT NULL CHECK (pv_atuais >= 0),
        pe_atuais              INTEGER CHECK (pe_atuais >= 0),
        san_atual              INTEGER CHECK (san_atual >= 0),
        pd_atuais              INTEGER CHECK (pd_atuais >= 0),
        CHECK (nivel IS NOT NULL OR nex % 5 = 0 OR nex = 99),
        CHECK (afinidade = 0 OR elemento_de_afinidade IS NOT NULL),
        CHECK ((sem_sanidade = 0) = (pe_atuais IS NOT NULL)),
        CHECK ((sem_sanidade = 0) = (san_atual IS NOT NULL)),
        CHECK ((sem_sanidade = 1) = (pd_atuais IS NOT NULL))
    ) STRICT
    """,
    # A trilha precisa ser da classe do personagem, ou não ser de classe nenhuma.
    *(f"""
    CREATE TRIGGER IF NOT EXISTS trilha_da_classe_ao_{nome} BEFORE {momento} ON personagens
    WHEN (SELECT classe_id FROM trilhas WHERE id = NEW.trilha_id) <> NEW.classe_id
    BEGIN SELECT RAISE(ABORT, 'a trilha é de outra classe'); END
    """ for nome, momento in (("criar", "INSERT"), ("mudar", "UPDATE OF trilha_id, classe_id"))),
    # 22 é a perícia Profissão, a única que se divide em profissões.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_pericias (
        personagem_id        INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        pericia_id           INTEGER NOT NULL REFERENCES pericias (id),
        atributo_de_rolagem  TEXT NOT NULL CHECK (atributo_de_rolagem IN {ATRIBUTOS}),
        profissao            TEXT CHECK (profissao IS NULL OR pericia_id = 22),
        PRIMARY KEY (personagem_id, pericia_id)
    ) STRICT, WITHOUT ROWID
    """,
    """
    CREATE TABLE IF NOT EXISTS personagem_treinos (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id  INTEGER NOT NULL,
        pericia_id     INTEGER NOT NULL,
        motivo         TEXT NOT NULL CHECK (motivo IN
                           ('origem', 'classe', 'grau de treinamento', 'aumento de Intelecto', 'mestre')),
        no_nex         INTEGER NOT NULL REFERENCES niveis (nex),
        UNIQUE (personagem_id, pericia_id, motivo, no_nex),
        FOREIGN KEY (personagem_id, pericia_id)
            REFERENCES personagem_pericias (personagem_id, pericia_id) ON DELETE CASCADE
    ) STRICT
    """,
    f"""
    CREATE TABLE IF NOT EXISTS personagem_poderes (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id    INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        poder_id         INTEGER NOT NULL REFERENCES poderes (id),
        como_recebeu     TEXT NOT NULL CHECK (como_recebeu IN
                             ('origem', 'classe', 'escolha', 'trilha', 'exposição', 'outro poder', 'mestre')),
        no_nex           INTEGER REFERENCES niveis (nex),
        no_estagio       INTEGER CHECK (no_estagio BETWEEN 1 AND 5),
        vem_de_id        INTEGER CHECK (vem_de_id <> id),
        pela_afinidade   INTEGER NOT NULL DEFAULT 0 CHECK (pela_afinidade {SIM_OU_NAO}),
        UNIQUE (id, personagem_id),
        UNIQUE (id, poder_id),
        FOREIGN KEY (vem_de_id, personagem_id) REFERENCES personagem_poderes (id, personagem_id) ON DELETE CASCADE,
        CHECK ((no_nex IS NULL) <> (no_estagio IS NULL)),
        CHECK ((como_recebeu = 'outro poder') = (vem_de_id IS NOT NULL))
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS poderes_do_personagem ON personagem_poderes (personagem_id, poder_id)",
    "CREATE UNIQUE INDEX IF NOT EXISTS um_poder_por_fonte ON personagem_poderes (vem_de_id) WHERE vem_de_id IS NOT NULL",
    """CREATE UNIQUE INDEX IF NOT EXISTS uma_afinidade_por_poder ON personagem_poderes (personagem_id, poder_id)
       WHERE pela_afinidade = 1""",
    f"""
    CREATE TABLE IF NOT EXISTS personagem_poder_escolhas (
        personagem_poder_id  INTEGER NOT NULL,
        poder_id             INTEGER NOT NULL,
        escolha              TEXT NOT NULL,
        pericia_id           INTEGER REFERENCES pericias (id),
        atributo             TEXT CHECK (atributo IN {ATRIBUTOS}),
        elemento             TEXT CHECK (elemento IN {ELEMENTOS}),
        ritual_id            INTEGER REFERENCES rituais (id),
        texto                TEXT,
        PRIMARY KEY (personagem_poder_id, escolha),
        FOREIGN KEY (personagem_poder_id, poder_id) REFERENCES personagem_poderes (id, poder_id) ON DELETE CASCADE,
        FOREIGN KEY (poder_id, escolha) REFERENCES poder_escolhas (poder_id, escolha),
        CHECK ((escolha IN ('perícia 1', 'perícia 2')) = (pericia_id IS NOT NULL)),
        CHECK ((escolha = 'atributo') = (atributo IS NOT NULL)),
        CHECK ((escolha = 'elemento') = (elemento IS NOT NULL)),
        CHECK ((escolha = 'ritual') = (ritual_id IS NOT NULL)),
        CHECK ((escolha IN ('arma', 'item', 'outra')) = (texto IS NOT NULL))
    ) STRICT, WITHOUT ROWID
    """,
    # cargas é o que resta em um item que guarda usos, PE, PV... ou no pacote de munição aberto.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_itens (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id    INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        item_id          INTEGER NOT NULL REFERENCES itens (id),
        apelido          TEXT,
        quantidade       INTEGER NOT NULL DEFAULT 1 CHECK (quantidade >= 1),
        em_uso           INTEGER NOT NULL DEFAULT 0 CHECK (em_uso {SIM_OU_NAO}),
        cargas           INTEGER CHECK (cargas >= 0),
        conta_no_limite  INTEGER NOT NULL DEFAULT 1 CHECK (conta_no_limite {SIM_OU_NAO}),
        pericia_id       INTEGER REFERENCES pericias (id),
        elemento         TEXT CHECK (elemento IN {ELEMENTOS}),
        ritual_id        INTEGER REFERENCES rituais (id),
        poder_id         INTEGER REFERENCES poderes (id),
        ser              TEXT,
        UNIQUE (id, personagem_id),
        CHECK ((pericia_id IS NOT NULL) + (elemento IS NOT NULL) + (ritual_id IS NOT NULL) + (poder_id IS NOT NULL)
               + (ser IS NOT NULL) <= 1)
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS itens_do_personagem ON personagem_itens (personagem_id)",
    # Com personagem_ritual_ativo_id, é temporária: foi um ritual que pôs, e ela some com ele.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_item_modificacoes (
        id                          INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_item_id          INTEGER NOT NULL REFERENCES personagem_itens (id) ON DELETE CASCADE,
        modificacao_id              INTEGER NOT NULL REFERENCES modificacoes (id),
        pericia_id                  INTEGER REFERENCES pericias (id),
        elemento                    TEXT CHECK (elemento IN {ELEMENTOS}),
        ritual_id                   INTEGER REFERENCES rituais (id),
        personagem_ritual_ativo_id  INTEGER REFERENCES personagem_rituais_ativos (id) ON DELETE CASCADE,
        CHECK ((pericia_id IS NOT NULL) + (elemento IS NOT NULL) + (ritual_id IS NOT NULL) <= 1)
    ) STRICT
    """,
    # A mesma modificação só entra de novo para outra perícia, como em Aprimorado.
    """CREATE UNIQUE INDEX IF NOT EXISTS modificacao_sem_repetir
       ON personagem_item_modificacoes (personagem_item_id, modificacao_id, coalesce(pericia_id, 0))""",
    """CREATE INDEX IF NOT EXISTS modificacoes_do_ritual ON personagem_item_modificacoes (personagem_ritual_ativo_id)
       WHERE personagem_ritual_ativo_id IS NOT NULL""",
    # Com personagem_item_id, o ajuste vale só para aquele item.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_ajustes (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id       INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        personagem_item_id  INTEGER,
        alvo_id             INTEGER NOT NULL REFERENCES alvos (id) CHECK (alvo_id NOT IN {SEM_AJUSTE}),
        operacao            TEXT NOT NULL CHECK (operacao IN ('somar', 'dados_no_teste', 'definir', 'conceder')),
        valor               INTEGER,
        a_cada              TEXT CHECK (a_cada IN ('5% de NEX', '10% de NEX', 'NEX ímpar')),
        motivo              TEXT NOT NULL,
        ativo               INTEGER NOT NULL DEFAULT 1 CHECK (ativo {SIM_OU_NAO}),
        FOREIGN KEY (personagem_item_id, personagem_id) REFERENCES personagem_itens (id, personagem_id) ON DELETE CASCADE,
        CHECK ((operacao = 'conceder') = (valor IS NULL)),
        CHECK (a_cada IS NULL OR operacao = 'somar')
    ) STRICT
    """,
    "CREATE INDEX IF NOT EXISTS ajustes_do_personagem ON personagem_ajustes (personagem_id)",
    """CREATE INDEX IF NOT EXISTS ajustes_do_item ON personagem_ajustes (personagem_item_id)
       WHERE personagem_item_id IS NOT NULL""",
    # Os rituais que um poder ensina sozinho estão em poder_rituais e não são copiados para cá.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_rituais (
        id                   INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id        INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        ritual_id            INTEGER NOT NULL REFERENCES rituais (id),
        elemento             TEXT CHECK (elemento IN {ELEMENTOS}),
        personagem_poder_id  INTEGER,
        no_nex               INTEGER NOT NULL REFERENCES niveis (nex),
        conta_no_limite      INTEGER NOT NULL DEFAULT 0 CHECK (conta_no_limite {SIM_OU_NAO}),
        FOREIGN KEY (personagem_poder_id, personagem_id)
            REFERENCES personagem_poderes (id, personagem_id) ON DELETE CASCADE
    ) STRICT
    """,
    """CREATE UNIQUE INDEX IF NOT EXISTS um_de_cada_ritual
       ON personagem_rituais (personagem_id, ritual_id, coalesce(elemento, ''))""",
    """CREATE INDEX IF NOT EXISTS rituais_por_poder ON personagem_rituais (personagem_poder_id)
       WHERE personagem_poder_id IS NOT NULL""",
    # personagem_id é quem está sob o efeito, e não quem conjurou. Com personagem_item_id, o ritual
    # está em um item dele. elemento é o de um ritual que pede para escolher, como Amaldiçoar Arma.
    f"""
    CREATE TABLE IF NOT EXISTS personagem_rituais_ativos (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        personagem_id       INTEGER NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
        ritual_id           INTEGER NOT NULL,
        forma               TEXT NOT NULL,
        opcao               TEXT,
        personagem_item_id  INTEGER,
        elemento            TEXT CHECK (elemento IN {ELEMENTOS}),
        FOREIGN KEY (ritual_id, forma) REFERENCES ritual_formas (ritual_id, forma),
        FOREIGN KEY (personagem_item_id, personagem_id) REFERENCES personagem_itens (id, personagem_id) ON DELETE CASCADE
    ) STRICT
    """,
    """CREATE UNIQUE INDEX IF NOT EXISTS ritual_ativo_uma_vez
       ON personagem_rituais_ativos (personagem_id, ritual_id, coalesce(opcao, ''), coalesce(personagem_item_id, 0))""",
    """CREATE INDEX IF NOT EXISTS rituais_no_item ON personagem_rituais_ativos (personagem_item_id)
       WHERE personagem_item_id IS NOT NULL""",
    # O que foi preenchido na tela de homebrew, para abrir de novo ao editar. registro_id é o id na tabela do tipo.
    """
    CREATE TABLE IF NOT EXISTS homebrew_formularios (
        tipo         TEXT NOT NULL CHECK (tipo IN
                         ('poder', 'origem', 'trilha', 'item', 'modificacao', 'ritual', 'condicao', 'pericia')),
        registro_id  INTEGER NOT NULL CHECK (registro_id >= 10000),
        respostas    TEXT NOT NULL CHECK (json_valid(respostas)),
        PRIMARY KEY (tipo, registro_id)
    ) STRICT, WITHOUT ROWID
    """,
]


def criar(banco: Path = BANCO) -> None:
    """Cadastra o catálogo que faltar e cria as tabelas das fichas. Não mexe em fichas que já existem."""
    cadastrar_ganhos.cadastrar(banco)
    cadastrar_origens.cadastrar(banco)
    cadastrar_itens.cadastrar(banco)
    with closing(conectar(banco)) as conexao, conexao:
        conexao.execute("BEGIN")
        for comando in TABELAS:
            conexao.execute(comando)


if __name__ == "__main__":
    criar()
    print("Tabelas das fichas prontas.")
