"""O que a tela da ficha mostra e faz. As contas são de ficha.py, e as mudanças, de personagens.py.

    catalogo()  tudo o que dá para escolher, pedido uma vez só
    ver()       a ficha pronta para desenhar
    FAZ         o que cada botão da ficha faz

Quem chama confirma ou desfaz a transação, como em formularios.py.
"""

import json
import re
import sqlite3
from collections import Counter, defaultdict

import ficha as f
import inventario
import personagens as p
from ataques import COM_A_ARMA, EM_CORPO_A_CORPO, partes_do_dano, texto_da_opcao
from banco import linhas
from conferencia import AMALDICOAR_TECNOLOGIA, MODIFICACOES_DO_RITUAL, conferir, falta_para_ter
from contas import numero, texto_da_conta, total
from criar_fichas import SEM_AJUSTE
from homebrew import PRIMEIRO_ID
from mesa.formularios import ELEMENTOS, GRUPOS_DE_ALVOS, conferir as conferir_respostas

NOME_DO_ATRIBUTO = {"AGI": "Agilidade", "FOR": "Força", "INT": "Intelecto", "PRE": "Presença", "VIG": "Vigor"}
RECURSOS = {"pv": "PV", "pe": "PE", "san": "Sanidade", "pd": "PD"}
VALORES = {"defesa": "Defesa", "deslocamento": "Deslocamento", "limite_pe": "Limite de PE por turno", "carga": "Carga",
           "vestimentas": "Vestimentas com bônus", "rd_bloqueio": "Resistência no bloqueio"}
MOMENTOS = {"cena_de_acao": "Cena de ação", "etapa_ritualistica": "Etapa ritualística"}
# O que cada poder que dá outro poder deixa escolher.
TRANSCENDER, TRACOS, DILETANTE, FLASHBACK, VERSATILIDADE, EXPANSAO, ELE_ME_ENSINA = 85, 46, 127, 128, 164, 170, 288
COMO = {"origem": "origem", "classe": "classe", "escolha": "vaga da classe", "trilha": "trilha", "exposição": "exposição",
        "outro poder": "outro poder", "mestre": "mestre", "item": "item"}


# Os formulários, no mesmo formato de formularios.py
def _campo(nome: str, rotulo: str, tipo: str = "texto", **resto) -> dict:
    return {"nome": nome, "rotulo": rotulo, "tipo": tipo} | resto


AJUDA_DO_NEX = "Sobe 1 por círculo de cada ritual aprendido, e 1, 2 ou 5 conforme a exposição."


def _campos_de_criar(conexao) -> list[dict]:
    classes = linhas(conexao, "SELECT id, nome, progride_por, pd_inicial FROM classes ORDER BY id")

    def so(condicao):
        return {"classe": [str(c["id"]) for c in classes if condicao(c)]}
    por_nex = so(lambda c: c["progride_por"] == "NEX")
    niveis = [str(n) for (n,) in conexao.execute("SELECT nex FROM niveis WHERE nivel > 0 ORDER BY nivel")]
    return [
        _campo("nome", "Nome do personagem", obrigatorio=True), _campo("jogador", "Jogador"),
        _campo("classe", "Classe", "lista", obrigatorio=True, opcoes=[[str(c["id"]), c["nome"]] for c in classes]),
        _campo("origem", "Origem", "lista", obrigatorio=True,
               opcoes=[[str(i), nome] for i, nome in conexao.execute("SELECT id, nome FROM origens ORDER BY nome")]),
        *(_campo(a, NOME_DO_ATRIBUTO[a], "passo", minimo=0, maximo=5, padrao="1") for a in f.ATRIBUTOS),
        _campo("com_nivel", "Usar a regra de nível separado do NEX", "marcar", inteiro=True, se=por_nex),
        _campo("nivel", "Nível", "lista", padrao="1", opcoes=[str(n) for n in range(1, 21)], se=por_nex | {"com_nivel": [True]}),
        _campo("nex", "NEX", "lista", padrao="5", opcoes=[[n, f"{n}%"] for n in niveis], se=por_nex | {"com_nivel": [False, None]}),
        _campo("nex_exposto", "NEX", "passo", padrao="0", minimo=0, maximo=99, se=por_nex | {"com_nivel": [True]}, ajuda=AJUDA_DO_NEX),
        _campo("estagio", "Estágio", "lista", padrao="1", opcoes=[str(n) for n in range(1, 6)],
               se=so(lambda c: c["progride_por"] == "estágio")),
        _campo("patente", "Patente", "lista", padrao="1",
               opcoes=[[str(i), nome] for i, nome in conexao.execute("SELECT id, nome FROM patentes ORDER BY id")]),
        _campo("sem_sanidade", "Jogar sem Sanidade, com pontos de Determinação", "marcar", inteiro=True,
               se=so(lambda c: c["pd_inicial"] is not None))]


