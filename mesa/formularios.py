"""O que cada formulário da tela pergunta, e como as respostas viram conteúdo da mesa.

CAMPOS descreve os formulários, e a página só desenha o que está aqui. As respostas são
guardadas em homebrew_formularios do jeito que foram preenchidas, para abrir de novo ao
editar. Editar refaz a coisa com o mesmo id, então as fichas que a usam continuam valendo.

Campo: nome, rotulo e tipo ('texto', 'longo', 'numero', 'lista', 'varios', 'marcar' ou 'linhas').
    minimo       o menor número aceito
    opcoes       a lista fixa, ou o nome de uma lista de opcoes()
    obrigatorio  precisa ser preenchido
    se           só aparece quando os outros campos do mesmo grupo têm um destes valores
    campos       em 'linhas', o que cada linha pergunta
    inteiro      ocupa a linha toda
    comum        na colagem, é perguntado uma vez para tudo o que foi colado
"""

import json
import re
import sqlite3

import homebrew
from banco import inserir, linhas
from cadastrar_itens import CABE_EM
from inventario import cabe, ler_itens
from itens import formato as i
from poderes import efeitos as p
from poderes import requisitos as r
from rituais import formato as f

ELEMENTOS = ["Conhecimento", "Energia", "Morte", "Sangue"]
CLASSES = ["Combatente", "Especialista", "Ocultista"]
DANOS = ["balístico", "corte", "impacto", "perfuração", "fogo", "frio", "eletricidade", "químico", "veneno", "mental", *ELEMENTOS]
ACOES = ["livre", "reação", "movimento", "padrão", "completa"]
MUNICOES = ["balas curtas", "balas longas", "cartuchos", "combustível", "flechas", "foguetes"]
NEX_DA_TRILHA = ["10", "40", "65", "99"]
DADOS = re.compile(r"[1-9]\d?d[1-9]\d*")
# Não entram na lista de bônus: ou pedem uma escolha, ou não são um número que se soma.
SEM_BONUS = {"atributo_escolhido", "pericia_escolhida_1", "pericia_escolhida_2", "resistencia_escolhida", "poder", "pv", "pe", "san",
             "bonus_item", "tipo_dano_arma", "prof_arma_escolhida", "san_degrau", "ataque_ou_dano", "dano_base", "automatica", "agil",
             "visibilidade", "pericias_com_carga"}

# Só um item ou uma modificação muda estes.
SO_DO_ITEM = {"atributos_todos", "categoria_item", "espaco_item", "alcance_arma", "dados_rajada"}


def _campo(nome, rotulo, tipo="texto", opcoes=None, **resto):
    return {"nome": nome, "rotulo": rotulo, "tipo": tipo} | ({"opcoes": opcoes} if opcoes else {}) | resto


def _sim(nome, rotulo, **resto):
    return _campo(nome, rotulo, "marcar", **resto)


NOME = _campo("nome", "Nome", obrigatorio=True)
DESCRICAO = _campo("descricao", "Descrição", "longo", obrigatorio=True)

_O_QUE = [["soma", "Somar um número"], ["dado", "Dar d20 a mais no teste"], ["dano", "Dar dados de dano a mais"],
          ["treina", "Treinar em uma perícia"], ["concede", "Dar uma proficiência"]]
_NO_PODER = [
    _campo("a_cada", "Vezes", "lista", [["", "uma vez"], ["5% de NEX", "a cada 5% de NEX"], ["10% de NEX", "a cada 10% de NEX"]],
           se={"o_que": ["soma"]}),
    _campo("mais_atributo", "Mais o atributo", "lista", [["", "nenhum"], *p.ATRIBUTOS], se={"o_que": ["soma", "dado"]}),
    _sim("ao_usar", "só vale ao ativar o uso", se={"_uso": [True]}),
]


def _bonus(do_poder: bool) -> dict:
    return _campo("bonus", "Bônus na ficha", "linhas", ajuda="Opcional. O que não couber aqui fica só no texto.", campos=[
        _campo("o_que", "O que faz", "lista", _O_QUE, obrigatorio=True),
        _campo("alvo", "Em quê", "lista", "alvos_do_poder" if do_poder else "alvos_do_item", obrigatorio=True, se={"o_que": ["soma", "dado"]}),
        _campo("pericia", "Perícia", "lista", "pericias", obrigatorio=True, se={"o_que": ["treina"]}),
        _campo("proficiencia", "Proficiência", "lista", "proficiencias", obrigatorio=True, se={"o_que": ["concede"]}),
        _campo("valor", "Valor", "numero", se={"o_que": ["soma", "dado"]}, ajuda="Pode ser negativo."),
        _campo("dados", "Dados", obrigatorio=True, se={"o_que": ["dano"]}, ajuda="Como 1d8."),
        _campo("tipo_de_dano", "Tipo de dano", "lista", [["", "o da arma"], *DANOS], se={"o_que": ["dano"]}),
        *(_NO_PODER if do_poder else []),
        _campo("situacao", "Só quando", ajuda="Vazio: vale sempre. Com texto, vira um lembrete na ficha."),
    ])


