"""Os itens de um personagem: o que cada um é, quanto pesa, de que categoria fica e o que muda na ficha.

Aqui nada é gravado. Para pegar, usar e modificar itens, use personagens.py.
"""

import sqlite3
from collections import defaultdict

from banco import linhas
from contas import aplicar_ajustes, sem_acumular, total

# Estes valores são de cada item, e não do personagem.
DO_ITEM = {"ataque", "dano", "dano_base", "dados_arma", "margem", "multiplicador", "ignora_rd",
           "categoria_item", "espaco_item", "tipo_dano_arma", "alcance_arma", "bonus_item", "automatica", "dados_rajada",
           "prof_arma_escolhida", "ataque_ou_dano", "agil"}
MUDAM_O_ATAQUE = DO_ITEM - {"categoria_item", "espaco_item", "bonus_item", "prof_arma_escolhida"}
EQUIPAMENTO_GERAL = ("acessório", "explosivo", "medicamento", "operacional", "paranormal")
OPOSTOS = {"Sangue": "Conhecimento", "Conhecimento": "Energia", "Energia": "Morte", "Morte": "Sangue"}
# O teste que cobra o preço de cada elemento.
PRECO = {"Conhecimento": "Intelecto", "Energia": "Agilidade", "Morte": "Presença", "Sangue": "Força ou Vigor"}
A_FAVORITA, INVENTARIO_ORGANIZADO, INSTRUMENTAL, KIT = 198, 14, 24, 58


def ler_itens(conexao: sqlite3.Connection, personagem_id: int) -> list[dict]:
    """Tudo o que ele carrega, com as modificações, as habilidades e as escolhas feitas."""
    itens = linhas(conexao, """
        SELECT pi.*, i.nome AS nome_do_item, coalesce(pi.apelido, i.nome) AS nome, i.descricao, i.tipo, i.categoria,
               i.espacos, i.modo, i.elemento AS elemento_do_item, i.escolhe, i.guarda, i.guarda_ate, i.comeca_cheio,
               i.vestimenta, i.vale_no_desarmado, i.unico, r.circulo, r.nome AS ritual, r.elemento AS elemento_do_ritual,
               p.nome AS poder, p.elemento AS elemento_do_poder, e.nome AS pericia
        FROM personagem_itens pi JOIN itens i ON i.id = pi.item_id LEFT JOIN rituais r ON r.id = pi.ritual_id
        LEFT JOIN poderes p ON p.id = pi.poder_id LEFT JOIN pericias e ON e.id = pi.pericia_id
        WHERE pi.personagem_id = ? ORDER BY pi.id""", personagem_id)
    if not itens:
        return []
    do_personagem = "SELECT item_id FROM personagem_itens WHERE personagem_id = ?"
    partes = {nome: {parte["item_id"]: parte for parte in linhas(
        conexao, f"SELECT * FROM {tabela} WHERE item_id IN ({do_personagem})", personagem_id)}
        for nome, tabela in (("arma", "item_armas"), ("municao", "item_municoes"), ("protecao", "item_protecoes"))}
    modificacoes = defaultdict(list)
    for modificacao in linhas(conexao, """
            SELECT m.*, x.nome, x.descricao, x.especie, x.cabe_em, x.escolhe, x.escolha_opcional, x.nao_combina_com_id,
                   x.elemento AS elemento_da_maldicao, r.nome AS ritual, r.circulo,
                   nullif(r.elemento, 'à escolha') AS elemento_do_ritual, e.nome AS pericia, t.nome AS temporaria_de
            FROM personagem_item_modificacoes m JOIN personagem_itens pi ON pi.id = m.personagem_item_id
            JOIN modificacoes x ON x.id = m.modificacao_id LEFT JOIN rituais r ON r.id = m.ritual_id
            LEFT JOIN personagem_rituais_ativos a ON a.id = m.personagem_ritual_ativo_id LEFT JOIN rituais t ON t.id = a.ritual_id
            LEFT JOIN pericias e ON e.id = m.pericia_id WHERE pi.personagem_id = ? ORDER BY m.id""", personagem_id):
        modificacoes[modificacao["personagem_item_id"]].append(modificacao)
    do_item, da_modificacao = _habilidades(conexao, personagem_id)
    for item in itens:
        for nome, achadas in partes.items():
            item[nome] = achadas.get(item["item_id"])
        item["modificacoes"] = modificacoes[item["id"]]
        # Itens guardados, como um kit, ajudam só de estar com você. Munição precisa ser escolhida.
        item["valendo"] = bool(item["em_uso"] or (item["modo"] == "guardado" and not item["municao"]))
        item["habilidades"] = [habilidade | {"modificacao": None} for habilidade in do_item[item["item_id"]]]
        for modificacao in item["modificacoes"]:
            item["habilidades"] += [habilidade | {"modificacao": modificacao}
                                    for habilidade in da_modificacao[modificacao["modificacao_id"]]]
        item["habilidades"] = [h for h in item["habilidades"] if _peso_serve(h["so_com_peso"], item["protecao"])]
        item["maldicoes"] = _maldicoes(item)
    return itens