def _campos_de_editar(conexao, personagem: dict) -> list[dict]:
    """Só o que este personagem pode mudar."""
    trilhas = conexao.execute("SELECT id, nome FROM trilhas WHERE classe_id IS NULL OR classe_id = ? ORDER BY nome",
                              (personagem["classe_id"],))
    campos = [
        _campo("nome", "Nome do personagem", obrigatorio=True), _campo("jogador", "Jogador"),
        *(_campo(f"{a.lower()}_inicial", f"{NOME_DO_ATRIBUTO[a]} inicial", "passo", minimo=0, maximo=5) for a in f.ATRIBUTOS)]
    if personagem["progride_por"] == "NEX":
        niveis = [str(n) for n in range(1, 21)]
        campos += [_campo("nivel", "Nível", "lista", opcoes=[["", "o mesmo do NEX"], *niveis], ajuda="Só para a regra de nível separado do NEX."),
                   _campo("nex", "NEX", "lista", obrigatorio=True, se={"nivel": ["", None]},
                          opcoes=[[str(n), f"{n}%"] for (n,) in conexao.execute("SELECT nex FROM niveis WHERE nivel > 0 ORDER BY nex")]),
                   _campo("nex_exposto", "NEX", "passo", minimo=0, maximo=99, obrigatorio=True, se={"nivel": niveis}, ajuda=AJUDA_DO_NEX)]
    elif personagem["progride_por"] == "estágio":
        campos.append(_campo("estagio", "Estágio", "lista", opcoes=[str(n) for n in range(1, 6)], obrigatorio=True))
    if personagem["progride_por"] != "não progride":
        campos.append(_campo("trilha", "Trilha", "lista", opcoes=[["", "nenhuma"], *([str(i), nome] for i, nome in trilhas)]))
    campos += [
        _campo("elemento_de_afinidade", "Elemento de afinidade", "lista", opcoes=[["", "nenhum"], *ELEMENTOS]),
        _campo("afinidade", "Já tem a afinidade", "marcar"),
        _campo("patente", "Patente", "lista",
               opcoes=[[str(i), nome] for i, nome in conexao.execute("SELECT id, nome FROM patentes ORDER BY id")]),
        _campo("prestigio", "Prestígio", "passo", minimo=0, maximo=9999)]
    if personagem["pd_inicial"] is not None:
        campos.append(_campo("sem_sanidade", "Jogar sem Sanidade, com pontos de Determinação", "marcar", inteiro=True))
    return campos


def _respostas_de_editar(personagem: dict, campos: list[dict]) -> dict:
    da_ficha = personagem | {"trilha": personagem["trilha_id"], "patente": personagem["patente_id"], "nex_exposto": personagem["nex"]}
    return {c["nome"]: bool(valor) if c["tipo"] == "marcar" else "" if valor is None else str(valor)
            for c in campos for valor in [da_ficha[c["nome"]]]}


def _conferidas(campos: list[dict], respostas: dict) -> dict:
    certas, erros = conferir_respostas(campos, respostas, {})
    if erros:
        raise ValueError("\n".join(erros))
    return certas


# O que dá para escolher
def _alvos(conexao) -> list[dict]:
    """Onde um ajuste pode entrar, e o que ele pode fazer ali."""
    alvos = []
    for a in linhas(conexao, f"SELECT codigo, nome, etapa FROM alvos WHERE id NOT IN {SEM_AJUSTE} ORDER BY etapa, id"):
        concede = a["codigo"].startswith("prof_") or a["codigo"] in ("automatica", "agil")
        alvos.append({"codigo": a["codigo"], "nome": a["nome"].removeprefix("Perícia: ").removeprefix("Atributo: "),
                      "grupo": "Proficiências e propriedades" if concede else GRUPOS_DE_ALVOS[a["etapa"]],
                      "faz": ["conceder"] if concede else ["somar", "definir", "dados_no_teste"] if a["etapa"] == 3 or a["codigo"] == "ataque"
                      else ["somar", "definir"]})
    return alvos


def _rituais(conexao) -> list[dict]:
    """Os rituais, com o que cada forma pede para ficar valendo na ficha."""
    formas, opcoes, na_arma, valem = defaultdict(list), defaultdict(list), set(), set()
    for tabela, onde in (("ritual_efeitos", "situacao"), ("ritual_rolagens", "quando")):
        for ritual_id, forma, opcao, quando in conexao.execute(f"SELECT ritual_id, forma, opcao, {onde} FROM {tabela} ORDER BY id"):
            chave = ritual_id, forma
            if opcao and opcao not in opcoes[chave]:
                opcoes[chave].append(opcao)
            if quando in COM_A_ARMA:
                na_arma.add(chave)
            if tabela == "ritual_efeitos" or quando in (*COM_A_ARMA, EM_CORPO_A_CORPO):
                valem.add(chave)
    for forma in linhas(conexao, "SELECT * FROM ritual_formas ORDER BY ritual_id, pe_a_mais"):
        chave = forma["ritual_id"], forma["forma"]
        tecnologia = forma["ritual_id"] == AMALDICOAR_TECNOLOGIA
        formas[forma["ritual_id"]].append({
            "forma": forma["forma"], "descricao": forma["descricao"], "resumo": _resumo_da_forma(forma), "opcoes": opcoes[chave],
            "fica_valendo": chave in valem or tecnologia, "pede_item": chave in na_arma or tecnologia,
            "modificacoes": MODIFICACOES_DO_RITUAL[forma["forma"]] if tecnologia else 0})
    return [r | {"formas": formas[r["id"]]} for r in linhas(conexao, "SELECT id, nome, descricao, circulo, elemento FROM rituais ORDER BY nome")]


def _resumo_da_forma(forma: dict) -> str:
    duracao = f"{forma['rodadas']} rodadas" if forma["duracao"] == "rodadas" else forma["duracao"]
    return f"execução {forma['execucao']}, alcance {forma['alcance']}, {forma['onde']}: {forma['em_que']}, duração {duracao}"