def _uso(do_poder: bool) -> list[dict]:
    se = {"uso": [True]}
    return [
        _sim("uso", "Tem um uso ativo (gasta PE ou ação)", inteiro=True),
        _campo("custo_pe", "Custo em PE", "numero", minimo=0, se=se, ajuda="Vazio: sem custo." if not do_poder else "Vazio: varia, veja o texto."),
        _campo("acao", "Ação", "lista", [["", "nenhuma"], *ACOES, *(["interlúdio"] * do_poder)], se=se),
        _campo("duracao", "Duração", "lista", [["", "instantâneo"], "teste", "turno", "rodada", "cena", *(["sustentada"] * do_poder)], se=se),
        _campo("uma_vez_por", "Uma vez por", "lista",
               [["", "sem limite"], "turno", "rodada", "cena", "interlúdio", "dia", "missão", "sessão"], se=se),
    ]


PODER_DE_OUTRO = [NOME, DESCRICAO, *_uso(True), _bonus(True)]

CAMPOS = {
    "poder": [
        NOME,
        _campo("tipo", "Tipo", "lista", [["geral", "Geral"], ["classe", "De classe"], ["paranormal", "Paranormal"], ["alteração", "Alteração"],
                                         ["extra", "Outro (vantagem, divisão, mutação…): não gasta vaga de poder"]],
               obrigatorio=True, comum=True),
        _campo("classes", "Classes", "varios", CLASSES, obrigatorio=True, se={"tipo": ["classe"]}, comum=True),
        _campo("elemento", "Elemento", "lista", [["", "nenhum"], *ELEMENTOS], se={"tipo": ["paranormal", "alteração"]}, comum=True),
        DESCRICAO,
        _campo("afinidade", "Com afinidade", "longo", se={"tipo": ["paranormal"]}),
        _sim("repetivel", "Pode ser escolhido mais de uma vez", inteiro=True),
        _campo("requisitos", "Pré-requisitos", "linhas", campos=[
            _campo("o_que", "Exige", "lista",
                   [["atributo", "Atributo mínimo"], ["pericia", "Treinado em"], ["nex", "NEX mínimo"], ["poder", "Já ter o poder"]],
                   obrigatorio=True),
            _campo("atributo", "Atributo", "lista", [*p.ATRIBUTOS], obrigatorio=True, se={"o_que": ["atributo"]}),
            _campo("valor", "Mínimo", "numero", minimo=1, obrigatorio=True, se={"o_que": ["atributo", "nex"]}),
            _campo("pericia", "Perícia", "lista", "pericias", obrigatorio=True, se={"o_que": ["pericia"]}),
            _campo("poder", "Poder", "lista", "poderes", obrigatorio=True, se={"o_que": ["poder"]}),
        ]),
        *_uso(True), _bonus(True),
    ],
    "origem": [
        NOME, DESCRICAO,
        _campo("pericias", "Perícias treinadas", "varios", "pericias"),
        _campo("escolher", "Mais quantas à escolha", "lista", [["", "nenhuma"], "1", "2"]),
        _campo("regra", "Escolher entre quais", se={"escolher": ["1", "2"]}, ajuda="Vazio: qualquer uma."),
        _campo("poder", "Poder da origem", "linhas", fixas=1, campos=PODER_DE_OUTRO),
    ],
    "trilha": [
        NOME,
        _campo("classe", "Classe", "lista", [["", "Qualquer uma"], *CLASSES], comum=True),
        DESCRICAO,
        _campo("poderes", "Poderes", "linhas", campos=[
            _campo("nex", "NEX", "lista", [[n, f"NEX {n}%"] for n in NEX_DA_TRILHA], obrigatorio=True), *PODER_DE_OUTRO]),
    ],
    "item": [
        NOME,
        _campo("tipo", "Tipo", "lista", ["arma", "munição", "proteção", "acessório", "explosivo", "medicamento", "operacional", "paranormal",
                                         "amaldiçoado"], obrigatorio=True, comum=True),
        _campo("categoria", "Categoria", "lista", [["0", "0"], ["1", "I"], ["2", "II"], ["3", "III"], ["4", "IV"]], obrigatorio=True, comum=True),
        _campo("espacos", "Espaços", obrigatorio=True, padrao="1", ajuda="Aceita 0,5."),
        _campo("elemento", "Elemento", "lista", [*ELEMENTOS, "Medo"], obrigatorio=True, se={"tipo": ["amaldiçoado"]}, comum=True),
        DESCRICAO,
        _campo("proficiencia", "Proficiência", "lista", ["simples", "tática", "pesada"], obrigatorio=True, se={"tipo": ["arma"]}),
        _campo("classe", "Classe da arma", "lista", ["corpo a corpo", "arremesso", "disparo", "fogo"], obrigatorio=True, se={"tipo": ["arma"]}),
        _campo("empunhadura", "Empunhadura", "lista", ["leve", "uma mão", "duas mãos"], obrigatorio=True, se={"tipo": ["arma"]}),
        _campo("dano", "Dano", obrigatorio=True, se={"tipo": ["arma"]}, ajuda="Como 1d8."),
        _campo("tipo_de_dano", "Tipo de dano", "lista", DANOS, obrigatorio=True, se={"tipo": ["arma"]}),
        _campo("margem", "Margem de ameaça", "numero", padrao=20, se={"tipo": ["arma"]}),
        _campo("multiplicador", "Multiplicador", "numero", padrao=2, se={"tipo": ["arma"]}),
        _campo("alcance", "Alcance", "lista", [["", "nenhum"], "curto", "médio", "longo", "extremo"], se={"tipo": ["arma"]}),
        _campo("municao", "Munição", "lista", [["", "nenhuma"], *MUNICOES], se={"tipo": ["arma"]}),
        _sim("agil", "Ágil", se={"tipo": ["arma"]}), _sim("automatica", "Automática", se={"tipo": ["arma"]}),
        _campo("qual_municao", "Munição", "lista", MUNICOES, obrigatorio=True, se={"tipo": ["munição"]}),
        _campo("dura", "Dura quantas cenas", "numero", padrao=1, minimo=1, se={"tipo": ["munição"]}),
        _campo("peso", "Peso", "lista", ["leve", "pesada", "escudo"], obrigatorio=True, se={"tipo": ["proteção"]}),
        _campo("defesa", "Defesa", "numero", minimo=0, obrigatorio=True, se={"tipo": ["proteção"]}),
        _sim("vestimenta", "É uma vestimenta", se={"tipo": ["acessório", "operacional", "paranormal", "amaldiçoado"]}),
        *_uso(False),
        _campo("uso_texto", "O que o uso faz", obrigatorio=True, se={"uso": [True]}),
        _bonus(False),
    ],
    "modificacao": [
        NOME,
        _campo("elemento", "Elemento", "lista",
               [["", "nenhum: é uma modificação"], *([e, f"{e}: é uma maldição"] for e in [*ELEMENTOS, "Medo"])], comum=True),
        _campo("cabe_em", "Cabe em", "lista", re.findall(r"'([^']+)'", CABE_EM), obrigatorio=True, comum=True),
        DESCRICAO, *_uso(False),
        _campo("uso_texto", "O que o uso faz", obrigatorio=True, se={"uso": [True]}),
        _bonus(False),
    ],
    "ritual": [
        NOME,
        _campo("elemento", "Elemento", "lista", [*ELEMENTOS, "Medo"], obrigatorio=True, comum=True,
               ajuda="Se tiver dois, escolha um e diga no texto."),
        _campo("circulo", "Círculo", "lista", ["1", "2", "3", "4"], obrigatorio=True, comum=True),
        _campo("execucao", "Execução", "lista", ["livre", "reação", "movimento", "padrão", "completa", "1 minuto", "10 minutos", "1 dia",
                                                 ["especial", "outra (diga no texto)"]], obrigatorio=True),
        _campo("alcance", "Alcance", "lista", ["pessoal", "toque", "1,5m", "curto", "médio", "longo", "extremo", "ilimitado",
                                               ["especial", "outro (diga no texto)"]], obrigatorio=True),
        _campo("onde", "Afeta", "lista", ["alvo", "área", "efeito"], obrigatorio=True, padrao="alvo"),
        _campo("em_que", "Qual alvo, área ou efeito", obrigatorio=True, ajuda="Como: 1 ser."),
        _campo("duracao", "Duração", "lista", ["instantânea", "cena", "sustentada", "rodadas", "1 hora", "1 dia", "permanente",
                                               ["especial", "outra (diga no texto)"]], obrigatorio=True),
        _campo("rodadas", "Quantas rodadas", "numero", minimo=1, obrigatorio=True, se={"duracao": ["rodadas"]}),
        _campo("resistencia", "Resistência", "lista", [["", "nenhuma"], *p.TESTES_DE_RESISTENCIA]),
        _campo("se_resistir", "Se resistir", "lista", ["anula", "parcial", "reduz à metade", "desacredita"], obrigatorio=True,
               se={"resistencia": [*p.TESTES_DE_RESISTENCIA]}),
        DESCRICAO,
        _campo("dano", "Dano", ajuda="Opcional, como 4d8."),
        _campo("tipo_de_dano", "Tipo de dano", "lista", [["", "nenhum"], *DANOS]),
        *(campo for forma, nome in (("discente", "Discente"), ("verdadeira", "Verdadeira")) for campo in (
            _sim(forma, f"Tem forma {nome}", inteiro=True),
            _campo(f"{forma}_pe", f"{nome}: PE a mais", "numero", minimo=1, obrigatorio=True, se={forma: [True]}),
            _campo(f"{forma}_circulo", f"{nome}: exige círculo", "lista", [["", "nenhum"], "2", "3", "4"], se={forma: [True]}),
            _sim(f"{forma}_afinidade", f"{nome}: exige afinidade", se={forma: [True]}),
            _campo(f"{forma}_dano", f"{nome}: dano", se={forma: [True]}, ajuda="Vazio: não muda."),
            _campo(f"{forma}_descricao", f"{nome}: o que muda", "longo", obrigatorio=True, se={forma: [True]}))),
        _campo("bonus", "Bônus enquanto dura", "linhas", campos=[
            _campo("alvo", "Em quê", "lista", "alvos_do_poder", obrigatorio=True), _campo("valor", "Valor", "numero", obrigatorio=True),
            _campo("situacao", "Só quando")]),
    ],
    "condicao": [
        NOME, DESCRICAO,
        _campo("tipo", "Tipo", "lista", [["", "nenhum"], "fadiga", "medo", "mental", "paralisia", "sentidos"], comum=True),
        _campo("vira", "Se receber de novo, vira", "lista", "condicoes"),
    ],
    "pericia": [
        NOME, DESCRICAO, _campo("atributo", "Atributo", "lista", [*p.ATRIBUTOS], obrigatorio=True),
        _sim("somente_treinada", "Só treinado pode usar"), _sim("sofre_carga", "Sofre com a carga"), _sim("usa_kit", "Precisa de kit"),
    ],
}

