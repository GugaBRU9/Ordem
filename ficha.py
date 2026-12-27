"""Calcula a ficha de um personagem a partir do que está guardado no banco.

Aqui nada é gravado. Cada valor vem com a conta: uma lista de (motivo, valor).

    python ficha.py        lista os personagens
    python ficha.py 1      mostra a ficha do personagem 1

E um ataque dele, com o que ele usar. "desarmado" é sem arma, e o modo vai depois de ":":

    python ficha.py 1 Katana Energética "Ataque Especial: +15=5"
    python ficha.py 1 Faca:arremessada
"""

import json
import sqlite3
import sys
import unicodedata
from collections import defaultdict
from contextlib import closing

import inventario
from ataques import CONDICOES as CONDICOES_DO_ATAQUE
from ataques import ASSASSINAR, ATAQUE_FURTIVO, COM_A_ARMA, PERICIAS_DE_ATAQUE, SE_ACERTAR, SITUACOES, Ataques, texto_da_opcao, texto_do_dano
from banco import conectar, linhas
from contas import aplicar_ajustes, numero, sem_acumular, texto_da_conta, total
from inventario import DO_ITEM, MUDAM_O_ATAQUE

ATRIBUTOS = ("AGI", "FOR", "INT", "PRE", "VIG")
GRAUS = ("destreinado", "treinado", "veterano", "expert")
TRANSCENDER = 85
PELA_EXPOSICAO = ("paranormal", "alteração")
ESCOLHIDOS = {"pericia_escolhida_1": "perícia 1", "pericia_escolhida_2": "perícia 2",
              "atributo_escolhido": "atributo", "resistencia_escolhida": "elemento"}

CUSTO_DO_CIRCULO = {1: 1, 2: 3, 3: 6, 4: 10}
# Em custo_rituais e dt_rituais, estas olham o ritual, e não o momento.
DO_RITUAL = ("elemento_escolhido", "ritual_escolhido", "ritual_pessoal")

# O jogador liga estas ao calcular: calcular(conexao, 1, {"cena_de_acao"}).
# protecao_pesada também é ligada sozinha por uma proteção pesada em uso.
CONDICOES = ("cena_de_acao", "etapa_ritualistica", "protecao_pesada")
# Estas dependem de cada arma ou item, e não do momento.
DOS_ITENS = (*CONDICOES_DO_ATAQUE, "item_escolhido", "equipamento_geral")
CREDITOS = ("baixo", "médio", "alto", "ilimitado")
CATEGORIAS = ("0", "I", "II", "III", "IV")
SOBREVIVENTE = 5
# O Sobrevivente que vira Combatente (1), Especialista (2) ou Ocultista (3) soma isto ao que já tinha, em vez do inicial da classe.
TREINAMENTO_ESPECIAL = {1: {"pv": 8}, 2: {"pv": 4, "pe": 1, "san": 4}, 3: {"pe": 2, "san": 8}}
# Classe: o poder de trilha que ele perde ao virar agente, e o que passa a custar 1 PE a menos no lugar.
# Pancada Forte por Ataque Especial, e Entendido por Perito.
PERDE_AO_VIRAR = {1: (295, 157), 2: (297, 159)}


def virou_agente(personagem: dict) -> bool:
    """Era Sobrevivente: o estágio em que parou continua guardado."""
    return personagem["estagio"] is not None and personagem["progride_por"] == "NEX"


def ler_personagem(conexao: sqlite3.Connection, personagem_id: int) -> dict:
    """A linha do personagem, com a classe e os graus de progressão.

    degrau_nex vai de 0 a 20 e segue o NEX: em NEX 18% é 3, o de NEX 15% (nex_do_degrau). degrau é o que vale para classe, trilha e
    origem: o nível, se a regra de nível está ligada, ou o do NEX.
    """
    achados = linhas(conexao, """
        SELECT p.*, o.nome AS origem, c.nome AS classe, t.nome AS trilha, t.classe_id AS classe_da_trilha, t.sofre_alteracoes,
               c.progride_por, c.pv_inicial, c.pv_ao_subir, c.pe_inicial, c.pe_ao_subir, c.san_inicial,
               c.san_ao_subir, c.pd_inicial, c.pd_ao_subir, c.soma_atributo_ao_subir,
               n.nivel AS degrau_nex, n.nex AS nex_do_degrau, coalesce(p.nivel, n.nivel) AS degrau,
               coalesce((SELECT nex FROM niveis WHERE nivel = p.nivel), p.nex) AS nex_da_classe
        FROM personagens p JOIN origens o ON o.id = p.origem_id JOIN classes c ON c.id = p.classe_id
        LEFT JOIN trilhas t ON t.id = p.trilha_id JOIN niveis n ON n.nex = (SELECT max(nex) FROM niveis WHERE nex <= p.nex)
        WHERE p.id = ?""", personagem_id)
    if not achados:
        raise ValueError(f"não existe personagem com id {personagem_id}")
    return achados[0]


def poderes_ativos(conexao: sqlite3.Connection, personagem: dict) -> list[dict]:
    """Os poderes que valem agora, com as escolhas feitas.

    Poder recebido em um NEX, nível ou estágio acima do atual continua guardado, mas não vale.
    """
    todos = linhas(conexao, """
        SELECT pp.*, p.nome, p.tipo, p.elemento, p.repetivel
        FROM personagem_poderes pp JOIN poderes p ON p.id = pp.poder_id
        WHERE pp.personagem_id = ? ORDER BY pp.id""", personagem["id"])
    por_id = {poder["id"]: poder for poder in todos}

    def vale(poder):
        if poder["como_recebeu"] == "outro poder":
            return vale(por_id[poder["vem_de_id"]])
        if poder["como_recebeu"] in ("origem", "mestre"):
            return True
        if poder["no_estagio"] is not None:
            return poder["no_estagio"] <= (personagem["estagio"] or 0)
        return poder["no_nex"] <= personagem["nex" if poder["como_recebeu"] == "exposição" else "nex_da_classe"]

    escolhas = defaultdict(dict)
    for e in linhas(conexao, """
            SELECT e.* FROM personagem_poder_escolhas e JOIN personagem_poderes pp ON pp.id = e.personagem_poder_id
            WHERE pp.personagem_id = ?""", personagem["id"]):
        escolhas[e["personagem_poder_id"]][e["escolha"]] = next(
            e[campo] for campo in ("pericia_id", "atributo", "elemento", "ritual_id", "texto") if e[campo] is not None)
    ativos = [poder | {"escolhas": escolhas[poder["id"]]} for poder in todos if vale(poder)]
    if virou_agente(personagem) and personagem["classe_id"] in PERDE_AO_VIRAR:
        perdido, barateado = PERDE_AO_VIRAR[personagem["classe_id"]]
        if any(poder["poder_id"] == perdido for poder in ativos):
            ativos = [poder | {"desconto": int(poder["poder_id"] == barateado)} for poder in ativos if poder["poder_id"] != perdido]
    # A segunda vez, pela afinidade, melhora a primeira: usa as mesmas escolhas.
    primeira = {poder["poder_id"]: poder for poder in reversed(ativos) if not poder["pela_afinidade"]}
    for poder in ativos:
        if poder["pela_afinidade"] and poder["poder_id"] in primeira:
            poder["escolhas"] = primeira[poder["poder_id"]]["escolhas"]
    return ativos