def catalogo(conexao: sqlite3.Connection) -> dict:
    """Tudo o que dá para escolher, com o que a mesa já criou."""
    pericias = dict(conexao.execute("SELECT id, nome FROM pericias ORDER BY nome"))
    da_origem, da_trilha = defaultdict(list), defaultdict(list)
    for origem_id, pericia_id, profissao in conexao.execute("SELECT origem_id, pericia_id, profissao FROM origem_pericias"):
        da_origem[origem_id].append(pericias[pericia_id] + (f" ({profissao})" if profissao else ""))
    for poder in linhas(conexao, "SELECT * FROM poderes WHERE trilha_id IS NOT NULL ORDER BY ganho_no_nex, ganho_no_estagio"):
        quando = f"NEX {poder['ganho_no_nex']}%" if poder["ganho_no_nex"] else f"{poder['ganho_no_estagio']}º estágio"
        da_trilha[poder["trilha_id"]].append(f"{quando}, {poder['nome']}: {poder['descricao']}")
    origens = linhas(conexao, """SELECT o.id, o.nome, o.descricao, o.regra_da_escolha, o.pericias_a_escolher, p.nome AS poder,
                                 p.descricao AS do_poder FROM origens o JOIN poderes p ON p.id = o.poder_id ORDER BY o.nome""")
    return {
        "campos_de_criar": _campos_de_criar(conexao), "momentos": MOMENTOS, "atributos": NOME_DO_ATRIBUTO, "elementos": ELEMENTOS,
        "homebrew_a_partir_de": PRIMEIRO_ID, "pericias": [{"id": i, "nome": nome} for i, nome in pericias.items()],
        "classes": linhas(conexao, "SELECT id, nome, descricao, pontos_de_atributo FROM classes ORDER BY id"),
        "origens": [o | {"pericias": da_origem[o["id"]]} for o in origens],
        "trilhas": [t | {"poderes": da_trilha[t["id"]]} for t in linhas(
            conexao, "SELECT id, nome, descricao, classe_id, regra_especial FROM trilhas ORDER BY nome")],
        "rituais": _rituais(conexao), "alvos": _alvos(conexao),
        "itens": linhas(conexao, """SELECT id, nome, descricao, tipo, categoria, espacos, escolhe FROM itens
                                    WHERE id NOT IN (SELECT item_id FROM poder_itens) ORDER BY nome"""),
        "modificacoes": linhas(conexao, """SELECT id, nome, descricao, especie, cabe_em, elemento, escolhe, escolha_opcional
                                           FROM modificacoes ORDER BY nome""")}


def listar(conexao: sqlite3.Connection) -> list[dict]:
    return linhas(conexao, """
        SELECT p.id, p.nome, p.jogador, c.nome AS classe, t.nome AS trilha, o.nome AS origem, p.nex, p.nivel, p.estagio
        FROM personagens p JOIN classes c ON c.id = p.classe_id JOIN origens o ON o.id = p.origem_id
        LEFT JOIN trilhas t ON t.id = p.trilha_id ORDER BY p.nome, p.id""")


def poderes_para(conexao: sqlite3.Connection, personagem_id: int, como: str, vem_de: int | None = None) -> list[dict]:
    """Os poderes para escolher. sugerido: se é dos que esta escolha dá. falta: os requisitos que ele não cumpre.

    segunda: ele já tem, e só pode pegar de novo pela afinidade.
    """
    personagem = p.ler_personagem(conexao, personagem_id)
    tidos = p.poderes_ativos(conexao, personagem)
    fonte = next((poder["poder_id"] for poder in tidos if poder["id"] == vem_de), None)
    opcoes = {i for (i,) in conexao.execute("SELECT poder_id FROM classe_poderes WHERE classe_id = ?", (personagem["classe_id"],))}
    falta, vezes = falta_para_ter(conexao, personagem_id), defaultdict(int)
    for poder in tidos:
        vezes[poder["poder_id"]] += 1

    def sugerido(poder):
        tipo, da_classe = poder["tipo"], poder["id"] in opcoes
        primeiro = tipo == "trilha" and poder["ganho_no_nex"] == 10 and poder["trilha_id"] != personagem["trilha_id"]
        if como == "mestre":
            return True
        if como == "exposição":
            return poder["id"] == TRANSCENDER
        if como == "escolha":
            return da_classe or tipo == "geral"
        return {TRANSCENDER: tipo == "paranormal", TRACOS: tipo == "paranormal",
                DILETANTE: tipo == "geral" or (tipo == "classe" and not da_classe), EXPANSAO: tipo == "classe" and not da_classe,
                FLASHBACK: tipo == "origem", VERSATILIDADE: da_classe or (primeiro and poder["classe_id"] in (None, personagem["classe_id"])),
                ELE_ME_ENSINA: tipo == "paranormal" or (primeiro and poder["classe"] == "Ocultista"),
                }.get(fonte, tipo in ("geral", "classe", "paranormal", "extra"))
    saida = []
    for poder in linhas(conexao, """SELECT p.*, t.nome AS trilha, t.classe_id, c.nome AS classe FROM poderes p
                                    LEFT JOIN trilhas t ON t.id = p.trilha_id LEFT JOIN classes c ON c.id = t.classe_id ORDER BY p.nome"""):
        segunda = bool(vezes[poder["id"]] and poder["afinidade"] and not poder["repetivel"])
        faltam = list(falta[poder["id"]])
        if segunda and vezes[poder["id"]] > 1:
            faltam.append("já tem as duas vezes")
        elif segunda and not (personagem["afinidade"] and poder["elemento"] in (None, personagem["elemento_de_afinidade"])):
            faltam.append("já tem, e a segunda vez pede a afinidade")
        elif vezes[poder["id"]] and not segunda and not poder["repetivel"]:
            faltam.append("já tem")
        saida.append({"id": poder["id"], "nome": poder["nome"], "descricao": poder["descricao"], "afinidade": poder["afinidade"],
                      "tipo": poder["tipo"], "grupo": poder["trilha"] or poder["elemento"] or poder["tipo"], "sugerido": bool(sugerido(poder)),
                      "falta": faltam, "segunda": segunda})
    return saida