NOMES = {"poder": "Poder", "origem": "Origem", "trilha": "Trilha", "item": "Item", "modificacao": "Modificação ou maldição",
         "ritual": "Ritual", "condicao": "Condição", "pericia": "Perícia"}
TABELA = {"poder": "poderes", "origem": "origens", "trilha": "trilhas", "item": "itens", "modificacao": "modificacoes",
          "ritual": "rituais", "condicao": "condicoes", "pericia": "pericias"}


GRUPOS_DE_ALVOS = {1: "Atributos", 2: "Máximos e limites", 3: "Perícias e testes", 4: "Defesa e resistências", 5: "Ataque, itens e rituais",
                   6: "Cenas"}


def opcoes(conexao: sqlite3.Connection) -> dict[str, list]:
    """As listas que dependem do banco, com o que a mesa já criou."""
    alvos = linhas(conexao, "SELECT codigo, nome, etapa FROM alvos ORDER BY etapa, id")

    def nomes(sql):
        return [nome for (nome,) in conexao.execute(sql)]
    do_item = [[a["codigo"], a["nome"].removeprefix("Perícia: ").removeprefix("Atributo: "), GRUPOS_DE_ALVOS[a["etapa"]]]
               for a in alvos if a["codigo"] not in SEM_BONUS and not a["codigo"].startswith("prof_")]
    return {
        "alvos_do_item": do_item, "alvos_do_poder": [a for a in do_item if a[0] not in SO_DO_ITEM],
        "proficiencias": [[a["codigo"], a["nome"].removeprefix("Proficiência com ")] for a in alvos
                          if a["codigo"].startswith("prof_") and a["codigo"] not in SEM_BONUS],
        "pericias": nomes("SELECT nome FROM pericias ORDER BY nome"),
        "condicoes": [["", "nada"], *nomes("SELECT nome FROM condicoes ORDER BY nome")],
        "poderes": [[str(id_), nome] for id_, nome in conexao.execute(
            "SELECT id, nome FROM poderes WHERE tipo IN ('geral', 'classe', 'paranormal', 'extra') ORDER BY nome")],
    }