def _habilidades(conexao, personagem_id: int) -> tuple[dict, dict]:
    """As habilidades por item e por modificação, com as consequências dentro."""
    dele = """h.item_id IN (SELECT item_id FROM personagem_itens WHERE personagem_id = ?1)
              OR h.modificacao_id IN (SELECT m.modificacao_id FROM personagem_item_modificacoes m
                                      JOIN personagem_itens pi ON pi.id = m.personagem_item_id WHERE pi.personagem_id = ?1)"""
    consequencias = defaultdict(list)
    for consequencia in linhas(conexao, f"""
            SELECT c.*, a.codigo, a.nome AS alvo, a.pericia_id, n.nome AS condicao, r.nome AS ritual, p.nome AS poder
            FROM item_consequencias c JOIN item_habilidades h ON h.id = c.habilidade_id
            LEFT JOIN alvos a ON a.id = c.alvo_id LEFT JOIN condicoes n ON n.id = c.condicao_id
            LEFT JOIN rituais r ON r.id = c.ritual_id LEFT JOIN poderes p ON p.id = c.poder_id
            WHERE {dele} ORDER BY c.id""", personagem_id):
        consequencias[consequencia["habilidade_id"]].append(consequencia)
    do_item, da_modificacao = defaultdict(list), defaultdict(list)
    for habilidade in linhas(conexao, f"""
            SELECT h.*, t.nome AS teste, e.nome AS exige_pericia
            FROM item_habilidades h LEFT JOIN pericias t ON t.id = h.teste_id LEFT JOIN pericias e ON e.id = h.exige_pericia_id
            WHERE {dele} ORDER BY h.id""", personagem_id):
        habilidade["consequencias"] = consequencias[habilidade["id"]]
        lista = do_item if habilidade["item_id"] is not None else da_modificacao
        lista[habilidade["item_id"] or habilidade["modificacao_id"]].append(habilidade)
    return do_item, da_modificacao


def _peso_serve(pedido: str | None, protecao: dict | None) -> bool:
    return pedido is None or (protecao is not None and (protecao["peso"] == "pesada") == (pedido == "pesada"))


def _maldicoes(item: dict) -> list[str | None]:
    """O elemento de cada maldição do item. None é uma que ainda falta escolher."""
    elementos = []
    if item["tipo"] == "amaldiçoado":
        elementos.append(item["elemento_do_item"] if item["elemento_do_item"] != "à escolha"
                         else item["elemento_do_poder"] or item["elemento_do_ritual"])
    for modificacao in item["modificacoes"]:
        if modificacao["especie"] == "maldição":
            elemento = modificacao["elemento_da_maldicao"]
            elementos.append(modificacao["elemento"] if elemento == "à escolha" else elemento)
    return elementos


def de_ataque(item: dict) -> bool:
    """Arma, munição ou algo como uma soqueira: o que ele muda no ataque vale só para o próprio ataque."""
    return bool(item["arma"] or item["municao"] or item["vale_no_desarmado"])


def e_este(texto: str | None, item: dict) -> bool:
    """Se o que foi escrito em um poder, como em A Favorita, é este item. Vale o nome ou o apelido."""
    return bool(texto) and texto.casefold() in (item["nome"].casefold(), item["nome_do_item"].casefold())