def modificacoes_para(conexao: sqlite3.Connection, linha: int) -> list[int]:
    """As modificações e maldições que cabem neste item."""
    item = p._item(conexao, linha)
    return [m["id"] for m in linhas(conexao, "SELECT id, cabe_em FROM modificacoes") if inventario.cabe(m, item)]


# A ficha
def _motivos(conta: list) -> str:
    """'10 de base + 3 de Agilidade'. Com um motivo só, também diz qual é."""
    texto = texto_da_conta(conta)
    return texto.partition(" = ")[2] or next((f"{texto} de {motivo}" for motivo, valor in conta if valor and valor == total(conta)), "")


def _conta(conta: list) -> dict:
    return {"valor": total(conta), "texto": numero(total(conta)), "conta": _motivos(conta)}


def _ver_ataque(ataque: dict) -> dict:
    opcoes = [{"nome": o["nome"], "texto": texto_da_opcao(o), "muda": bool(o["muda"]), "pede": o["pede"], "sorteio": o["sorteio"],
               "ate": sum(e["valor_fixo"] * e["vezes"] for e in o["efeitos"] if e["codigo"] == "ataque_ou_dano")} for o in ataque["opcoes"]]
    return {
        "nome": ataque["nome"], "item": ataque["item_id"], "em_uso": ataque["em_uso"], "pericia": ataque["pericia"],
        "dados": total(ataque["dados"]), "bonus": total(ataque["bonus"]), "dano": partes_do_dano(ataque),
        "critico": partes_do_dano(ataque, critico=True), "margem": ataque["margem"], "multiplicador": ataque["multiplicador"],
        "resumo": f._texto_do_ataque(ataque), "conta_do_teste": _motivos(ataque["bonus"]),
        "conta_dos_dados": _motivos(ataque["dados"]), "conta_do_dano": _motivos(ataque["bonus_do_dano"]),
        "custo": total(ataque["custo"]), "textos": ataque["textos"], "avisos": ataque.get("avisos", []),
        "opcoes": sorted(opcoes, key=lambda o: not o["muda"])}


def atacar(conexao: sqlite3.Connection, personagem_id: int, dados: dict, condicoes=()) -> dict:
    """O mesmo ataque com o que foi marcado nele."""
    return _ver_ataque(f.atacar(conexao, personagem_id, dados.get("item"), dados.get("marcas") or {}, modo=dados.get("modo"), condicoes=condicoes))


def _pode_tirar(poder: dict) -> bool:
    return (poder["como_recebeu"] not in ("origem", "classe", "trilha", "item")
            and (poder["como_recebeu"], poder["tipo"]) != ("exposição", "alteração"))


def _momento(personagem: dict, nex: int, da_exposicao: bool = False) -> str:
    """'NEX 15%' ou, com a regra de nível, 'nível 3'. O que vem da exposição é sempre pelo NEX."""
    if personagem["nivel"] is None or da_exposicao:
        return f"NEX {nex}%"
    return f"nível {20 if nex == 99 else nex // 5}"


def _ver_poderes(conexao, ficha: dict) -> list[dict]:
    pericias = {x["id"]: nome for nome, x in ficha["pericias"].items()}
    textos = {i: (descricao, afinidade) for i, descricao, afinidade in conexao.execute("SELECT id, descricao, afinidade FROM poderes")}
    pedem = defaultdict(list)
    for escolha in linhas(conexao, "SELECT * FROM poder_escolhas ORDER BY poder_id, escolha"):
        pedem[escolha["poder_id"]].append(escolha)
    saida = []
    for poder in ficha["poderes"]:
        do_item, segunda = poder["como_recebeu"] == "item", bool(poder["pela_afinidade"])
        escolhas = []
        for pedida in pedem[poder["poder_id"]] if not (segunda or do_item) else []:
            valor = poder["escolhas"].get(pedida["escolha"])
            texto = (pericias.get(valor) if pedida["escolha"].startswith("perícia")
                     else ficha["nome_do_ritual"].get(valor) if pedida["escolha"] == "ritual" else valor)
            escolhas.append({"escolha": pedida["escolha"], "regra": pedida["regra"], "valor": valor, "texto": texto})
        descricao, afinidade = textos[poder["poder_id"]]
        quando = f"{poder['no_estagio']}º estágio" if poder["no_estagio"] else _momento(
            ficha["personagem"], poder["no_nex"], poder["como_recebeu"] == "exposição") if poder["no_nex"] else ""
        saida.append({
            "linha": None if do_item else poder["id"], "poder_id": poder["poder_id"], "nome": poder["nome"], "tipo": poder["tipo"],
            "elemento": poder["elemento"], "segunda": segunda, "descricao": afinidade if segunda and afinidade else descricao,
            "de_onde": ", ".join(x for x in (poder.get("pelo_item") or COMO[poder["como_recebeu"]], quando) if x),
            "escolhas": escolhas, "pode_tirar": _pode_tirar(poder), "usos": [] if segunda else [
                {"id": uso["id"], "nome": uso["nome"], "texto": f._texto_do_uso(uso), "varia": uso["custo_pe"] is None, "pe": uso["custo_pe"] or 0,
                 "mais": uso["custo_pe_adicional"] or 0, "por": uso["custo_adicional_por"], "pv": uso["custo_pv"], "san": uso["custo_san"]}
                for uso in ficha["usos"] if uso["poder_id"] == poder["poder_id"]]})
    return saida