# Conferir as respostas
def _vazio(valor) -> bool:
    return valor in (None, "", False) or valor == []


def _aparece(campo: dict, respostas: dict) -> bool:
    return all(respostas.get(nome) in valores for nome, valores in campo.get("se", {}).items() if not nome.startswith("_"))


def conferir(campos: list[dict], respostas: dict, listas: dict, onde: str = "") -> tuple[dict, list[str]]:
    """As respostas só com o que vale, nos tipos certos, e o que está errado, em português."""
    certas, erros = {}, []
    for campo in campos:
        nome, rotulo, valor = campo["nome"], onde + campo["rotulo"], respostas.get(campo["nome"])
        if isinstance(valor, str):
            valor = valor.strip()
        if not _aparece(campo, certas):
            continue
        if _vazio(valor):
            if "padrao" in campo:
                certas[nome] = campo["padrao"]
            elif campo.get("obrigatorio"):
                erros.append(f"{rotulo}: falta preencher")
            continue
        if campo["tipo"] in ("numero", "passo"):
            if not re.fullmatch(r"[+-]?\d+", str(valor)):
                erros.append(f"{rotulo}: precisa ser um número inteiro")
                continue
            valor = int(valor)
            if valor < campo.get("minimo", valor):
                erros.append(f"{rotulo}: precisa ser {campo['minimo']} ou mais")
                continue
            if valor > campo.get("maximo", valor):
                erros.append(f"{rotulo}: precisa ser {campo['maximo']} ou menos")
                continue
        elif campo["tipo"] in ("lista", "varios"):
            aceitas = [o[0] if isinstance(o, list) else o for o in
                       (listas[campo["opcoes"]] if isinstance(campo["opcoes"], str) else campo["opcoes"])]
            if errados := [v for v in (valor if campo["tipo"] == "varios" else [valor]) if v not in aceitas]:
                erros.append(f"{rotulo}: não existe a opção {', '.join(map(str, errados))}")
                continue
        elif campo["tipo"] == "linhas":
            conferidas = [conferir(campo["campos"], linha, listas, f"{rotulo} {n}, ") for n, linha in enumerate(valor, 1)]
            valor = [linha for linha, _ in conferidas]
            erros += [erro for _, da_linha in conferidas for erro in da_linha]
        elif nome.endswith("dados") or nome == "dano" or nome.endswith("_dano"):
            valor = valor.replace(" ", "").lower()
            if not DADOS.fullmatch(valor):
                erros.append(f"{rotulo}: escreva como 1d8 ou 2d6")
        certas[nome] = valor
    return certas, erros