def efeitos_constantes(itens: list[dict], graus: dict) -> list[dict]:
    """O que os itens em uso mudam o tempo todo, sem pagar nem sortear.

    Cada efeito diz de que item veio e se é da maldição. Um 'definir' já entra no lugar dos
    bônus do próprio item, como a Blindada, que troca a resistência da proteção.
    """
    efeitos = []
    for item in itens:
        do_item = []
        if item["protecao"] and item["valendo"]:
            do_item.append(_efeito(item, None, "defesa", "somar", item["protecao"]["defesa"]))
        for habilidade in item["habilidades"]:
            if habilidade["quando"] != "em uso" or graus[habilidade["exige_pericia_id"]] < (habilidade["exige_grau"] or 0):
                continue
            for c in habilidade["consequencias"]:
                if c["o_que"] != "muda a ficha" or c["situacao"]:
                    continue
                # Um item na mochila já tem os próprios números, mas só muda a ficha se estiver em uso.
                if not item["valendo"] and c["codigo"] not in DO_ITEM:
                    continue
                codigo, pericia_id = _alvo_escolhido(c, item, habilidade["modificacao"])
                if codigo:
                    do_item.append(_efeito(item, habilidade["modificacao"], codigo, c["operacao"], c["valor"], pericia_id)
                                   | {"dados": c["dados"], "tipo_de_dano": c["tipo_de_dano"]})
        efeitos += _definidos_no_item(do_item)
    return efeitos


def _efeito(item, modificacao, codigo, operacao, valor, pericia_id=None) -> dict:
    motivo = f"{modificacao['nome']} ({item['nome']})" if modificacao else item["nome"]
    amaldicoado = modificacao["especie"] == "maldição" if modificacao else item["tipo"] == "amaldiçoado"
    return {"item": item, "motivo": motivo, "da_maldicao": amaldicoado, "da_modificacao": modificacao, "codigo": codigo,
            "pericia_id": pericia_id, "operacao": operacao, "valor": valor, "dados": None, "tipo_de_dano": None}


def _alvo_escolhido(consequencia: dict, item: dict, modificacao: dict | None) -> tuple[str | None, int | None]:
    """Troca 'a perícia escolhida' pela que foi escolhida. Sem a escolha, o efeito não vale."""
    codigo = consequencia["codigo"]
    if codigo in ("pericia_escolhida_1", "pericia_escolhida_2"):
        escolhida = (modificacao or item)["pericia_id"]
        return ("pericia", escolhida) if escolhida else (None, None)
    if codigo == "resistencia_escolhida":
        elemento = (modificacao or item)["elemento"]
        return (f"resistencia_{elemento.lower()}" if elemento else None), None
    return codigo, consequencia["pericia_id"]


def _definidos_no_item(efeitos: list[dict]) -> list[dict]:
    """Aplica os 'definir' de uma modificação sobre os bônus do mesmo item."""
    aprimorados = [e for e in efeitos if e["codigo"] == "bonus_item"]
    ficam = [e for e in efeitos if e["codigo"] != "bonus_item"]
    for aprimorado in aprimorados:
        # Sem perícia, vale para o bônus do próprio acessório. Com perícia, para o de Função adicional.
        qual = aprimorado["da_modificacao"]["pericia_id"] if aprimorado["da_modificacao"] else None
        dele = [e for e in ficam if e["pericia_id"] and e["operacao"] == "somar" and e["valor"] > 0
                and (e["pericia_id"] == qual if qual else e["da_modificacao"] is None)]
        for efeito in dele:
            efeito |= {"valor": max(efeito["valor"], aprimorado["valor"]), "motivo": aprimorado["motivo"]}
    for definido in [e for e in ficam if e["operacao"] == "definir" and e["valor"] is not None and e["da_modificacao"]]:
        ficam = [e for e in ficam if e is definido or e["codigo"] != definido["codigo"] or e["operacao"] != "somar"]
        definido["operacao"] = "somar"
    return ficam


def bonus(efeitos: list[dict], codigos: tuple, operacao: str = "somar", pericia_id: int | None = None) -> list[tuple]:
    """A conta de um valor, só com os itens. Bônus de itens diferentes não se somam: vale o maior.

    Na Defesa, a proteção soma com o escudo e com o que vem de maldições.
    """
    partes = [(e["item"]["id"], e["motivo"], e["valor"], e) for e in efeitos if e["operacao"] == operacao and e["valor"] is not None
              and (e["codigo"] in codigos or (pericia_id is not None and e["pericia_id"] == pericia_id))]
    if "defesa" not in codigos:
        return sem_acumular([parte[:3] for parte in partes])

    def fonte(efeito):
        if efeito["da_maldicao"]:
            return "maldição"
        protecao = efeito["item"]["protecao"]
        return "outro item" if not protecao else "escudo" if protecao["peso"] == "escudo" else "proteção"

    por_fonte = defaultdict(list)
    for parte in partes:
        por_fonte[fonte(parte[3])].append(parte[:3])
    return [linha for fonte in ("proteção", "escudo", "maldição", "outro item") for linha in sem_acumular(por_fonte[fonte])]