def _ver_rituais(conexao, ficha: dict) -> dict:
    rolagens = defaultdict(list)
    for r in linhas(conexao, "SELECT * FROM ritual_rolagens ORDER BY id"):
        rolagens[r["ritual_id"], r["forma"]].append(
            {"texto": f.texto_da_rolagem(r), "dados": r["dados"], "mais": r["mais"], "vezes": r["vezes"], "tipo": r["tipo_de_dano"] or r["o_que"]})
    geral, itens = ficha["geral_dos_rituais"], {item["id"]: item["nome"] for item in ficha["itens"]}
    return {
        "dt": _conta(geral["dt"]), "limite_pe": total(geral["limite_pe"]), "circulo": geral["circulo"], "no_limite": geral["no_limite"],
        "limite": geral["limite_de_conhecidos"],
        "conhecidos": [{"ritual_id": r["ritual_id"], "nome": r["nome"], "elemento": r["elemento"], "circulo": r["circulo"],
                        "descricao": r["descricao"], "linhas": r["ids"], "de_onde": ", ".join(dict.fromkeys(r["fontes"])),
                        "so_em_voce": bool(r["so_em_voce"]), "formas": [
                            {"forma": forma["forma"], "descricao": forma["descricao"], "resumo": _resumo_da_forma(forma),
                             "custo": _conta(forma["custo"]), "dt": _conta(forma["dt"]), "falta": forma["falta"],
                             "resistencia": forma["resistencia"] and f"{forma['resistencia']} {forma['se_resistir']}",
                             "rolagens": rolagens[r["ritual_id"], forma["forma"]]} for forma in r["formas"]]} for r in ficha["rituais"]],
        "ativos": [{"id": a["id"], "nome": a["nome"], "forma": a["forma"], "duracao": a["duracao"], "descricao": a["descricao"],
                    "detalhe": ", ".join(x for x in (a["opcao"], a["elemento"], itens.get(a["personagem_item_id"])) if x)}
                   for a in ficha["rituais_ativos"]]}


def _ver_itens(ficha: dict) -> dict:
    itens, patente = [], ficha["patente"]
    for item in ficha["itens"]:
        medida, ate = (item["municao"]["medida"], item["municao"]["dura"]) if item["municao"] else (item["guarda"], item["guarda_ate"])
        itens.append({
            "linha": item["id"], "nome": item["nome"], "nome_do_item": item["nome_do_item"], "apelido": item["apelido"], "tipo": item["tipo"],
            "descricao": item["descricao"], "quantidade": item["quantidade"], "em_uso": bool(item["em_uso"]), "modo": item["modo"],
            "categoria": f.nome_da_categoria(total(item["conta_da_categoria"])), "conta_da_categoria": _motivos(item["conta_da_categoria"]),
            "espacos": numero(total(item["conta_dos_espacos"])), "conta_no_limite": bool(item["conta_no_limite"]),
            "cargas": item["cargas"], "medida": medida, "ate": ate, "escolhe": item["escolhe"],
            "escolhido": item["pericia"] or item["elemento"] or item["ritual"] or item["poder"] or item["ser"],
            "habilidades": [inventario.texto_da_habilidade(h, item, ficha["dts"]) for h in item["habilidades"]],
            "modificacoes": [{"id": m["id"], "nome": m["nome"], "especie": m["especie"], "descricao": m["descricao"],
                              "escolhido": m["pericia"] or m["elemento"] or m["ritual"], "por": m["temporaria_de"]} for m in item["modificacoes"]]})
    return {"lista": itens, "espacos": numero(ficha["espacos"]), "carga": numero(total(ficha["valores"]["carga"])),
            "sobrecarregado": ficha["sobrecarregado"], "patente": patente["nome"], "credito": patente["credito"],
            "limites": [f"{patente['usados'].get(i, 0)} de {patente[f'categoria_{i}']} da categoria {f.CATEGORIAS[i]}" for i in range(1, 5)],
            "precos": [f"Maldições de {elemento}: ao falhar em um teste de {inventario.PRECO[elemento]}, perde {2 * vezes} de Sanidade"
                       for elemento, vezes in f.precos(ficha["itens"]).items()]}


def _ver_ajustes(conexao, personagem_id: int) -> list[dict]:
    saida = []
    for a in linhas(conexao, """SELECT j.*, a.nome AS alvo, coalesce(i.apelido, t.nome) AS item FROM personagem_ajustes j
                                JOIN alvos a ON a.id = j.alvo_id LEFT JOIN personagem_itens i ON i.id = j.personagem_item_id
                                LEFT JOIN itens t ON t.id = i.item_id WHERE j.personagem_id = ? ORDER BY j.id""", personagem_id):
        alvo = a["alvo"].removeprefix("Perícia: ").removeprefix("Atributo: ")
        mais = f"{a['valor'] or 0:+d}".replace("-", "–")
        texto = {"somar": f"{alvo} {mais}", "definir": f"{alvo} passa a ser {a['valor']}", "dados_no_teste": f"{alvo} {mais}d20",
                 "conceder": alvo}[a["operacao"]]
        saida.append({"id": a["id"], "motivo": a["motivo"], "ligado": bool(a["ativo"]),
                      "texto": texto + (f" a cada {a['a_cada']}" if a["a_cada"] else "") + (f", em {a['item']}" if a["item"] else "")})
    return saida