# Das respostas para os formatos do livro
def _alvo_id(conexao, codigo: str) -> int:
    return conexao.execute("SELECT id FROM alvos WHERE codigo = ?", (codigo,)).fetchone()[0]


def _efeitos_do_poder(conexao, respostas: dict) -> list:
    sempre, ao_usar = [], []
    for b in respostas.get("bonus", []):
        extra = {campo: b[campo] for campo in ("a_cada", "mais_atributo", "situacao") if b.get(campo)}
        if b["o_que"] in ("soma", "dado"):
            if "valor" not in b and "mais_atributo" not in b:
                raise ValueError("Bônus: falta o valor")
            if "a_cada" in extra and "valor" not in b:
                raise ValueError("Bônus: para repetir pelo NEX, preencha o valor")
            efeito = (p.soma if b["o_que"] == "soma" else p.dado)(_alvo_id(conexao, b["alvo"]), b.get("valor"), **extra)
        elif b["o_que"] == "dano":
            efeito = p.soma("dano", mais_dados=b["dados"], tipo_de_dano=b.get("tipo_de_dano"), **extra)
        elif b["o_que"] == "treina":
            pericia = conexao.execute("SELECT id FROM pericias WHERE nome = ?", (b["pericia"],)).fetchone()[0]
            alvo = conexao.execute("SELECT id FROM alvos WHERE pericia_id = ?", (pericia,)).fetchone()[0]
            efeito = p.treina(alvo, **extra)
        else:
            efeito = p.concede(b["proficiencia"], **extra)
        (ao_usar if b.get("ao_usar") and respostas.get("uso") else sempre).append(efeito)
    if respostas.get("uso"):
        campos = {campo: respostas[campo] for campo in ("acao", "duracao", "uma_vez_por") if respostas.get(campo)}
        if campos.get("duracao") == "sustentada":
            campos["custo_pe_para_manter"] = 1
        sempre.append(p.usa(respostas.get("custo_pe"), *ao_usar, **campos))
    return sempre


def _habilidades(conexao, respostas: dict) -> list:
    """O que um item ou uma modificação faz, no formato de itens/formato.py."""
    habilidades = []
    for b in respostas.get("bonus", []):
        situacao = {"situacao": b["situacao"]} if b.get("situacao") else {}
        if b["o_que"] == "dano":
            habilidades.append(i.quando("ao acertar", i.dano(b["dados"], b.get("tipo_de_dano") or "da arma", **situacao)))
            continue
        if b["o_que"] in ("soma", "dado"):
            if "valor" not in b:
                raise ValueError("Bônus: falta o valor")
            efeito = (i.soma if b["o_que"] == "soma" else i.dado)(b["alvo"], b["valor"], **situacao)
        elif b["o_que"] == "treina":
            alvo = conexao.execute("SELECT codigo FROM alvos WHERE nome = ?", (f"Perícia: {b['pericia']}",)).fetchone()[0]
            efeito = i.muda(alvo, "treinar", valor=2, **situacao)
        else:
            efeito = i.muda(b["proficiencia"], "conceder", **situacao)
        habilidades.append(i.sempre(efeito))
    if respostas.get("uso"):
        campos = {campo: respostas[campo] for campo in ("duracao", "uma_vez_por") if respostas.get(campo)}
        campos["custo_pe"] = respostas.get("custo_pe") or None
        habilidades.append(i.ao_ativar(respostas.get("acao"), i.regra(respostas["uso_texto"]), **campos))
    return habilidades