def do_poder_para_o_item(efeitos: list[dict], codigo: str, item: dict, poderes: list[dict]) -> list[tuple]:
    """O que os poderes mudam na categoria ou no espaço deste item."""
    favorita = next((p["escolhas"].get("arma") for p in poderes if p["poder_id"] == A_FAVORITA), None)
    conta = []
    for efeito in efeitos:
        if efeito["codigo"] == codigo and efeito["operacao"] == "somar" and not efeito["uso_id"]:
            escolhas = efeito["recebido"]["escolhas"]
            if {"item_escolhido": e_este(escolhas.get("item"), item), "arma_escolhida": e_este(escolhas.get("arma"), item),
                    "arma_favorita": e_este(favorita, item), "equipamento_geral": item["tipo"] in EQUIPAMENTO_GERAL,
                    }.get(efeito["condicao"], efeito["condicao"] is None):
                conta.append((efeito["motivo"], efeito["valor_fixo"]))
    return conta


def medir(item: dict, constantes: list[dict], efeitos: list[dict], poderes: list[dict], ajustes: dict) -> None:
    """Põe no item a conta da categoria e a dos espaços de cada unidade."""
    categoria = [("o item" if item["categoria"] is not None else "o círculo do ritual", item["categoria"] or item["circulo"] or 0)]
    ja_tem = item["tipo"] == "amaldiçoado"
    for modificacao in item["modificacoes"]:
        # A que um ritual pôs só por uma cena não muda a categoria.
        if modificacao["temporaria_de"]:
            continue
        maldicao = modificacao["especie"] == "maldição"
        categoria.append((modificacao["nome"], 2 if maldicao and not ja_tem else 1))
        ja_tem |= maldicao
    espacos = [("o item", item["espacos"])]
    for efeito in constantes:
        if efeito["item"] is item and efeito["codigo"] == "espaco_item":
            espacos.append((efeito["motivo"], efeito["valor"] - (total(espacos) if efeito["operacao"] == "definir" else 0)))
    if total(espacos) == 0.5 and any(poder["poder_id"] == INVENTARIO_ORGANIZADO for poder in poderes):
        espacos.append(("Inventário Organizado", -0.25))
    for conta, codigo in ((categoria, "categoria_item"), (espacos, "espaco_item")):
        conta += do_poder_para_o_item(efeitos, codigo, item, poderes)
        aplicar_ajustes(conta, [a for a in ajustes[codigo] if a["personagem_item_id"] in (None, item["id"])])
        if total(conta) < 0:
            conta.append(("mínimo de 0", -total(conta)))
    item["conta_da_categoria"], item["conta_dos_espacos"] = categoria, espacos


def poderes_dos_itens(itens: list[dict], ja_tem: set) -> list[dict]:
    """Os poderes que um item em uso dá, no formato de ficha.poderes_ativos()."""
    poderes = []
    for item in itens:
        for habilidade in item["habilidades"] if item["valendo"] else []:
            for c in habilidade["consequencias"]:
                poder_id = c["poder_id"] or item["poder_id"]
                if habilidade["quando"] == "em uso" and c["o_que"] == "poder" and poder_id and poder_id not in ja_tem:
                    ja_tem.add(poder_id)
                    poderes.append({"id": -item["id"], "poder_id": poder_id, "como_recebeu": "item", "no_nex": 0, "no_estagio": None,
                                    "vem_de_id": None, "pela_afinidade": 0, "escolhas": {}, "pelo_item": item["nome"]})
    return poderes