def ver(conexao: sqlite3.Connection, personagem_id: int, condicoes=()) -> dict:
    ficha = f.calcular(conexao, personagem_id, condicoes)
    personagem = ficha["personagem"]
    campos = _campos_de_editar(conexao, personagem)
    treinos = defaultdict(list)
    for t in ficha["treinos"]:
        treinos[t["pericia_id"]].append({"id": t["id"], "texto": t["motivo"] + (f", {_momento(personagem, t['no_nex'])}" if t["no_nex"] else "")})
    return {
        "id": personagem_id, "nome": personagem["nome"], "jogador": personagem["jogador"], "classe": personagem["classe"],
        "classe_id": personagem["classe_id"], "trilha": personagem["trilha"], "origem": personagem["origem"],
        "progresso": _progresso(personagem), "proximo": _proximo(conexao, personagem)[1], "sem_sanidade": bool(personagem["sem_sanidade"]),
        "com_nivel": personagem["nivel"] is not None,
        "virar_agente": personagem["progride_por"] == "estágio" and [
            _campo("classe", "Classe", "lista", obrigatorio=True, opcoes=[[str(i), nome] for i, nome in conexao.execute(
                "SELECT id, nome FROM classes WHERE id IN (SELECT value FROM json_each(?)) ORDER BY id", (json.dumps(list(p.TREINAMENTO_ESPECIAL)),))]),
            _campo("com_nivel", "Usar a regra de nível separado do NEX", "marcar", inteiro=True)],
        "editar": {"campos": campos, "respostas": _respostas_de_editar(personagem, campos)},
        "recursos": [{"codigo": r, "nome": RECURSOS[r], "atual": personagem[p.COLUNA_ATUAL[r]], "maximo": max(total(conta), 0),
                      "conta": _motivos(conta)} for r, conta in ficha["maximos"].items()],
        "machucado": ficha["machucado"],
        "atributos": [{"codigo": a, "nome": NOME_DO_ATRIBUTO[a]} | _conta(conta) for a, conta in ficha["atributos"].items()],
        "valores": [{"codigo": codigo, "nome": VALORES[codigo]} | _conta(ficha["valores"][codigo]) for codigo in VALORES if codigo in ficha["valores"]],
        "outros": [{"nome": nome} | _conta(conta) for nome, conta in ficha["outros"].items()],
        "pericias": [{"id": x["id"], "nome": nome, "profissao": x["profissao"], "atributo": x["atributo"], "grau": f.GRAUS[x["grau"]],
                      "dados": total(x["dados"]), "bonus": total(x["bonus"]), "conta_dos_dados": _motivos(x["dados"]),
                      "conta_do_bonus": _motivos(x["bonus"]), "pode_usar": x["pode_usar"], "falta_kit": x["falta_kit"],
                      "falta_treino": x["falta_treino"], "treinos": treinos[x["id"]]} for nome, x in ficha["pericias"].items()],
        "proficiencias": [nome.removeprefix("Proficiência com ") for nome in ficha["proficiencias"]],
        "lembretes": [f"{x['poder']}: {x['alvo']}, {x['operacao'].replace('_', ' ')} {x['valor']} ({x['quando']})" for x in ficha["lembretes"]],
        "ataques": [_ver_ataque(a) | {"modos": [m["nome"] for m in a["modos"]]}
                    for a in sorted(ficha["ataques"], key=lambda a: not a["em_uso"])],
        "poderes": _ver_poderes(conexao, ficha), "rituais": _ver_rituais(conexao, ficha), "itens": _ver_itens(ficha),
        "ajustes": _ver_ajustes(conexao, personagem_id),
        "avisos": [{"texto": _sem_numeros(aviso, ficha), "fazer": getattr(aviso, "fazer", None)} for aviso in conferir(conexao, personagem_id)]}


def _sem_numeros(aviso: str, ficha: dict) -> str:
    """O número da linha não diz nada na tela. No lugar dele, o NEX, quando ele tem o mesmo poder mais de uma vez."""
    repetidos = Counter(poder["nome"] for poder in ficha["poderes"])
    quando = {f"{poder['nome']} [{poder['id']}]": f" ({_momento(ficha['personagem'], poder['no_nex'], poder['como_recebeu'] == 'exposição')})" for poder in ficha["poderes"]
              if repetidos[poder["nome"]] > 1 and poder["no_nex"]}
    return re.sub(r"^(.+?) \[\d+\]", lambda achado: achado[1] + quando.get(achado[0], ""), aviso)


def _progresso(personagem: dict) -> str:
    if personagem["progride_por"] == "estágio":
        return f"{personagem['estagio']}º estágio"
    return (f"nível {personagem['nivel']}, " if personagem["nivel"] is not None else "") + f"NEX {personagem['nex']}%"


def _proximo(conexao, personagem: dict) -> tuple[dict, str | None]:
    """O que muda ao evoluir, e como isso se chama no botão. Nada, no fim da progressão."""
    if personagem["progride_por"] == "estágio":
        novo = personagem["estagio"] + 1
        return ({"estagio": novo}, f"{novo}º estágio") if novo <= 5 else ({}, None)
    if personagem["progride_por"] != "NEX":
        return {}, None
    if personagem["nivel"] is not None:
        novo = personagem["nivel"] + 1
        return ({"nivel": novo}, f"nível {novo}") if novo <= 20 else ({}, None)
    achado = conexao.execute("SELECT min(nex) FROM niveis WHERE nex > ?", (personagem["nex"],)).fetchone()[0]
    return ({"nex": achado}, f"NEX {achado}%") if achado else ({}, None)