def _poder(conexao, tipo: str, respostas: dict, id_: int | None, **campos) -> int:
    requisitos = []
    for q in respostas.get("requisitos", []):
        if q["o_que"] == "pericia":
            pericia_id = conexao.execute("SELECT id FROM pericias WHERE nome = ?", (q["pericia"],)).fetchone()[0]
            requisitos.append({"tabela": "requisito_pericias", "pericia_id": pericia_id, "ou_pericia_id": None, "grau_minimo": 1})
        elif q["o_que"] == "nex":
            if q["valor"] not in (*range(5, 100, 5), 99):
                raise ValueError("NEX mínimo: vai de 5 em 5, até 95, ou é 99")
            requisitos.append(r.nex(q["valor"]))
        else:
            requisitos.append(r.atributo(q["atributo"], q["valor"]) if q["o_que"] == "atributo" else r.poder(int(q["poder"])))
    return homebrew.criar_poder(conexao, respostas["nome"], tipo, respostas["descricao"], *_efeitos_do_poder(conexao, respostas),
                                requisitos=requisitos, classes=respostas.get("classes", ()), id_=id_, elemento=respostas.get("elemento"),
                                afinidade=respostas.get("afinidade"), repetivel=int(respostas.get("repetivel", False)), **campos)


def _origem(conexao, respostas: dict, id_: int | None) -> int:
    antigo = conexao.execute("SELECT poder_id FROM origens WHERE id = ?", (id_,)).fetchone()
    if antigo:
        homebrew.apagar(conexao, "origens", id_)
        homebrew.apagar(conexao, "poderes", antigo[0])
    if not respostas.get("poder"):
        raise ValueError("Poder da origem: falta preencher")
    poder_id = _poder(conexao, "origem", respostas["poder"][0], antigo[0] if antigo else None)
    return homebrew.criar_origem(conexao, respostas["nome"], respostas["descricao"], poder_id, respostas.get("pericias", ()),
                                 escolher=int(respostas.get("escolher") or 0), regra=respostas.get("regra"), id_=id_)


def _trilha(conexao, respostas: dict, id_: int | None) -> int:
    antigos = {}
    for poder_id, nex in conexao.execute("SELECT id, ganho_no_nex FROM poderes WHERE trilha_id = ? ORDER BY id", (id_,)).fetchall():
        antigos.setdefault(nex, []).append(poder_id)
        homebrew.apagar(conexao, "poderes", poder_id)
    if id_ is not None:
        # Sem classe, a comparação dá vazio e não acha ninguém.
        de_outra = conexao.execute("""SELECT p.nome FROM personagens p JOIN classes c ON c.id = p.classe_id
                                      WHERE p.trilha_id = ? AND c.nome <> ?""", (id_, respostas.get("classe"))).fetchone()
        if de_outra:
            raise ValueError(f"Classe: {de_outra[0]} já segue esta trilha e é de outra classe")
        homebrew.apagar(conexao, "trilhas", id_)
    trilha_id = homebrew.criar_trilha(conexao, respostas["nome"], respostas.get("classe"), respostas["descricao"], id_=id_)
    for poder in respostas.get("poderes", []):
        nex = int(poder["nex"])
        mesmo = antigos[nex].pop(0) if antigos.get(nex) else None
        _poder(conexao, "trilha", poder, mesmo, trilha=trilha_id, ganho_no_nex=nex)
    return trilha_id


def _item(conexao, respostas: dict, id_: int | None) -> int:
    tipo = respostas["tipo"]
    try:
        espacos = float(respostas["espacos"].replace(",", "."))
    except ValueError:
        espacos = -1
    if not 0 <= espacos < 1000:
        raise ValueError("Espaços: precisa ser um número, como 1 ou 0,5")
    campos = {}
    if tipo == "arma":
        if respostas["classe"] != "corpo a corpo" and not respostas.get("alcance"):
            raise ValueError("Alcance: falta preencher, porque a arma é de distância")
        if not 2 <= respostas["margem"] <= 20 or respostas["multiplicador"] < 2:
            raise ValueError("Crítico: a margem vai de 2 a 20, e o multiplicador é 2 ou mais")
        de_perto = respostas["classe"] == "corpo a corpo"
        campos["arma"] = i.arma(respostas["proficiencia"], respostas["empunhadura"], respostas["classe"], respostas["dano"],
                                respostas["tipo_de_dano"], margem=respostas["margem"], multiplicador=respostas["multiplicador"], alcance=respostas.get("alcance"),
                                municao=respostas.get("municao"), agil=respostas.get("agil", False), automatica=respostas.get("automatica", False),
                                arremessavel=de_perto and bool(respostas.get("alcance")))
    elif tipo == "munição":
        campos["municao"] = (respostas["qual_municao"], respostas["dura"], "cenas")
    elif tipo == "proteção":
        campos["protecao"] = (respostas["peso"], respostas["defesa"])
    vestimenta = respostas.get("vestimenta", False)
    modo = ("vestido" if vestimenta or tipo == "acessório" or tipo == "proteção" and respostas["peso"] != "escudo"
            else {"munição": "guardado", "explosivo": "consumido", "medicamento": "consumido"}.get(tipo, "empunhado"))
    return homebrew.criar_item(conexao, respostas["nome"], tipo, respostas["descricao"], *_habilidades(conexao, respostas), id_=id_,
                               categoria=int(respostas["categoria"]), espacos=espacos, modo=modo, vestimenta=int(vestimenta),
                               elemento=respostas.get("elemento"), **campos)