def rituais_dos_itens(itens: list[dict]) -> list[dict]:
    """Os rituais escolhidos que um item em uso deixa conjurar, como em Conjuração."""
    return [{"id": None, "ritual_id": h["modificacao"]["ritual_id"], "elemento": h["modificacao"]["elemento_do_ritual"],
             "conta_no_limite": 0, "fonte": item["nome"], "conhece": False, "so_em_voce": 0, "pe_a_menos": -(c["valor"] or 0)}
            for item in itens if item["valendo"] for h in item["habilidades"] if h["quando"] == "em uso" and h["modificacao"]
            for c in h["consequencias"] if c["o_que"] == "ritual" and h["modificacao"]["ritual_id"]]


def kits(itens: list[dict]) -> set[int]:
    """As perícias para as quais ele tem kit."""
    return ({item["pericia_id"] for item in itens if item["item_id"] == KIT}
            | {m["pericia_id"] for item in itens for m in item["modificacoes"] if m["modificacao_id"] == INSTRUMENTAL}) - {None}


def municao_da(arma: dict, itens: list[dict]) -> dict | None:
    """O pacote em uso que serve nesta arma."""
    return next((item for item in itens if item["em_uso"] and item["municao"] and serve_na_arma(item["municao"], arma)), None)


def serve_na_arma(municao: dict, arma: dict) -> bool:
    return arma["municao"] is not None and (municao["municao"] == arma["municao"] or (
        municao["municao"] == "qualquer bala" and arma["municao"].startswith("balas")))


def cabe(modificacao: dict, item: dict) -> bool:
    """Se a modificação pode ser aplicada neste item. Item elétrico fica a critério do mestre."""
    arma, protecao, municao = item["arma"], item["protecao"], item["municao"]
    classe = arma["classe"] if arma else "corpo a corpo" if item["vale_no_desarmado"] else None
    automatica = arma and (arma["automatica"] or any(c["codigo"] == "automatica" for h in item["habilidades"] for c in h["consequencias"]))
    return bool({
        "arma": classe, "arma corpo a corpo": classe == "corpo a corpo",
        "arma corpo a corpo ou de disparo": classe and classe != "fogo", "arma de fogo": classe == "fogo",
        "arma automática": automatica,
        "arma de fogo ou besta": classe == "fogo" or item["nome_do_item"] in ("Besta", "Balestra"),
        "balas curtas ou longas": municao and municao["municao"] in ("balas curtas", "balas longas", "qualquer bala"),
        "proteção": protecao, "proteção leve": protecao and protecao["peso"] == "leve",
        "proteção pesada": protecao and protecao["peso"] == "pesada", "acessório": item["tipo"] == "acessório",
        "utensílio ou vestimenta": item["tipo"] == "acessório" or item["vestimenta"],
        "item elétrico": True, "câmera de aura": item["nome_do_item"] == "Câmera de aura paranormal", "qualquer item": True,
    }[modificacao["cabe_em"]])


# Textos
def _alvo(consequencia: dict, habilidade: dict, item: dict) -> str:
    codigo = consequencia["codigo"]
    if codigo in ("pericia_escolhida_1", "pericia_escolhida_2"):
        return (habilidade["modificacao"] or item)["pericia"] or "a perícia escolhida"
    if codigo == "resistencia_escolhida":
        return f"Resistência: {(habilidade['modificacao'] or item)['elemento'] or 'o elemento escolhido'}"
    return consequencia["alvo"].removeprefix("Perícia: ").removeprefix("Atributo: ")