# O que cada botão faz. Recebe a conexão, o personagem e os dados do pedido, e pode devolver um recado.
def criar(conexao: sqlite3.Connection, respostas: dict) -> int:
    r = _conferidas(_campos_de_criar(conexao), respostas)
    com_nivel = r.get("com_nivel")
    return p.criar(conexao, r["nome"], int(r["origem"]), int(r["classe"]), {a: r[a] for a in f.ATRIBUTOS}, jogador=r.get("jogador"),
                   nex=int(r["nex_exposto"] if com_nivel else r["nex"]) if "nex" in r or com_nivel else None, nivel=int(r["nivel"]) if com_nivel else None,
                   estagio=int(r["estagio"]) if "estagio" in r else None, sem_sanidade=bool(r.get("sem_sanidade")), patente=int(r["patente"]))


def _editar(conexao, i, d):
    campos = _campos_de_editar(conexao, p.ler_personagem(conexao, i))
    certas = _conferidas(campos, d["respostas"])
    numeros = ("nex", "nivel", "estagio", "trilha", "patente")
    novos = {c["nome"]: bool(certas.get(c["nome"])) * 1 if c["tipo"] == "marcar" else certas.get(c["nome"]) for c in campos}
    if "nex_exposto" in novos:
        exposto = novos.pop("nex_exposto")
        novos["nex"] = novos["nex"] if novos["nivel"] is None else exposto
    p.mudar(conexao, i, **{campo: int(valor) if campo in numeros and valor is not None else valor for campo, valor in novos.items()})


def _subir(conexao, i, d):
    personagem = p.ler_personagem(conexao, i)
    muda, nome = _proximo(conexao, personagem)
    if not muda:
        raise ValueError("não há mais para onde subir")
    antes, maximos = {x["id"] for x in p.poderes_ativos(conexao, personagem)}, p._maximos(conexao, i)
    p.mudar(conexao, i, **muda)
    novos = [x["nome"] for x in p.poderes_ativos(conexao, p.ler_personagem(conexao, i)) if x["id"] not in antes]
    ganhos = [f"{RECURSOS[r]} +{maximo - maximos[r]}" for r, maximo in p._maximos(conexao, i).items() if maximo > maximos[r]]
    return f"Chegou a {nome}. " + (f"Ganhou: {', '.join(novos + ganhos)}." if novos or ganhos else "")


def _virar_agente(conexao, i, d):
    if not d.get("classe"):
        raise ValueError("falta escolher a classe")
    p.virar_agente(conexao, i, int(d["classe"]), com_nivel=bool(d.get("com_nivel")))
    personagem = p.ler_personagem(conexao, i)
    return f"Agora é {personagem['classe']}, {_progresso(personagem)}. Guardou tudo o que tinha de Sobrevivente."


def _quanto(quanto: int, recurso: str) -> str:
    return f"{quanto} {'de ' if recurso == 'san' else ''}{RECURSOS[recurso]}"


def _gastar(conexao, i, d):
    """Paga o custo de algo, tudo ou nada. Sem Sanidade, PE e Sanidade saem dos PD."""
    personagem = p.ler_personagem(conexao, i)
    custos = defaultdict(int)
    for recurso in ("pe", "san", "pv"):
        quanto = int(d.get(recurso) or 0)
        if quanto < 0:
            raise ValueError("o custo não pode ser negativo")
        custos["pd" if personagem["sem_sanidade"] and recurso != "pv" else recurso] += quanto
    for recurso, quanto in custos.items():
        if quanto > personagem[p.COLUNA_ATUAL[recurso]]:
            raise ValueError(f"custa {_quanto(quanto, recurso)}, e só tem {personagem[p.COLUNA_ATUAL[recurso]]}")
        if quanto:
            p.mudar_atual(conexao, i, recurso, -quanto)
    pagos = [_quanto(quanto, recurso) for recurso, quanto in custos.items() if quanto]
    return f"{d.get('motivo') or 'Usou'}: gastou {' e '.join(pagos)}." if pagos else f"{d.get('motivo') or 'Usou'}: sem custo."


def _conjurar(conexao, i, d):
    """Paga, se foi ele quem conjurou, e põe o efeito na ficha, se fica nele."""
    recado = None
    if d.get("paga"):
        conhecidos = f.calcular(conexao, i)["rituais"]
        forma = next((forma for r in conhecidos if r["ritual_id"] == d["ritual_id"] and d.get("elemento_dele") in (None, r["elemento"])
                      for forma in r["formas"] if forma["forma"] == d["forma"]), None)
        if not forma:
            raise ValueError("ele não conhece este ritual nesta forma")
        recado = _gastar(conexao, i, {"pe": total(forma["custo"]), "motivo": d.get("nome")})
    if d.get("fica_valendo"):
        p.ativar_ritual(conexao, i, d["ritual_id"], d["forma"], d.get("opcao") or None, item=d.get("item"), elemento=d.get("elemento") or None,
                        modificacoes=[(m["id"], m.get("escolha")) for m in d.get("modificacoes") or []])
    return recado


def _aprender(conexao, i, d):
    p.aprender_ritual(conexao, i, d["ritual_id"], d.get("pelo_poder"), elemento=d.get("elemento") or None, no_nex=d.get("no_nex"))
    if p.ler_personagem(conexao, i)["nivel"] is not None:
        nome, circulo = conexao.execute("SELECT nome, circulo FROM rituais WHERE id = ?", (d["ritual_id"],)).fetchone()
        return f"{nome}: pela regra de nível, aprender soma {circulo} ao NEX. Mude em Editar, se ainda não contou."