def _modificacao(conexao, respostas: dict, id_: int | None) -> int:
    campos = {"elemento": respostas["elemento"]} if respostas.get("elemento") else {}
    return homebrew.criar_modificacao(conexao, respostas["nome"], respostas["cabe_em"], respostas["descricao"],
                                      *_habilidades(conexao, respostas), id_=id_, **campos)


def _ritual(conexao, respostas: dict, id_: int | None) -> int:
    dano_de = respostas.get("tipo_de_dano")
    formas = [forma for forma in ("discente", "verdadeira") if respostas.get(forma)]
    if not dano_de and any(respostas.get(campo) for campo in ("dano", "discente_dano", "verdadeira_dano")):
        raise ValueError("Tipo de dano: falta preencher")

    def dano(campo):
        return [f.dano(respostas[campo], dano_de)] if respostas.get(campo) else []
    bonus = [f.soma(_alvo_id(conexao, b["alvo"]), b["valor"], **({"situacao": b["situacao"]} if b.get("situacao") else {}))
             for b in respostas.get("bonus", [])]
    basica = f.basica(respostas["execucao"], respostas["alcance"], respostas["em_que"], respostas["duracao"], respostas["descricao"],
                      *dano("dano"), *bonus, onde=respostas["onde"], rodadas=respostas.get("rodadas"),
                      resistencia=(respostas["resistencia"], respostas["se_resistir"]) if respostas.get("resistencia") else None)
    outras = {forma: f.muda(respostas[f"{forma}_pe"], respostas[f"{forma}_descricao"], *dano(f"{forma}_dano"),
                            circulo=int(respostas[f"{forma}_circulo"]) if respostas.get(f"{forma}_circulo") else None,
                            afinidade=respostas.get(f"{forma}_afinidade", False)) for forma in formas}
    return homebrew.criar_ritual(conexao, respostas["nome"], int(respostas["circulo"]), respostas["elemento"], respostas["descricao"],
                                 basica, **outras, id_=id_)


def _pericia(conexao, respostas: dict, id_: int | None) -> int:
    marcados = {campo: respostas.get(campo, False) for campo in ("somente_treinada", "sofre_carga", "usa_kit")}
    if id_ is None:
        return homebrew.criar_pericia(conexao, respostas["nome"], respostas["descricao"], respostas["atributo"], **marcados)
    # Os personagens já têm a perícia, então ela é mudada no lugar.
    conexao.execute("""UPDATE pericias SET nome = ?, descricao = ?, atributo_padrao = ?, somente_treinada = ?, sofre_carga = ?, usa_kit = ?
                       WHERE id = ?""",
                    (respostas["nome"], respostas["descricao"], respostas["atributo"], *map(int, marcados.values()), id_))
    conexao.execute("UPDATE alvos SET nome = ? WHERE pericia_id = ?", (f"Perícia: {respostas['nome']}", id_))
    return id_


def _condicao(conexao, respostas: dict, id_: int | None) -> int:
    return homebrew.criar_condicao(conexao, respostas["nome"], respostas["descricao"],
                                   tipo=respostas.get("tipo"), vira=respostas.get("vira"), id_=id_)


_REFAZ_SOZINHO = {"origem": _origem, "trilha": _trilha, "pericia": _pericia}
_CRIA = {"poder": lambda conexao, respostas, id_: _poder(conexao, respostas["tipo"], respostas, id_),
         "item": _item, "modificacao": _modificacao, "ritual": _ritual, "condicao": _condicao}


# O que a tela chama
def salvar(conexao: sqlite3.Connection, tipo: str, respostas: dict, id_: int | None = None) -> int:
    """Cria ou, com id_, refaz. Fica para quem chamou confirmar a transação, que já precisa estar aberta.

    Ao refazer, as ligações só são conferidas no fim: as fichas apontam para o mesmo id.
    """
    if id_ is not None:
        abrir(conexao, tipo, id_)  # recusa o que não foi criado por esta tela
    respostas, erros = conferir(CAMPOS[tipo], respostas, opcoes(conexao))
    if erros:
        raise ValueError("\n".join(erros))
    if id_ is not None:
        conexao.execute("PRAGMA defer_foreign_keys = ON")
        if tipo not in _REFAZ_SOZINHO:
            homebrew.apagar(conexao, TABELA[tipo], id_)
    novo = (_REFAZ_SOZINHO | _CRIA)[tipo](conexao, respostas, id_)
    conexao.execute("DELETE FROM homebrew_formularios WHERE tipo = ? AND registro_id = ?", (tipo, novo))
    inserir(conexao, "homebrew_formularios", {"tipo": tipo, "registro_id": novo, "respostas": json.dumps(respostas, ensure_ascii=False)})
    return novo