def texto_da_consequencia(c: dict, habilidade: dict, item: dict) -> str:
    """'8d6 de dano de perfuração (metade se resistir)'."""
    valor = " + ".join(str(v) for v in (c["dados"], c["mais"], c["valor"] if c["o_que"] != "ritual" else None) if v is not None)
    quanto = valor or c["igual_a"] or ""
    dono = habilidade["modificacao"] or item
    if c["o_que"] == "muda a ficha":
        alvo, v = _alvo(c, habilidade, item), c["valor"]
        texto = {"somar": f"{alvo} {v or 0:+d}", "dados_no_teste": f"{alvo} {v or 0:+d} {'dado' if abs(v or 0) == 1 else 'dados'}",
                 "definir": f"{alvo}: {quanto or c['tipo_de_dano']}", "multiplicar": f"{alvo} x{v}", "dividir": f"{alvo} dividido por {v}",
                 "conceder": "ignora toda a resistência a dano" if c["codigo"] == "ignora_rd" else alvo, "treinar": f"treinado em {alvo}", "somar_dado": f"{alvo} +{v} dado do mesmo tipo",
                 "ignorar_carga": f"{alvo} sem penalidade de carga"}[c["operacao"]].replace("-", "–")
    else:
        texto = {
            "dano": f"{quanto} de dano {'do tipo da arma' if c['tipo_de_dano'] == 'da arma' else f'de {c['tipo_de_dano']}'}",
            "cura": f"cura {quanto} PV" if valor else f"cura {quanto}", "guarda": f"guarda {quanto}",
            "dá condição": f"{c['condicao']}", "tira condição": f"tira {c['condicao']}",
            "imunidade": f"imune a {c['condicao'] or c['tipo_de_dano']}", "vulnerabilidade": f"vulnerável a {c['tipo_de_dano']}",
            "ritual": f"ritual {c['ritual'] or dono['ritual'] or 'escolhido'}",
            "poder": f"poder {c['poder'] or item['poder'] or 'escolhido'}", "ação a mais": f"a mais: {c['texto']}",
            "destrói o item": "o item é destruído", "regra": c["texto"],
        }.get(c["o_que"]) or f"{c['o_que']}: {quanto}"
    texto += " (multiplica no crítico)" if c["multiplica_no_critico"] else ""
    texto += f" ({c['situacao']})" if c["situacao"] else ""
    texto += {"metade": " (metade se resistir)", "evita": " (nada se resistir)"}.get(c["ao_resistir"], "")
    antes = [f"se sair {c['saiu']}"] * bool(c["saiu"]) + [f"se {c['se']}"] * bool(c["se"])
    return (", ".join(antes) + ": " if antes else "") + texto


def texto_da_habilidade(habilidade: dict, item: dict, dts: dict) -> str:
    """Uma linha com quando, quanto custa, em quem, o teste e o que acontece. dts: a DT de cada atributo."""
    h, partes = habilidade, []
    if h["quando"] not in ("em uso", "ao ativar"):
        partes.append(h["quando"])
    partes += [f"ação {h['acao']}" if h["acao"] in ("padrão", "completa", "livre") or (h["acao"] or "").startswith("de ") else
               f"ação de {h['acao']}" if h["acao"] in ("movimento", "interlúdio") else h["acao"]] * bool(h["acao"])
    partes += [f"{h['custo_pe']} PE"] * bool(h["custo_pe"]) + [h["custo_varia"]] * bool(h["custo_varia"])
    partes += [{"o item": "gasta o item", "carga": "gasta uma carga"}.get(h["gasta"])] * bool(h["gasta"])
    partes += [f"uma vez por {h['uma_vez_por']}"] * bool(h["uma_vez_por"]) + [f"só depois de {h['demora']}"] * bool(h["demora"])
    partes += [h["em_quem"]] * bool(h["em_quem"]) + [f"alcance {h['alcance']}" if h["alcance"] != "adjacente" else "adjacente"] * bool(h["alcance"])
    partes += [h["area"]] * bool(h["area"]) + [f"dura {h['duracao']}"] * bool(h["duracao"])
    if h["teste"]:
        dt = h["dt_fixa"] or dts[h["dt_atributo"]] + (dts["explosivos"] if item["tipo"] == "explosivo" else 0)
        texto = f"{'seu teste de ' if h['quem_testa'] == 'você' else ''}{h['teste']} DT {dt + h['dt_mais']}"
        texto += " + o custo do ritual" if h["dt_mais_o_custo"] else ""
        partes.append(texto + (f", +{h['dt_sobe']} por {h['dt_sobe_por']}" if h["dt_sobe"] else ""))
    partes += [f"sorteio {h['sorteio']}"] * bool(h["sorteio"])
    partes += [f"exige {('', 'treino', 'veterano', 'expert')[h['exige_grau'] or 0]} em {h['exige_pericia']}"] * bool(h["exige_grau"])
    partes += [f"exige {h['exige']}"] * bool(h["exige"])
    nome = " · ".join(x for x in (h["modificacao"] and h["modificacao"]["nome"], h["nome"]) if x)
    cabeca = f"{nome}{' (' + ', '.join(partes) + ')' if partes else ''}" if nome else ", ".join(partes)
    return (f"{cabeca}: " if cabeca else "") + "; ".join(texto_da_consequencia(c, h, item) for c in h["consequencias"])