def _treinar(conexao, i, d):
    ja = conexao.execute("SELECT 1 FROM personagem_treinos WHERE personagem_id = ? AND pericia_id = ? AND motivo = ? AND no_nex IS coalesce(?, no_nex)",
                         (i, d["pericia_id"], d["motivo"], d.get("no_nex"))).fetchone()
    if ja and d["motivo"] != "mestre":
        raise ValueError("esta perícia já foi escolhida por este motivo")
    p.treinar(conexao, i, d["pericia_id"], d["motivo"], d.get("no_nex"))


def _ajustar(conexao, i, d):
    operacao, valor = d["operacao"], str(d.get("valor") or "").strip().replace("–", "-")
    if operacao != "conceder":
        try:
            valor = int(valor)
        except ValueError:
            raise ValueError("o valor precisa ser um número inteiro, como 2 ou -5") from None
    motivo = (d.get("motivo") or "").strip() or "Ajuste do mestre"
    p.ajustar(conexao, i, d["alvo"], None if operacao == "conceder" else valor, motivo, operacao=operacao,
              a_cada=(d.get("a_cada") or None) if operacao == "somar" else None, item=d.get("item"))


def _item(conexao, i, d):
    campos = {campo: d[campo] for campo in ("apelido", "quantidade", "conta_no_limite", "cargas") if campo in d}
    if "apelido" in campos:
        campos["apelido"] = (campos["apelido"] or "").strip() or None
    p.mudar_item(conexao, d["linha"], escolha=d.get("escolha") or None, **campos)


def _pegar(conexao, i, d):
    p.pegar_item(conexao, i, d["item_id"], int(d.get("quantidade") or 1), escolha=d.get("escolha") or None,
                 conta_no_limite=d.get("conta_no_limite", True), em_uso=bool(d.get("em_uso")))


FAZ = {
    "editar": _editar, "subir": _subir, "gastar": _gastar, "conjurar": _conjurar, "treinar": _treinar, "ajustar": _ajustar,
    "item": _item, "pegar": _pegar,
    "atual": lambda c, i, d: p.mudar_atual(c, i, d["recurso"], int(d["quanto"])) and None,
    "encher": lambda c, i, d: p.encher(c, i),
    "trilha": lambda c, i, d: p.mudar(c, i, trilha=d["trilha_id"]),
    "elemento": lambda c, i, d: p.mudar(c, i, elemento_de_afinidade=d["elemento"]),
    "dar_poder": lambda c, i, d: p.dar_poder(c, i, d["poder_id"], como="escolha" if d.get("vem_de") else d.get("como") or "escolha", vem_de=d.get("vem_de"),
                                             pela_afinidade=bool(d.get("segunda")), no_nex=d.get("no_nex")) and None,
    "tirar_poder": lambda c, i, d: p.tirar_poder(c, d["linha"]),
    "escolher": lambda c, i, d: p.escolher(c, d["linha"], d["escolha"], d["valor"]),
    "tirar_treino": lambda c, i, d: p.tirar_treino(c, d["id"]),
    "pericia": lambda c, i, d: p.mudar_pericia(c, i, d["pericia_id"], atributo=d.get("atributo"), profissao=d.get("profissao")),
    "ligar_ajuste": lambda c, i, d: p.ligar_ajuste(c, d["id"], d["ligado"]),
    "tirar_ajuste": lambda c, i, d: p.tirar_ajuste(c, d["id"]),
    "aprender": _aprender,
    "virar_agente": _virar_agente,
    "esquecer": lambda c, i, d: p.esquecer_ritual(c, d["linha"]),
    "encerrar": lambda c, i, d: p.encerrar_ritual(c, d["id"]),
    "largar": lambda c, i, d: p.largar_item(c, d["linha"], d.get("quantidade")),
    "usar": lambda c, i, d: p.usar_item(c, d["linha"]) if d["em_uso"] else p.guardar_item(c, d["linha"]),
    "gastar_item": lambda c, i, d: p.gastar_item(c, d["linha"], int(d.get("quanto") or 1)),
    "recarregar": lambda c, i, d: p.recarregar_item(c, d["linha"]) and None,
    "modificar": lambda c, i, d: p.modificar_item(c, d["linha"], d["modificacao_id"], d.get("escolha") or None) and None,
    "tirar_modificacao": lambda c, i, d: p.tirar_modificacao(c, d["id"]),
}


def responder(conexao: sqlite3.Connection, acao: str, pedido: dict) -> dict:
    """As ações da tela da ficha. As que mudam algo devolvem a ficha já recalculada."""
    i, dados, condicoes = pedido.get("id"), pedido.get("dados") or {}, pedido.get("condicoes") or ()
    if acao == "ficha/inicio":
        return {"catalogo": catalogo(conexao), "personagens": listar(conexao)}
    if acao == "ficha/criar":
        return {"id": criar(conexao, dados), "personagens": listar(conexao)}
    if acao == "ficha/apagar":
        p.apagar(conexao, i)
        return {"personagens": listar(conexao)}
    if acao == "ficha/ver":
        return {"ficha": ver(conexao, i, condicoes)}
    if acao == "ficha/atacar":
        return {"ataque": atacar(conexao, i, dados, condicoes)}
    if acao == "ficha/poderes":
        return {"poderes": poderes_para(conexao, i, dados.get("como", "escolha"), dados.get("vem_de"))}
    if acao == "ficha/modificacoes":
        return {"cabem": modificacoes_para(conexao, dados["linha"])}
    if acao == "ficha/fazer" and pedido.get("o_que") in FAZ:
        recado = FAZ[pedido["o_que"]](conexao, i, dados)
        return {"recado": recado if isinstance(recado, str) else None, "ficha": ver(conexao, i, condicoes), "personagens": listar(conexao)}
    raise ValueError(f"não existe a ação {acao}")