def apagar(conexao: sqlite3.Connection, tipo: str, id_: int) -> None:
    """Apaga com o que veio junto: o poder da origem e os da trilha."""
    poderes = []
    if tipo == "origem":
        poderes = conexao.execute("SELECT poder_id FROM origens WHERE id = ?", (id_,)).fetchall()
        homebrew.apagar(conexao, "origens", id_)
    elif tipo == "trilha":
        poderes = conexao.execute("SELECT id FROM poderes WHERE trilha_id = ?", (id_,)).fetchall()
    for (poder_id,) in poderes:
        homebrew.apagar(conexao, "poderes", poder_id)
    if tipo != "origem":
        homebrew.apagar(conexao, TABELA[tipo], id_)
    conexao.execute("DELETE FROM homebrew_formularios WHERE tipo = ? AND registro_id = ?", (tipo, id_))


def listar(conexao: sqlite3.Connection) -> list[dict]:
    """O que a mesa criou. O que foi feito por código, sem formulário, aparece mas não abre para editar."""
    tudo = []
    for tipo, tabela in TABELA.items():
        so_soltos = "AND tipo NOT IN ('origem', 'trilha')" if tipo == "poder" else ""
        tudo += linhas(conexao, f"""
            SELECT ? AS tipo, t.id, t.nome, t.descricao, h.registro_id IS NOT NULL AS editavel
            FROM {tabela} t LEFT JOIN homebrew_formularios h ON h.tipo = ? AND h.registro_id = t.id
            WHERE t.id >= ? {so_soltos.replace('tipo NOT', 't.tipo NOT')} ORDER BY t.nome""", tipo, tipo, homebrew.PRIMEIRO_ID)
    return tudo


def abrir(conexao: sqlite3.Connection, tipo: str, id_: int) -> dict:
    achado = conexao.execute("SELECT respostas FROM homebrew_formularios WHERE tipo = ? AND registro_id = ?", (tipo, id_)).fetchone()
    if not achado:
        raise ValueError("isto não foi criado por esta tela")
    return json.loads(achado[0])


def previa(conexao: sqlite3.Connection, tipo: str, respostas: dict, id_: int | None = None) -> list[str]:
    """As linhas que mudam na ficha de um personagem de exemplo. Quem chama desfaz a transação."""
    from ficha import calcular, mostrar
    from personagens import aprender_ritual, ativar_ritual, criar, dar_poder, modificar_item, pegar_item

    novo = salvar(conexao, tipo, respostas, id_)
    classe = {"ritual": "Ocultista", "trilha": respostas.get("classe") or "Combatente"}.get(tipo, "Combatente")

    def exemplo(**campos):
        return criar(conexao, "Exemplo", campos.pop("origem", "Policial"), classe, dict.fromkeys(p.ATRIBUTOS, 2), nex=99, **campos)

    def ficha(personagem):
        """Sem os números de linha, que mudam de um exemplo para o outro."""
        return re.sub(r"(?m)^(\s*)\[\d+\] ", r"\1", mostrar(calcular(conexao, personagem))).split("\n")
    personagem = exemplo(**({"origem": novo} if tipo == "origem" else {"trilha": novo} if tipo == "trilha" else {}))
    antes = ficha(exemplo() if tipo in ("origem", "trilha") else personagem)
    if tipo == "poder":
        dar_poder(conexao, personagem, novo, como="mestre")
    elif tipo == "item":
        pegar_item(conexao, personagem, novo, em_uso=True)
    elif tipo == "modificacao":
        cabem = conexao.execute("SELECT id FROM itens WHERE escolhe IS NULL AND id < ? AND id NOT IN (SELECT item_id FROM poder_itens) ORDER BY id",
                                (homebrew.PRIMEIRO_ID,)).fetchall()
        for (item_id,) in cabem:
            linha = pegar_item(conexao, personagem, item_id, em_uso=True)
            item = next(x for x in ler_itens(conexao, personagem) if x["id"] == linha)
            if cabe({"cabe_em": respostas["cabe_em"]}, item):
                break
            conexao.execute("DELETE FROM personagem_itens WHERE id = ?", (linha,))
        antes = ficha(personagem)
        modificar_item(conexao, linha, novo)
    elif tipo == "ritual":
        aprender_ritual(conexao, personagem, novo)
        if respostas.get("bonus"):
            ativar_ritual(conexao, personagem, novo)
    elif tipo in ("condicao", "pericia"):
        return [linha for linha in antes if respostas["nome"] in linha]
    return [linha for linha in ficha(personagem) if linha.strip() and linha not in antes]