def multiplicador(a_cada: str | None, degrau: int) -> int:
    return {None: 1, "5% de NEX": degrau, "10% de NEX": degrau // 2, "NEX ímpar": (degrau + 1) // 2}[a_cada]


def _codigo_da_resistencia(elemento: str) -> str:
    return "resistencia_" + unicodedata.normalize("NFD", elemento).encode("ascii", "ignore").decode().lower()


def efeitos_ativos(conexao: sqlite3.Connection, personagem: dict, poderes: list[dict], de_uso: bool = False) -> list[dict]:
    """Os efeitos que valem sempre, já com o alvo escolhido e o degrau resolvidos.

    Ficam de fora os que mudam só outra pessoa e os que dependem de uma escolha que ainda
    não foi feita. de_uso: no lugar deles, os que o jogador ativa e paga.
    """
    do_poder = defaultdict(list)
    for efeito in linhas(conexao, f"""
            SELECT e.*, a.codigo, a.nome AS alvo, a.etapa, a.pericia_id AS pericia_alvo, n.nome AS pericia_no_lugar
            FROM poder_efeitos e JOIN alvos a ON a.id = e.alvo_id LEFT JOIN pericias n ON n.id = e.pericia_no_lugar_id
            WHERE e.uso_id IS {'NOT NULL' if de_uso else 'NULL'} AND e.afeta IN ('você', 'você e aliados')
              AND e.poder_id IN (SELECT value FROM json_each(?))
            ORDER BY e.id""", json.dumps([poder["poder_id"] for poder in poderes])):
        do_poder[efeito["poder_id"]].append(efeito)

    ativos = []
    for poder in poderes:
        pela_exposicao = poder["tipo"] in PELA_EXPOSICAO
        nex = personagem["nex" if pela_exposicao else "nex_da_classe"]
        for efeito in do_poder[poder["poder_id"]]:
            if (efeito["so_com_afinidade"] != poder["pela_afinidade"]
                    or (efeito["a_partir_do_nex"] or 0) > nex
                    or (efeito["a_partir_do_estagio"] or 0) > (personagem["estagio"] or 0)
                    or efeito["elemento_da_afinidade"] not in (None, personagem["elemento_de_afinidade"])):
                continue
            codigo, pericia_id = efeito["codigo"], efeito["pericia_alvo"]
            atributo = efeito["mais_atributo"]
            if atributo == "escolhido":
                atributo = poder["escolhas"].get("atributo")
                if not atributo:
                    continue
            if codigo in ESCOLHIDOS:
                escolhido = poder["escolhas"].get(ESCOLHIDOS[codigo])
                if escolhido is None:
                    continue
                if codigo == "atributo_escolhido":
                    codigo = f"atributo_{escolhido.lower()}"
                elif codigo == "resistencia_escolhida":
                    codigo = _codigo_da_resistencia(escolhido)
                else:
                    codigo, pericia_id = "pericia", escolhido
            ativos.append(efeito | {
                "codigo": codigo, "pericia_id": pericia_id, "mais_atributo": atributo,
                "motivo": poder["nome"], "recebido": poder,
                "vezes": multiplicador(efeito["a_cada"], personagem["degrau_nex" if pela_exposicao else "degrau"])})
    return ativos


def usos_dos_poderes(conexao: sqlite3.Connection, personagem: dict, poderes: list[dict]) -> list[dict]:
    """O que cada poder deixa ativar agora, com o custo e os efeitos."""
    tidos = {poder["poder_id"]: poder for poder in reversed(poderes)}
    do_uso = defaultdict(list)
    for efeito in efeitos_ativos(conexao, personagem, poderes, de_uso=True):
        do_uso[efeito["uso_id"]].append(efeito)
    usos = linhas(conexao, """SELECT u.*, p.nome AS poder FROM poder_usos u JOIN poderes p ON p.id = u.poder_id
                              WHERE u.poder_id IN (SELECT value FROM json_each(?)) ORDER BY u.id""", json.dumps(list(tidos)))
    return [uso | {"efeitos": do_uso[uso["id"]], "custo_pe": uso["custo_pe"] and uso["custo_pe"] - tidos[uso["poder_id"]].get("desconto", 0)}
            for uso in usos
            if (uso["a_partir_do_nex"] or 0) <= personagem["nex" if tidos[uso["poder_id"]]["tipo"] in PELA_EXPOSICAO else "nex_da_classe"]
            and uso["elemento_da_afinidade"] in (None, personagem["elemento_de_afinidade"])]


def rituais_ativos(conexao: sqlite3.Connection, personagem: dict, poderes: list[dict]) -> list[dict]:
    """Os rituais que estão agindo sobre o personagem: os ligados e os permanentes de alguma alteração.

    Cada um vem com os efeitos, no mesmo formato de efeitos_ativos(), e as rolagens.
    """
    ativos = linhas(conexao, """
        SELECT a.id, a.ritual_id, a.forma, a.opcao, a.personagem_item_id, a.elemento, r.nome, f.duracao, f.descricao, f.em_que
        FROM personagem_rituais_ativos a JOIN rituais r ON r.id = a.ritual_id
        JOIN ritual_formas f ON f.ritual_id = a.ritual_id AND f.forma = a.forma
        WHERE a.personagem_id = ? ORDER BY a.id""", personagem["id"])
    ligados, tidos = {ativo["ritual_id"] for ativo in ativos}, {poder["poder_id"] for poder in poderes}
    ativos += [ritual for ritual in linhas(conexao, """
        SELECT NULL AS id, d.ritual_id, f.forma, NULL AS opcao, NULL AS personagem_item_id, NULL AS elemento, r.nome,
               'permanente' AS duracao, f.descricao, f.em_que, d.poder_id
        FROM poder_rituais d JOIN rituais r ON r.id = d.ritual_id
        JOIN ritual_formas f ON f.ritual_id = d.ritual_id AND f.forma = 'básica'
        WHERE d.o_que_da = 'efeito permanente'""")
        if ritual["poder_id"] in tidos and ritual["ritual_id"] not in ligados]
    for ativo in ativos:
        chave = (ativo["ritual_id"], ativo["forma"], ativo["opcao"])
        ativo["rolagens"] = linhas(conexao, """
            SELECT * FROM ritual_rolagens WHERE ritual_id = ? AND forma = ? AND (opcao IS NULL OR opcao = ?)
            ORDER BY id""", *chave)
        ativo["efeitos"] = [efeito | {
            "motivo": f"{ativo['nome']} ({ativo['forma']})", "vezes": 1, "condicao": None, "mais_atributo": None,
            "mais_dados": None, "atributo_no_lugar": None, "pericia_no_lugar_id": None,
            "personagem_item_id": ativo["personagem_item_id"]}
            for efeito in linhas(conexao, """
                SELECT e.operacao, e.valor AS valor_fixo, e.situacao, a.codigo, a.nome AS alvo, a.etapa, a.pericia_id
                FROM ritual_efeitos e JOIN alvos a ON a.id = e.alvo_id
                WHERE e.ritual_id = ? AND e.forma = ? AND (e.opcao IS NULL OR e.opcao = ?) ORDER BY e.id""", *chave)]
    return ativos


def rituais_do_personagem(conexao: sqlite3.Connection, personagem: dict, poderes: list[dict], dos_itens=()) -> list[dict]:
    """Os rituais que ele conhece ou pode conjurar agora, cada um uma vez só.

    fontes diz de onde veio. ids são as linhas de personagem_rituais. pe_a_menos é o
    desconto de uma alteração, ou de um item, para quem já conhecia o ritual.
    """
    por_id = {poder["id"]: poder for poder in poderes}
    por_poder = {poder["poder_id"]: poder for poder in reversed(poderes)}
    achados = list(dos_itens)
    for ritual in linhas(conexao, """
            SELECT pr.id, pr.ritual_id, pr.personagem_poder_id, pr.no_nex, pr.conta_no_limite,
                   coalesce(pr.elemento, r.elemento) AS elemento
            FROM personagem_rituais pr JOIN rituais r ON r.id = pr.ritual_id
            WHERE pr.personagem_id = ? ORDER BY pr.id""", personagem["id"]):
        poder = por_id.get(ritual["personagem_poder_id"])
        if ritual["personagem_poder_id"] is not None:
            # O ritual some junto com o poder que o ensinou, se o NEX baixar.
            if not poder or ritual["no_nex"] > personagem["nex" if poder["tipo"] in PELA_EXPOSICAO else "nex_da_classe"]:
                continue
        achados.append(ritual | {"fonte": poder["nome"] if poder else "mestre", "conhece": True, "so_em_voce": 0,
                                 "pe_a_menos": 0})
    for ritual in linhas(conexao, """
            SELECT d.*, r.elemento FROM poder_rituais d JOIN rituais r ON r.id = d.ritual_id
            WHERE d.o_que_da <> 'efeito permanente' OR d.pe_a_menos_se_ja_conhece > 0 ORDER BY d.poder_id, d.ritual_id"""):
        poder = por_poder.get(ritual["poder_id"])
        if poder and ritual["elemento_da_afinidade"] in (None, personagem["elemento_de_afinidade"]):
            elemento = ritual["elemento"]
            if elemento == "à escolha":
                elemento = poder["escolhas"].get("elemento")
            achados.append({"id": None, "ritual_id": ritual["ritual_id"], "elemento": elemento, "conta_no_limite": 0,
                            "fonte": poder["nome"], "conhece": ritual["o_que_da"] == "aprende",
                            "so_em_voce": ritual["so_em_voce"], "pe_a_menos": ritual["pe_a_menos_se_ja_conhece"],
                            "so_desconto": ritual["o_que_da"] == "efeito permanente"})
    juntos = {}
    for achado in achados:
        ritual = juntos.setdefault((achado["ritual_id"], achado["elemento"]), {
            "ritual_id": achado["ritual_id"], "elemento": achado["elemento"], "ids": [], "fontes": [], "conhece": False,
            "conjura": False, "so_em_voce": 1, "pe_a_menos": 0, "conta_no_limite": 0})
        ritual["ids"] += [achado["id"]] * (achado["id"] is not None)
        ritual["conhece"] |= achado["conhece"]
        ritual["pe_a_menos"] = max(ritual["pe_a_menos"], achado["pe_a_menos"])
        ritual["conta_no_limite"] |= achado["conta_no_limite"]
        if not achado.get("so_desconto"):
            ritual["conjura"] = True
            ritual["fontes"].append(achado["fonte"])
            ritual["so_em_voce"] &= achado["so_em_voce"]
    rituais = []
    for ritual in juntos.values():
        if ritual["conjura"]:
            dados = linhas(conexao, "SELECT nome, circulo, descricao FROM rituais WHERE id = ?", ritual["ritual_id"])[0]
            formas = linhas(conexao, """
                SELECT f.*, p.nome AS resistencia FROM ritual_formas f LEFT JOIN pericias p ON p.id = f.resistencia_id
                WHERE f.ritual_id = ? ORDER BY f.pe_a_mais""", ritual["ritual_id"])
            rituais.append(ritual | dados | {"formas": formas})
    return sorted(rituais, key=lambda ritual: (ritual["circulo"], ritual["nome"]))


def _do_ritual(efeito: dict, ritual: dict, forma: dict) -> bool:
    """Se um efeito de custo ou DT vale para este ritual, nesta forma."""
    escolhas = efeito["recebido"]["escolhas"]
    return {"elemento_escolhido": ritual["elemento"] is not None and escolhas.get("elemento") == ritual["elemento"],
            "ritual_escolhido": escolhas.get("ritual") == ritual["ritual_id"],
            "ritual_pessoal": (forma["alcance"], forma["em_que"]) == ("pessoal", "você"),
            }.get(efeito["condicao"], True)


def somar_atributos(personagem: dict, efeitos: list[dict]) -> dict[str, list]:
    """Só o que é permanente: o inicial e os poderes que valem sempre."""
    contas = {atributo: [("inicial", personagem[f"{atributo.lower()}_inicial"])] for atributo in ATRIBUTOS}
    for efeito in efeitos:
        if efeito["etapa"] == 1 and efeito["operacao"] == "somar" and not efeito["condicao"] and not efeito["situacao"]:
            contas[efeito["codigo"][-3:].upper()].append((efeito["motivo"], efeito["valor_fixo"]))
    return contas


def _graus(treinos: list[dict], efeitos: list[dict]) -> tuple[dict, dict]:
    """O grau de cada perícia e os bônus de quem já era treinado.

    A ordem importa: quase todo poder que treina dá +2 no lugar, se a perícia já era treinada.
    """
    momentos = [(t["no_nex"], 0, t["id"], t["pericia_id"],
                 "subir_grau" if t["motivo"] in ("grau de treinamento", "mestre") else "grau_minimo", 1, t["motivo"])
                for t in treinos]
    momentos += [(e["recebido"]["no_nex"] or 0, e["recebido"]["no_estagio"] or 1, e["recebido"]["id"], e["pericia_id"],
                  e["operacao"], e["valor_fixo"], e["motivo"])
                 for e in efeitos if e["operacao"] in ("treinar", "subir_grau", "grau_minimo")]
    graus, bonus = defaultdict(int), defaultdict(list)
    for _, _, _, pericia_id, operacao, valor, motivo in sorted(momentos, key=lambda m: m[:3]):
        if operacao == "subir_grau":
            graus[pericia_id] = min(graus[pericia_id] + 1, 3)
        elif operacao == "grau_minimo":
            graus[pericia_id] = max(graus[pericia_id], valor)
        elif graus[pericia_id]:
            bonus[pericia_id].append((motivo, valor))
        else:
            graus[pericia_id] = 1
    return graus, bonus


def rolagem(dados: int) -> str:
    """Com menos de 1 dado, rola um a mais para cada ponto que falta e fica com o pior (SaH)."""
    return f"{dados}d20" if dados >= 1 else f"{2 - dados}d20, fica o pior"


def calcular(conexao: sqlite3.Connection, personagem_id: int, condicoes=()) -> dict:
    """A ficha pronta. condicoes: quais de CONDICOES estão valendo agora."""
    return _calcular(conexao, personagem_id, condicoes)[0]


def atacar(conexao: sqlite3.Connection, personagem_id: int, arma: str | int | None = None, marcas=(), *, modo: str | None = None,
           condicoes=()) -> dict:
    """Um ataque com o que ele usar nesse golpe. Não grava nada nem gasta PE: para isso, use mudar_atual.

    arma: o nome, o apelido ou a linha em personagem_itens. Vazio é desarmado. modo: 'arremessada', 'rajada',
    'com as duas mãos' ou 'coronhada'.
    marcas: os nomes do que está em "opcoes" de cada ataque da ficha, ou um dicionário quando alguma pede resposta:

        atacar(conexao, ana, "Katana", {"Energética": None, "Ataque Especial: +15": 5})

    Em Ataque Especial, a resposta é quanto vai para o ataque. O resto vai para o dano. No que se repete, é
    quantas vezes, e no que sorteia, o resultado do dado. O ataque volta com "custo", "textos" e "avisos".
    """
    ficha, ataques = _calcular(conexao, personagem_id, condicoes)
    item = None
    if arma is not None:
        armas = [x for x in ficha["itens"] if x["arma"]]
        achadas = [x for x in armas if x["id"] == arma or inventario.e_este(str(arma), x)]
        if not achadas:
            raise ValueError(f"ele não tem a arma {arma!r}. Tem: {', '.join(x['nome'] for x in armas) or 'nenhuma'}")
        item = next((x for x in achadas if x["em_uso"]), achadas[0])
    ataque = ataques.um(item, modo, dict(marcas) if isinstance(marcas, dict) else dict.fromkeys(marcas))
    return ataque | {"avisos": _avisos_do_ataque(ficha, ataque)}


def _avisos_do_ataque(ficha: dict, ataque: dict) -> list[str]:
    """O que foge das regras. Nada é bloqueado."""
    avisos, custo = [], total(ataque["custo"])
    recurso = "pd" if ficha["personagem"]["sem_sanidade"] else "pe"
    atual, limite = ficha["personagem"][f"{recurso}_atuais"], total(ficha["valores"]["limite_pe"])
    if custo > limite:
        avisos.append(f"custa {custo} {recurso.upper()}, e o limite por turno é {limite}")
    if custo > atual:
        avisos.append(f"custa {custo} {recurso.upper()}, e ele tem {atual}")
    if not ataque["em_uso"]:
        avisos.append("a arma não está em uso")
    feitos = {}
    for opcao in ataque["marcadas"]:
        for efeito in opcao["efeitos"]:
            if opcao["poder_id"]:
                feitos.setdefault((opcao["poder_id"], efeito["codigo"]), []).append(opcao["nome"])
    avisos += [f"escolha só um: {' ou '.join(dict.fromkeys(nomes))}" for nomes in feitos.values() if len(set(nomes)) > 1]
    marcados = {opcao["poder_id"] for opcao in ataque["marcadas"]}
    if ASSASSINAR in marcados and ATAQUE_FURTIVO not in marcados:
        avisos.append("Assassinar só dobra os dados de Ataque Furtivo, que não foi marcado")
    return avisos


def _calcular(conexao: sqlite3.Connection, personagem_id: int, condicoes=()) -> tuple[dict, Ataques]:
    if desconhecidas := set(condicoes) - set(CONDICOES):
        raise ValueError(f"condição desconhecida: {', '.join(sorted(desconhecidas))}")
    personagem = ler_personagem(conexao, personagem_id)
    itens = inventario.ler_itens(conexao, personagem_id)
    poderes = poderes_ativos(conexao, personagem)
    for poder in inventario.poderes_dos_itens(itens, {poder["poder_id"] for poder in poderes}):
        poderes.append(poder | linhas(conexao, "SELECT nome, tipo, elemento, repetivel FROM poderes WHERE id = ?", poder["poder_id"])[0])
    todos_os_efeitos = efeitos_ativos(conexao, personagem, poderes)
    ativos = rituais_ativos(conexao, personagem, poderes)
    condicoes = set(condicoes) | ({"sem_sanidade"} if personagem["sem_sanidade"] else set())
    if any(item["valendo"] and item["protecao"] and item["protecao"]["peso"] == "pesada" for item in itens):
        condicoes.add("protecao_pesada")
    item_por_id = {item["id"]: item for item in itens}
    com_afinidade = {poder["poder_id"] for poder in poderes if poder["pela_afinidade"]}
    for do_poder in linhas(conexao, "SELECT * FROM poder_itens WHERE dano_com_afinidade IS NOT NULL"):
        for item in itens:
            if item["item_id"] == do_poder["item_id"] and do_poder["poder_id"] in com_afinidade:
                item["arma"] = item["arma"] | {"dano": do_poder["dano_com_afinidade"]}
    ajustes = defaultdict(list)
    for ajuste in linhas(conexao, """
            SELECT j.*, a.codigo FROM personagem_ajustes j JOIN alvos a ON a.id = j.alvo_id
            WHERE j.personagem_id = ? AND j.ativo = 1 ORDER BY j.id""", personagem_id):
        if item := item_por_id.get(ajuste["personagem_item_id"]):
            # O ajuste no ataque de uma arma é só dela. O que muda a ficha vale enquanto o item estiver em uso.
            so_dele = ajuste["codigo"] in ("categoria_item", "espaco_item") or (
                ajuste["codigo"] in DO_ITEM and inventario.de_ataque(item))
            if not so_dele:
                if not item["valendo"]:
                    continue
                ajuste["personagem_item_id"] = None
        ajustes[ajuste["codigo"]].append(ajuste | {"vezes": multiplicador(ajuste["a_cada"], personagem["degrau"])})

    lembretes = []
    nome_da_pericia = dict(conexao.execute("SELECT id, nome FROM pericias"))

    def lembrar(efeito, quando):
        lembretes.append({"poder": efeito["motivo"], "alvo": efeito["alvo"], "operacao": efeito["operacao"],
                          "valor": _valor_em_texto(efeito, nome_da_pericia), "quando": quando})

    def sem_o_momento(efeito):
        """Deixa só a condição que depende da arma ou do item. Nada, se depende do momento e não é agora."""
        if efeito["condicao"] in (None, *DOS_ITENS) or efeito["condicao"] in condicoes:
            return efeito | {"condicao": efeito["condicao"] if efeito["condicao"] in DOS_ITENS else None}
        return None

    # Sobram os que valem agora. machucado e treinado_na_pericia dependem de contas feitas mais abaixo.
    efeitos, dos_ataques_e_itens = [], []
    for efeito in todos_os_efeitos:
        if efeito["situacao"] and efeito["codigo"] in (*MUDAM_O_ATAQUE, *PERICIAS_DE_ATAQUE) and sem_o_momento(efeito):
            dos_ataques_e_itens.append(sem_o_momento(efeito))
        elif efeito["situacao"]:
            if efeito["condicao"] is None or efeito["condicao"] in condicoes:
                lembrar(efeito, efeito["situacao"])
        elif efeito["codigo"] in DO_ITEM and sem_o_momento(efeito):
            dos_ataques_e_itens.append(sem_o_momento(efeito))
        elif efeito["condicao"] in (None, "machucado", "treinado_na_pericia") or efeito["condicao"] in condicoes:
            efeitos.append(efeito)
        elif efeito["codigo"] in ("custo_rituais", "dt_rituais") and efeito["condicao"] in DO_RITUAL:
            efeitos.append(efeito)
        elif efeito["condicao"] != "sem_sanidade":
            lembrar(efeito, efeito["condicao"].replace("_", " "))
    dos_rituais = defaultdict(list)
    for efeito in (efeito for ativo in ativos for efeito in ativo["efeitos"]):
        em_pericia = efeito["pericia_id"] or efeito["codigo"] == "pericias_todas" or efeito["codigo"].startswith("testes_")
        # Um ritual que está em uma arma só muda os ataques dela.
        efeito["situacao_do_ritual"] = efeito["situacao"]
        na_arma = efeito["personagem_item_id"] is not None and efeito["situacao"] in COM_A_ARMA
        efeito["situacao"] = None if na_arma else efeito["situacao"]
        do_ataque = efeito["codigo"] in DO_ITEM and efeito["situacao"] in (None, *SITUACOES)
        if not do_ataque and (efeito["situacao"] or (efeito["operacao"] == "dados_no_teste" and not em_pericia)):
            lembrar(efeito, efeito["situacao"] or "enquanto durar")
        else:
            dos_rituais[efeito["codigo"]].append(efeito)

    def dos_rituais_em(codigos, operacao):
        """Bônus de rituais diferentes não se somam: vale o maior, e a pior penalidade."""
        return sem_acumular([(efeito["motivo"], efeito["motivo"], efeito["valor_fixo"])
                             for codigo in codigos for efeito in dos_rituais[codigo] if efeito["operacao"] == operacao])

    def aplicar_rituais(conta, *codigos):
        """Por cima de tudo, porque são passageiros."""
        dele = [efeito for codigo in codigos for efeito in dos_rituais[codigo]]
        for efeito in dele:
            if efeito["operacao"] == "definir":
                conta.append((f"{efeito['motivo']} (define {efeito['valor_fixo']})", efeito["valor_fixo"] - total(conta)))
        conta += dos_rituais_em(codigos, "somar")

    treinos = [t for t in linhas(conexao, "SELECT * FROM personagem_treinos WHERE personagem_id = ?", personagem_id)
               if t["motivo"] in ("origem", "classe", "mestre") or t["no_nex"] <= personagem["nex_da_classe"]]
    graus, ja_treinado = _graus(treinos, efeitos)
    constantes = inventario.efeitos_constantes(itens, graus)

    # 1. Atributos
    contas_atributos = somar_atributos(personagem, [e for e in efeitos if not e["condicao"]])
    for efeito in efeitos:
        if efeito["etapa"] == 1 and efeito["operacao"] == "somar" and efeito["condicao"] in condicoes:
            contas_atributos[efeito["codigo"][-3:].upper()].append((efeito["motivo"], efeito["valor_fixo"]))
    for atributo, conta in contas_atributos.items():
        aplicar_ajustes(conta, ajustes[f"atributo_{atributo.lower()}"] + ajustes["atributos_todos"])
    # Presença ou Intelecto de um ritual ou item não dá PE nem perícias (Aprimorar Mente, Carisma e Sagacidade).
    permanentes = {atributo: total(conta) for atributo, conta in contas_atributos.items()}
    for atributo, conta in contas_atributos.items():
        codigos = (f"atributo_{atributo.lower()}", "atributos_todos")
        conta += inventario.bonus(constantes, codigos)
        aplicar_rituais(conta, *codigos)
    atributos = {atributo: total(conta) for atributo, conta in contas_atributos.items()}

    def valor_de(efeito):
        return (efeito["valor_fixo"] or 0) * efeito["vezes"] + (atributos[efeito["mais_atributo"]] if efeito["mais_atributo"] else 0)

    def montar(codigo, base, machucado=False):
        """A base, os efeitos dos poderes, os dos itens, os ajustes e por último os rituais."""
        conta = list(base)
        dos_poderes = [e for e in efeitos if e["codigo"] == codigo and (machucado or e["condicao"] != "machucado")]
        for efeito in dos_poderes:
            if efeito["operacao"] == "definir":
                conta.append((f"{efeito['motivo']} (define {efeito['valor_fixo']})", efeito["valor_fixo"] - total(conta)))
            elif efeito["operacao"] == "dividir":
                conta.append((efeito["motivo"], total(conta) // efeito["valor_fixo"] - total(conta)))
        for efeito in dos_poderes:
            if efeito["operacao"] == "somar":
                if efeito["mais_dados"]:
                    lembrar(efeito, "sempre")
                else:
                    conta.append((efeito["motivo"], valor_de(efeito)))
        for efeito in constantes:
            if efeito["codigo"] == codigo and efeito["operacao"] in ("definir", "multiplicar", "dividir"):
                antes, valor = total(conta), efeito["valor"]
                novo = {"definir": valor, "multiplicar": antes * valor, "dividir": antes // valor}[efeito["operacao"]]
                conta.append((efeito["motivo"], novo - antes))
        conta += inventario.bonus(constantes, (codigo,))
        aplicar_ajustes(conta, ajustes[codigo])
        aplicar_rituais(conta, codigo)
        return conta

    # 2. Máximos
    passos = {"NEX": max(personagem["degrau"] - 1, 0), "estágio": (personagem["estagio"] or 1) - 1,
              "não progride": 0}[personagem["progride_por"]]

    antes = None
    if virou_agente(personagem):
        antes = linhas(conexao, "SELECT * FROM classes WHERE id = ?", SOBREVIVENTE)[0]
        bonus = TREINAMENTO_ESPECIAL.get(personagem["classe_id"], {})

    def da_classe(recurso, atributo=None):
        soma = (atributos if recurso == "pv" else permanentes)[atributo] if atributo else 0
        ao_subir = (personagem[f"{recurso}_ao_subir"] or 0) + (soma if personagem["soma_atributo_ao_subir"] else 0)
        if antes:
            de_antes = antes[f"{recurso}_inicial"] + soma + (personagem["estagio"] - 1) * antes[f"{recurso}_ao_subir"]
            return [(antes["nome"], de_antes), ("treinamento especial", bonus.get(recurso, 0)), (personagem["classe"], passos * ao_subir)]
        return [(personagem["classe"], (personagem[f"{recurso}_inicial"] or 0) + soma + passos * ao_subir)]

    # Quem pode trocar Presença por outro atributo nos PE usa o maior.
    trocas = [e["atributo_no_lugar"] for e in efeitos if e["codigo"] == "pe_max" and e["operacao"] == "usar_atributo"]
    atributo_dos_pe = max(["PRE", *trocas], key=lambda atributo: permanentes[atributo])
    maximos = {"pv": montar("pv_max", da_classe("pv", "VIG"))}
    if personagem["sem_sanidade"]:
        maximos["pd"] = montar("pe_max", da_classe("pd", atributo_dos_pe))
    else:
        maximos["pe"] = montar("pe_max", da_classe("pe", atributo_dos_pe))
        inicial = montar("san_inicial", [(personagem["classe"], (antes or personagem)["san_inicial"])])
        base = [*da_classe("san"), *inicial[1:]]
        if personagem["nivel"] is None:
            sem_ganho = {e["recebido"]["no_nex"] for e in efeitos if e["codigo"] == "san_degrau"}
            if sem_ganho:
                base.append(("Transcender", -len(sem_ganho) * (personagem["san_ao_subir"] or 0)))
        maximos["san"] = montar("san_max", base)
    machucado = personagem["pv_atuais"] * 2 <= total(maximos["pv"])
    limite = personagem["degrau"] if personagem["progride_por"] == "NEX" else 1
    limites = {"limite_pe": montar("limite_pe", [(personagem["classe"], max(limite, 1))])}

    # Carga
    for item in itens:
        inventario.medir(item, constantes, dos_ataques_e_itens, poderes, ajustes)
    forca = total(montar("forca_carga", [("Força", atributos["FOR"])]))
    limites["carga"] = montar("carga", [("Força", 5 * forca if forca > 0 else 2)])
    espacos = sum(total(item["conta_dos_espacos"]) * item["quantidade"] for item in itens)
    sobrecarregado = espacos > total(limites["carga"])

    # Proficiências
    nome_do_alvo = dict(conexao.execute("SELECT codigo, nome FROM alvos ORDER BY id"))
    proficiencias = {codigo for (codigo,) in conexao.execute(
        "SELECT a.codigo FROM classe_proficiencias c JOIN alvos a ON a.id = c.alvo_id WHERE c.classe_id = ?",
        (personagem["classe_id"],))}
    proficiencias |= {x["codigo"] for x in [*efeitos, *constantes, *(e for lista in (*ajustes.values(), *dos_rituais.values()) for e in lista)]
                      if x["codigo"].startswith("prof_") and x["codigo"] not in DO_ITEM and x["operacao"] == "conceder"}
    # O escudo conta como proteção pesada.
    sem_proficiencia = [item["nome"] for item in itens if item["valendo"] and item["protecao"] and (
        "prof_protecoes_leves" if item["protecao"]["peso"] == "leve" else "prof_protecoes_pesadas") not in proficiencias]

    # 3. Perícias
    da_ficha = {pericia["nome"]: pericia for pericia in linhas(conexao, """
        SELECT p.id, p.nome, p.somente_treinada, p.sofre_carga, p.usa_kit, pp.atributo_de_rolagem, pp.profissao, a.codigo
        FROM personagem_pericias pp JOIN pericias p ON p.id = pp.pericia_id JOIN alvos a ON a.pericia_id = p.id
        WHERE pp.personagem_id = ? ORDER BY p.nome""", personagem_id)}

    def teste(nome, no_lugar=None):
        """Os dados, o bônus e o que pode ser usado no lugar. no_lugar: outro atributo, se for melhor que o da ficha."""
        pericia = da_ficha[nome]
        atributo, grau = pericia["atributo_de_rolagem"], graus[pericia["id"]]
        if no_lugar and atributos[no_lugar] > atributos[atributo]:
            atributo = no_lugar
        gerais = ("pericias_todas", f"testes_{atributo.lower()}")
        dados, bonus = [(atributo, atributos[atributo])], [(GRAUS[grau], 5 * grau)] if grau else []
        bonus += ja_treinado[pericia["id"]]
        pode_usar = []
        for efeito in efeitos:
            if ((efeito["pericia_id"] != pericia["id"] and efeito["codigo"] not in gerais)
                    or (efeito["condicao"] == "treinado_na_pericia" and not grau)
                    or (efeito["condicao"] == "machucado" and not machucado)):
                continue
            if efeito["operacao"] == "somar":
                bonus.append((efeito["motivo"], valor_de(efeito)))
            elif efeito["operacao"] == "dados_no_teste":
                dados.append((efeito["motivo"], valor_de(efeito)))
            elif efeito["operacao"] == "usar_atributo" and efeito["atributo_no_lugar"] != atributo:
                pode_usar.append(efeito["atributo_no_lugar"])
            elif efeito["operacao"] == "usar_pericia":
                pode_usar.append(nome_da_pericia[efeito["pericia_no_lugar_id"]])
        codigos = (pericia["codigo"], *gerais)
        if pericia["sofre_carga"] and not any(
                e["operacao"] == "ignorar_carga" and e["pericia_id"] == pericia["id"] for e in constantes):
            codigos += ("pericias_com_carga",)
            bonus += [("sobrecarga", -5)] * sobrecarregado
        bonus += inventario.bonus(constantes, codigos, pericia_id=pericia["id"])
        dados += inventario.bonus(constantes, codigos, "dados_no_teste", pericia["id"])
        if atributo in ("AGI", "FOR") and sem_proficiencia:
            dados.append((f"falta de proficiência com {' e '.join(sem_proficiencia)}", -2))
        dela = [ajuste for codigo in codigos for ajuste in ajustes[codigo]]
        aplicar_ajustes(bonus, dela)
        dados += [(ajuste["motivo"], ajuste["valor"]) for ajuste in dela if ajuste["operacao"] == "dados_no_teste"]
        aplicar_rituais(bonus, *codigos)
        dados += dos_rituais_em(codigos, "dados_no_teste")
        return atributo, dados, bonus, pode_usar

    tem_kit, pericias = inventario.kits(itens), {}
    for nome, pericia in da_ficha.items():
        atributo, dados, bonus, pode_usar = teste(nome)
        pericias[nome] = {
            "id": pericia["id"], "profissao": pericia["profissao"], "atributo": atributo, "grau": graus[pericia["id"]],
            "dados": dados, "bonus": bonus, "pode_usar": pode_usar,
            "falta_kit": bool(pericia["usa_kit"] and pericia["id"] not in tem_kit),
            "falta_treino": bool(pericia["somente_treinada"] and not graus[pericia["id"]])}

    # 4 e 5. Defesa e o resto
    bases = {
        "defesa": [("base", 10), ("Agilidade", atributos["AGI"])] + [("sobrecarga", -5)] * sobrecarregado,
        "deslocamento": [("base", 9)] + [("sobrecarga", -3)] * sobrecarregado,
        "vestimentas": [("base", 2)],
        "rd_bloqueio": [("Fortitude", total(pericias["Fortitude"]["bonus"]))] if pericias["Fortitude"]["grau"] else [],
    }
    ja_feitos = {"pv_max", "pe_max", "san_max", "san_inicial", "san_degrau", "limite_pe", "forca_carga", "carga", "credito", "poder",
                 "pericias_com_carga", "limite_pe_rituais", "circulo_max", "custo_rituais", "dt_rituais"}
    outros = {}
    for alvo in linhas(conexao, "SELECT codigo, nome FROM alvos WHERE etapa BETWEEN 2 AND 6 AND pericia_id IS NULL ORDER BY id"):
        codigo = alvo["codigo"]
        if codigo in ja_feitos or codigo in DO_ITEM or codigo == "pericias_todas" or codigo.startswith(("testes_", "prof_")):
            continue
        if conta := montar(codigo, bases.get(codigo, []), machucado):
            (limites if codigo in bases else outros)[codigo if codigo in bases else alvo["nome"]] = conta

    # Patente: o que ele pode pedir à Ordem. É a escolhida na ficha, e não a do prestígio.
    patente = linhas(conexao, "SELECT * FROM patentes WHERE id = ?", personagem["patente_id"])[0]
    credito = montar("credito", [(patente["nome"], CREDITOS.index(patente["credito"]))])
    por_categoria = defaultdict(int)
    for item in itens:
        por_categoria[total(item["conta_da_categoria"])] += item["quantidade"] * item["conta_no_limite"]
    patente |= {"credito": CREDITOS[max(0, min(total(credito), len(CREDITOS) - 1))], "usados": dict(por_categoria)}

    # 6. Rituais. As reduções de custo não se somam: vale a maior. Só Ritual Predileto soma com as outras.
    rituais = rituais_do_personagem(conexao, personagem, poderes, inventario.rituais_dos_itens(itens))
    limite_pe = total(limites["limite_pe"])
    geral = {
        "dt": [("base", 10), ("limite de PE", limite_pe), ("Presença", atributos["PRE"])]
              + inventario.bonus(constantes, ("dt_rituais",)),
        "limite_pe": [("limite de PE", limite_pe)] + montar("limite_pe_rituais", []),
        "circulo": max([total(montar("circulo_max", []))] + [ritual["circulo"] for ritual in rituais]),
        "no_limite": sum(ritual["conta_no_limite"] for ritual in rituais), "limite_de_conhecidos": max(permanentes["INT"], 0)}
    de_dt, de_custo = ([e for e in efeitos if e["codigo"] == codigo] for codigo in ("dt_rituais", "custo_rituais"))
    for ritual in rituais:
        for forma in ritual["formas"]:
            dt = geral["dt"] + [(e["motivo"], valor_de(e)) for e in de_dt if _do_ritual(e, ritual, forma)]
            aplicar_ajustes(dt, ajustes["dt_rituais"])
            aplicar_rituais(dt, "dt_rituais")
            custo = [(f"{ritual['circulo']}º círculo", CUSTO_DO_CIRCULO[ritual["circulo"]])]
            custo += [(f"forma {forma['forma']}", forma["pe_a_mais"])] * bool(forma["pe_a_mais"])
            reducoes = [(e["condicao"], e["motivo"], valor_de(e)) for e in de_custo if _do_ritual(e, ritual, forma)]
            if ritual["pe_a_menos"] and ritual["conhece"]:
                reducoes.append((None, "já conhecia o ritual", -ritual["pe_a_menos"]))
            reducoes += [(None, e["motivo"], e["valor"]) for e in constantes if e["codigo"] == "custo_rituais"]
            custo += [(motivo, valor) for condicao, motivo, valor in reducoes if condicao == "ritual_escolhido"][:1]
            custo += sorted(((motivo, valor) for condicao, motivo, valor in reducoes if condicao != "ritual_escolhido"),
                            key=lambda reducao: reducao[1])[:1]
            if total(custo) < 1:
                custo.append(("mínimo de 1", 1 - total(custo)))
            aplicar_ajustes(custo, ajustes["custo_rituais"])
            aplicar_rituais(custo, "custo_rituais")
            falta = [f"{forma['exige_circulo']}º círculo"] * ((forma["exige_circulo"] or 0) > geral["circulo"])
            falta += ["afinidade"] * bool(forma["exige_afinidade"] and not (
                personagem["afinidade"] and personagem["elemento_de_afinidade"] == ritual["elemento"]))
            falta += [f"limite de {total(custo)} PE"] * (total(custo) > total(geral["limite_pe"]))
            forma |= {"custo": custo, "dt": dt, "falta": falta}
    nome_do_ritual = dict(conexao.execute("SELECT id, nome FROM rituais"))
    # A DT do que um item faz usa a mesma fórmula, com o atributo que ele pede.
    dts = {atributo: 10 + limite_pe + valor for atributo, valor in atributos.items()}
    dts["explosivos"] = total(montar("dt_explosivos", []))

    # 7. Ataques. Um uso que muda o ataque, mas só em outro momento, fica de fora.
    usos, dos_ataques = usos_dos_poderes(conexao, personagem, poderes), []
    for uso in usos:
        mudam = [e for e in uso["efeitos"] if e["codigo"] in (*MUDAM_O_ATAQUE, *PERICIAS_DE_ATAQUE)]
        valem = [e for e in map(sem_o_momento, mudam) if e]
        if valem or not mudam:
            dos_ataques.append(uso | {"efeitos": valem})
    conjuracoes = []
    for ritual in rituais:
        for forma in ritual["formas"]:
            rolagens = [r for r in linhas(conexao, "SELECT * FROM ritual_rolagens WHERE ritual_id = ? AND forma = ? ORDER BY id",
                                          ritual["ritual_id"], forma["forma"]) if r["quando"] == SE_ACERTAR and r["o_que"] == "dano"]
            if rolagens and not forma["falta"]:
                conjuracoes.append({"nome": ritual["nome"], "forma": forma["forma"], "custo": total(forma["custo"]),
                                    "rolagens": rolagens, "descricao": forma["descricao"]})
    ataques = Ataques(
        itens=itens, constantes=constantes, efeitos=dos_ataques_e_itens, usos=dos_ataques, conjuracoes=conjuracoes, rituais=ativos,
        poderes=poderes, ajustes=ajustes, dos_rituais=dos_rituais, atributos=atributos, valor_de=valor_de,
        teste=lambda nome, no_lugar: teste(nome, no_lugar)[1:3], proficiencias=proficiencias, graus=graus)
    lista_de_ataques = ataques.todos()
    # Um poder que não serviu para nada do que ele tem ainda aparece, para não ser esquecido.
    nos_itens = {motivo for item in itens for conta in ("conta_da_categoria", "conta_dos_espacos") for motivo, _ in item[conta]}
    for efeito in dos_ataques_e_itens:
        if efeito["id"] not in ataques.usados and efeito["motivo"] not in nos_itens and (efeito["condicao"] or efeito["situacao"]):
            lembrar(efeito, efeito["situacao"] or efeito["condicao"].replace("_", " "))

    ficha = {"personagem": personagem, "poderes": poderes, "efeitos": todos_os_efeitos, "treinos": treinos,
             "rituais": rituais, "geral_dos_rituais": geral, "rituais_ativos": ativos, "nome_do_ritual": nome_do_ritual,
             "atributos": contas_atributos, "maximos": maximos, "machucado": machucado, "valores": limites,
             "pericias": pericias, "outros": outros, "proficiencias": sorted(nome_do_alvo[codigo] for codigo in proficiencias),
             "lembretes": lembretes, "itens": itens, "ataques": lista_de_ataques, "espacos": espacos,
             "sobrecarregado": sobrecarregado, "sem_proficiencia": sem_proficiencia, "patente": patente, "dts": dts, "usos": usos}
    return ficha, ataques


def texto_da_rolagem(rolagem: dict) -> str:
    """'3d8+3 de dano de Morte (se o ataque acertar)'."""
    valor = " + ".join(str(parte) for parte in (rolagem["dados"], rolagem["mais"]) if parte)
    valor += f" × {rolagem['vezes']}" if rolagem["vezes"] > 1 else ""
    o_que = {"dano": f"de dano: {rolagem['tipo_de_dano']}", "cura": "de cura"}.get(rolagem["o_que"], rolagem["o_que"])
    o_que += f" e {rolagem['outra_metade']}, metade cada" if rolagem["outra_metade"] else ""
    quando = ", ".join(x for x in (rolagem["opcao"], rolagem["resultado"] and f"se {rolagem['resultado']} no teste",
                                   rolagem["quando"]) if x)
    return f"{valor} {o_que}" + (f" ({quando})" if quando else "")


def _mostrar_rituais(ficha: dict) -> list[str]:
    geral, saida = ficha["geral_dos_rituais"], []
    if ficha["rituais"] or geral["circulo"]:
        dts = [total(forma["dt"]) for ritual in ficha["rituais"] for forma in ritual["formas"]] or [total(geral["dt"])]
        comum = max(set(dts), key=dts.count)
        saida.append(f"\nRituais: DT {comum}, até {geral['circulo']}º círculo, até {total(geral['limite_pe'])} PE por turno, "
                     f"{geral['no_limite']} de {geral['limite_de_conhecidos']} no limite de conhecidos")
        for ritual in ficha["rituais"]:
            formas = []
            for forma in ritual["formas"]:
                texto = f"{forma['forma']} {total(forma['custo'])} PE"
                texto += f" com DT {total(forma['dt'])}" if total(forma["dt"]) != comum else ""
                formas.append(texto + (f" (falta {', '.join(forma['falta'])})" if forma["falta"] else ""))
            linhas_dele = f"[{', '.join(map(str, ritual['ids']))}] " if ritual["ids"] else ""
            saida.append(f"  {linhas_dele}{ritual['nome']}, {ritual['elemento'] or 'elemento a escolher'} {ritual['circulo']}"
                         f"{', só em você' if ritual['so_em_voce'] else ''}: {'; '.join(formas)}. {ritual['descricao']}")
    if ficha["rituais_ativos"]:
        saida.append("\nSob efeito de:")
        for ativo in ficha["rituais_ativos"]:
            saida.append((f"  [{ativo['id']}] " if ativo["id"] else "  ") + f"{ativo['nome']} ({ativo['forma']}"
                         + "".join(f", {x}" for x in (ativo["opcao"], ativo["elemento"]) if x) + ")"
                         + "".join(f" em {item['nome']}" for item in ficha["itens"] if item["id"] == ativo["personagem_item_id"])
                         + f", {ativo['duracao']}: "
                         + ("; ".join(map(texto_da_rolagem, ativo["rolagens"])) or ativo["descricao"]))
    return saida


def _texto_do_ataque(ataque: dict) -> str:
    """'3d20+5, 1d10+3 de corte, crítico 19/x2, curto'."""
    bonus = total(ataque["bonus"])
    dados = rolagem(total(ataque["dados"]))
    teste = f"{dados}{', com ' if ' ' in dados and bonus else ''}{'+' if bonus > 0 else '–' if bonus < 0 else ''}{numero(abs(bonus)) if bonus else ''}"
    critico = f"{ataque['margem']}/x{ataque['multiplicador']}" if ataque["margem"] < 20 else f"x{ataque['multiplicador']}"
    partes = [f"{ataque['pericia']} {teste}", texto_do_dano(ataque)]
    partes += [f"crítico {critico}"] * bool(ataque["tipo_de_dano"]) + [ataque["alcance"]] * bool(ataque["alcance"])
    partes += ["ignora toda a RD"] if ataque["ignora_toda_rd"] else [f"ignora {ataque['ignora_rd']} de RD"] * bool(ataque["ignora_rd"])
    partes += [f"com {ataque['municao']}"] * bool(ataque["municao"])
    partes += [f"sem {ataque['pede_municao']} em uso"] * bool(ataque["pede_municao"] and not ataque["municao"])
    return ", ".join(partes) + (" (sem proficiência)" if not ataque["proficiente"] else "")


def mostrar_ataque(ataque: dict) -> str:
    """O resultado de atacar(), em texto."""
    saida = [f"{ataque['nome']}: {_texto_do_ataque(ataque)}"]
    if ataque["tipo_de_dano"]:
        saida.append(f"  no crítico: {texto_do_dano(ataque, critico=True)}")
    saida += [f"  teste: {texto_da_conta(ataque['bonus'])}"] * bool(ataque["bonus"])
    saida += [f"  dano: {texto_da_conta(ataque['bonus_do_dano'])}"] * bool(ataque["bonus_do_dano"])
    saida += [f"  custo em PE: {texto_da_conta(ataque['custo'])}"] * bool(ataque["custo"])
    saida += [f"  {texto}" for texto in ataque["textos"]] + [f"  atenção: {aviso}" for aviso in ataque["avisos"]]
    return "\n".join(saida)


def _mostrar_ataques(ficha: dict) -> list[str]:
    saida = ["\nAtaques:"]
    # O que serve em todos aparece uma vez só, no fim.
    opcoes = [[texto_da_opcao(opcao) for opcao in ataque["opcoes"] if opcao["muda"]] for ataque in ficha["ataques"]]
    comuns = [texto for texto in opcoes[0] if len(opcoes) > 1 and all(texto in outras for outras in opcoes)]
    for ataque in sorted(ficha["ataques"], key=lambda ataque: not ataque["em_uso"]):
        saida.append(f"  {ataque['nome']}{'' if ataque['em_uso'] else ' (fora das mãos)'}: {_texto_do_ataque(ataque)}")
        saida += [f"    {modo['nome']}: {_texto_do_ataque(modo)}" for modo in ataque["modos"]]
        dele = [texto for opcao in ataque["opcoes"] if opcao["muda"] and (texto := texto_da_opcao(opcao)) not in comuns]
        saida += [f"    pode usar: {'; '.join(dele)}"] * bool(dele)
    return saida + [f"  Em qualquer ataque, pode usar: {'; '.join(comuns)}"] * bool(comuns)


def nome_da_categoria(categoria: int) -> str:
    return CATEGORIAS[categoria] if categoria < len(CATEGORIAS) else f"{categoria}, acima de IV"


def _mostrar_itens(ficha: dict) -> list[str]:
    patente, itens = ficha["patente"], ficha["itens"]
    limites = ", ".join(f"{patente['usados'].get(i, 0)} de {patente[f'categoria_{i}']} da categoria {CATEGORIAS[i]}" for i in range(1, 5))
    saida = [f"\nItens: {numero(ficha['espacos'])} de {numero(total(ficha['valores']['carga']))} espaços"
             f"{' (sobrecarregado)' if ficha['sobrecarregado'] else ''}. {patente['nome']}, crédito {patente['credito']}, {limites}"]
    for item in itens:
        espacos = total(item["conta_dos_espacos"])
        partes = [f"categoria {nome_da_categoria(total(item['conta_da_categoria']))}", f"{numero(espacos)} espaço{'s' if espacos > 1 else ''}"]
        partes += ["em uso"] * item["em_uso"] + ["não conta na patente"] * (not item["conta_no_limite"])
        if item["cargas"] is not None:
            medida, ate = (item["municao"]["medida"], item["municao"]["dura"]) if item["municao"] else (item["guarda"], item["guarda_ate"])
            partes.append(f"{item['cargas']} de {ate} {medida}" if ate else f"{item['cargas']} cargas")
        escolha = item["pericia"] or item["elemento"] or item["ritual"] or item["poder"] or item["ser"]
        partes += [escolha] * bool(escolha)
        partes += [m["nome"] + (f" ({', '.join(x)})" if (x := [y for y in (
            m["pericia"] or m["elemento"] or m["ritual"], m["temporaria_de"] and f"por {m['temporaria_de']}") if y]) else "")
            for m in item["modificacoes"]]
        nome = item["nome"] + (f", {item['nome_do_item']}" if item["apelido"] else "")
        saida.append(f"  [{item['id']}] {nome}{f' ×{item['quantidade']}' if item['quantidade'] > 1 else ''}: {', '.join(partes)}")
        saida += [f"      {inventario.texto_da_habilidade(h, item, ficha['dts'])}" for h in item["habilidades"]]
    saida += [f"  Preço das maldições de {elemento}: ao falhar em um teste de {inventario.PRECO[elemento]}, perde {2 * vezes} de Sanidade"
              for elemento, vezes in precos(itens).items()]
    return saida


def precos(itens: list[dict]) -> dict[str, int]:
    """Quantas maldições de cada elemento cobram o preço, mesmo com o item guardado."""
    contagem = defaultdict(int)
    for item in itens:
        for elemento in item["maldicoes"]:
            if elemento in inventario.PRECO:
                contagem[elemento] += item["quantidade"]
    return dict(contagem)


def _valor_em_texto(efeito: dict, nome_da_pericia: dict) -> str:
    return " + ".join(str(v) for v in (
        efeito["valor_fixo"] and f"{efeito['valor_fixo'] * efeito['vezes']:+d}", efeito["mais_atributo"], efeito["mais_dados"],
        efeito["atributo_no_lugar"], nome_da_pericia.get(efeito["pericia_no_lugar_id"])) if v)


def _texto_do_efeito(efeito: dict) -> str:
    """'Percepção +5', 'Luta +1d20' ou 'Defesa: definir 20'."""
    valor = _valor_em_texto(efeito, {efeito["pericia_no_lugar_id"]: efeito["pericia_no_lugar"]})
    alvo = efeito["alvo"].removeprefix("Perícia: ").removeprefix("Atributo: ")
    operacao = {"usar_pericia": "usar", "usar_atributo": "usar", "grau_minimo": "grau mínimo", "subir_grau": "subir um grau"}.get(
        efeito["operacao"], efeito["operacao"])
    texto = {"somar": f"{alvo} {valor}", "dados_no_teste": f"{alvo} {valor}d20"}.get(
        efeito["operacao"], f"{alvo}: {operacao} {valor.removeprefix('+')}".strip())
    return texto + (f" ({efeito['situacao']})" if efeito["situacao"] else "")


def _texto_do_uso(uso: dict) -> str:
    """'Ataque Extra: 2 PE, uma vez por rodada'. No fim, o que ele muda na ficha."""
    partes = ["custo variável" if uso["custo_pe"] is None else f"{uso['custo_pe']} PE" if uso["custo_pe"] else "sem custo em PE"]
    partes += [f"+{uso['custo_pe_adicional']} PE por {uso['custo_adicional_por']}"] * bool(uso["custo_pe_adicional"])
    partes += [f"{uso['custo_pe_para_manter']} PE por turno para manter"] * bool(uso["custo_pe_para_manter"])
    partes += [f"{uso['custo_pv']} PV"] * bool(uso["custo_pv"]) + [f"{uso['custo_san']} de Sanidade"] * bool(uso["custo_san"])
    partes += [f"ação: {uso['acao']}"] * bool(uso["acao"]) + [f"dura: {uso['duracao']}"] * bool(uso["duracao"])
    partes += [f"uma vez por {uso['uma_vez_por']}"] * bool(uso["uma_vez_por"])
    dado = f". Dá: {', '.join(dict.fromkeys(map(_texto_do_efeito, uso['efeitos'])))}" if uso["efeitos"] else ""
    return f"{uso['nome'] if uso['nome'] != uso['poder'] else 'ativar'}: {', '.join(partes)}{dado}"


def mostrar(ficha: dict) -> str:
    """A ficha em texto, com as contas abertas."""
    p, saida = ficha["personagem"], []
    progresso = f"estágio {p['estagio']}" if p["progride_por"] == "estágio" else f"NEX {p['nex']}%"
    if p["nivel"] is not None:
        progresso = f"nível {p['nivel']}, {progresso}"
    saida.append(f"{p['nome']}: {p['classe']}{' (' + p['trilha'] + ')' if p['trilha'] else ''}, {p['origem']}, {progresso}")
    saida.append("  ".join(f"{atributo} {total(conta)}" for atributo, conta in ficha["atributos"].items()))
    for recurso, conta in ficha["maximos"].items():
        atual = p["san_atual" if recurso == "san" else f"{recurso}_atuais"]
        aviso = " (machucado)" if recurso == "pv" and ficha["machucado"] else ""
        saida.append(f"{recurso.upper()} {atual}/{texto_da_conta(conta)}{aviso}")
    nomes = {"limite_pe": "Limite de PE por turno", "defesa": "Defesa", "deslocamento": "Deslocamento em metros",
             "carga": "Carga", "vestimentas": "Vestimentas com bônus", "rd_bloqueio": "RD do bloqueio"}
    saida += [f"{nomes[codigo]} {texto_da_conta(conta)}" for codigo, conta in ficha["valores"].items()]
    saida.append("\nPerícias:")
    for nome, pericia in ficha["pericias"].items():
        nome += f" ({pericia['profissao']})" if pericia["profissao"] else ""
        linha = f"  {nome}: {rolagem(total(pericia['dados']))} em {pericia['atributo']}, bônus {texto_da_conta(pericia['bonus'])}"
        linha += " (exige treino)" if pericia["falta_treino"] else ""
        linha += " (–5 sem o kit)" if pericia["falta_kit"] else ""
        saida.append(linha + (f" (pode usar {', '.join(pericia['pode_usar'])})" if pericia["pode_usar"] else ""))
    saida.append("\nProficiências: " + ", ".join(nome.removeprefix("Proficiência com ") for nome in ficha["proficiencias"]))
    if ficha["outros"]:
        saida.append("\nOutros valores:")
        saida += [f"  {nome}: {texto_da_conta(conta)}" for nome, conta in ficha["outros"].items()]
    saida += _mostrar_ataques(ficha) + _mostrar_itens(ficha)
    saida.append("\nPoderes:")
    nomes_pericias = {pericia["id"]: nome for nome, pericia in ficha["pericias"].items()}
    for poder in ficha["poderes"]:
        escolhas = [str(nomes_pericias[v] if e.startswith("perícia") else ficha["nome_do_ritual"][v] if e == "ritual" else v)
                    for e, v in poder["escolhas"].items()]
        saida.append(f"  [{poder.get('pelo_item') or poder['id']}] {poder['nome']}" + (" com afinidade" if poder["pela_afinidade"] else "")
                     + (f": {', '.join(escolhas)}" if escolhas else ""))
        if not poder["pela_afinidade"]:
            saida += [f"      {_texto_do_uso(uso)}" for uso in ficha["usos"] if uso["poder_id"] == poder["poder_id"]]
    saida += _mostrar_rituais(ficha)
    if ficha["lembretes"]:
        saida.append("\nSó em certas situações:")
        saida += [f"  {l['poder']}: {l['alvo']}, {l['operacao'].replace('_', ' ')} {l['valor']} ({l['quando']})"
                  for l in ficha["lembretes"]]
    return "\n".join(saida)


if __name__ == "__main__":
    from conferencia import conferir

    sys.stdout.reconfigure(encoding="utf-8")
    with closing(conectar()) as banco_aberto:
        if len(sys.argv) < 2:
            existentes = linhas(banco_aberto, "SELECT id, nome FROM personagens ORDER BY id")
            print("\n".join(f"{p['id']}  {p['nome']}" for p in existentes) or "Nenhum personagem ainda.")
        elif len(sys.argv) > 2:
            nome, _, modo = sys.argv[2].partition(":")
            respostas = {nome_dela.strip(): int(valor) if valor.strip() else None
                         for nome_dela, _, valor in (marca.partition("=") for marca in sys.argv[3:])}
            try:
                print(mostrar_ataque(atacar(banco_aberto, int(sys.argv[1]), None if nome.casefold() == "desarmado" else nome,
                                            respostas, modo=modo.strip() or None)))
            except ValueError as erro:
                sys.exit(str(erro))
        else:
            print(mostrar(calcular(banco_aberto, int(sys.argv[1]))))
            if avisos := conferir(banco_aberto, int(sys.argv[1])):
                print("\nPara conferir:", *avisos, sep="\n  - ")
