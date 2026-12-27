"""Confere uma ficha contra as regras do livro.

São só avisos: nada é bloqueado, porque o mestre pode liberar qualquer coisa.
Poderes dados pelo mestre não têm os requisitos conferidos.
"""

import sqlite3
from collections import Counter, defaultdict

from banco import linhas
from contas import numero, total
from ataques import COM_A_ARMA
from ficha import (ATRIBUTOS, CATEGORIAS, GRAUS, PELA_EXPOSICAO, SOBREVIVENTE, calcular, efeitos_ativos, nome_da_categoria,
                   poderes_ativos, somar_atributos, virou_agente)
from inventario import OPOSTOS, cabe

NEX_DOS_GRAUS = (35, 70)
PERICIAS_DO_TREINAMENTO = {1: 0, 2: 6, 3: 2}  # à escolha, para o Sobrevivente que vira agente de cada classe
NEX_DOS_CIRCULOS = {2: 25, 3: 55, 4: 85}  # Escolhido pelo Outro Lado
NEX_DE_APRENDER_RITUAL = {2: 45, 3: 75}
NEX_DA_AFINIDADE = 50
RITUAL_PREDILETO = 146
AUMENTO_DO_SOBREVIVENTE = 166
AGENTE_ESPECIAL = 3
AMALDICOAR_TECNOLOGIA = 4
MODIFICACOES_DO_RITUAL = {"básica": 1, "discente": 2, "verdadeira": 3}
# Em que item cada ritual cabe, pelo texto de ritual_formas.em_que.
CORPO_A_CORPO = "arma corpo a corpo"
CABE_NO_ITEM = {
    "1 arma corpo a corpo": lambda item: cabe({"cabe_em": CORPO_A_CORPO}, item),
    "1 arma corpo a corpo ou pacote de munição": lambda item: cabe({"cabe_em": CORPO_A_CORPO}, item) or item["municao"],
    "1 acessório ou arma de fogo": lambda item: any(cabe({"cabe_em": onde}, item) for onde in ("acessório", "arma de fogo"))}


class Aviso(str):
    """Um aviso que se resolve com uma escolha. fazer diz qual, para a tela abrir a janela certa."""

    def __new__(cls, texto: str, abrir: str, **detalhes):
        aviso = super().__new__(cls, texto)
        aviso.fazer = {"abrir": abrir} | detalhes
        return aviso


def _livre(momentos: list[int], usados: list[int]) -> int | None:
    """O primeiro NEX em que ainda sobra uma escolha. usados: os NEX das que já foram feitas."""
    return min((Counter(momentos) - Counter(usados)).elements(), default=None)


def _pericias_da_ficha(ficha: dict) -> dict[int, tuple]:
    return {pericia["id"]: (nome, pericia) for nome, pericia in ficha["pericias"].items()}


def falta_para_ter(conexao: sqlite3.Connection, personagem_id: int) -> dict[int, list[str]]:
    """Para cada poder do banco, os requisitos que este personagem ainda não cumpre."""
    ficha = calcular(conexao, personagem_id)
    p, poderes = ficha["personagem"], [poder for poder in ficha["poderes"] if poder["como_recebeu"] != "item"]
    permanentes = {a: total(c) for a, c in somar_atributos(p, efeitos_ativos(conexao, p, poderes)).items()}
    tidos = {poder["poder_id"] for poder in poderes}
    return {poder["id"]: _requisitos_que_faltam(conexao, poder | {"poder_id": poder["id"], "escolhas": {}}, p, poderes, permanentes,
                                                _pericias_da_ficha(ficha), tidos)
            for poder in linhas(conexao, "SELECT id, tipo, elemento FROM poderes")}


def conferir(conexao: sqlite3.Connection, personagem_id: int) -> list[str]:
    """O que falta escolher e o que foge das regras. Lista vazia quer dizer tudo certo.

    O que se resolve com uma escolha vem como Aviso.
    """
    ficha = calcular(conexao, personagem_id)
    p, avisos = ficha["personagem"], []
    # O que um item empresta não conta como poder dele.
    poderes = [poder for poder in ficha["poderes"] if poder["como_recebeu"] != "item"]
    nex, estagio = p["nex_da_classe"], p["estagio"] or 0
    pericias = _pericias_da_ficha(ficha)
    # Sem as condições do momento e sem os ajustes do mestre.
    permanentes = {a: total(c) for a, c in somar_atributos(p, efeitos_ativos(conexao, p, poderes)).items()}

    def contar(feitas, devidas, o_que, abrir, **detalhes):
        if feitas < devidas:
            avisos.append(Aviso(f"falta escolher {o_que} ({devidas - feitas})", abrir, **detalhes))
        elif feitas > devidas:
            avisos.append(f"sobra {o_que} ({feitas - devidas})")

    # Atributos
    pontos = conexao.execute("SELECT pontos_de_atributo FROM classes WHERE id = ?",
                             (SOBREVIVENTE if virou_agente(p) else p["classe_id"],)).fetchone()[0]
    iniciais = {atributo: p[f"{atributo.lower()}_inicial"] for atributo in ATRIBUTOS}
    if (soma := sum(iniciais.values())) != 5 + pontos:
        texto = f"atributos iniciais somam {soma}, e {'o Sobrevivente' if virou_agente(p) else 'a classe'} dá {5 + pontos}"
        avisos.append(Aviso(texto, "editar") if soma < 5 + pontos else texto)
    avisos += [f"{atributo} inicial {valor} passa de 3" for atributo, valor in iniciais.items() if valor > 3]
    maximo = 3 if p["progride_por"] == "estágio" else 5
    avisos += [f"{atributo} {valor} passa de {maximo}" for atributo, valor in permanentes.items() if valor > maximo]
    # O aumento do 3º estágio só vai até 3, e isso continua valendo para quem já virou agente.
    aumentados = [poder["escolhas"].get("atributo") for poder in poderes if poder["poder_id"] == AUMENTO_DO_SOBREVIVENTE]
    if virou_agente(p):
        avisos += [f"o aumento do 3º estágio não leva {atributo} além de 3" for atributo in aumentados
                   if atributo and iniciais[atributo] >= 3]

    # Trilha e afinidade
    por_estagio = p["progride_por"] == "estágio"
    if p["trilha_id"] and p["classe_da_trilha"] is None and p["progride_por"] != "NEX":
        avisos.append(f"{p['trilha']} avança por NEX, e {p['classe']} não")
    if not p["trilha_id"] and (estagio >= 2 if por_estagio else nex >= 10):
        avisos.append(Aviso("falta escolher a trilha", "trilha"))
    if p["trilha_id"] and (estagio < 2 if por_estagio else nex < 10):
        avisos.append("a trilha só vem no 2º estágio" if por_estagio else "a trilha só vem em NEX 10%")
    if p["trilha_id"]:
        exigida, profissao = conexao.execute("SELECT pericia_exigida_id, profissao_exigida FROM trilhas WHERE id = ?",
                                             (p["trilha_id"],)).fetchone()
        if exigida and (not pericias[exigida][1]["grau"] or profissao not in (None, pericias[exigida][1]["profissao"])):
            avisos.append(f"{p['trilha']} exige treino em {pericias[exigida][0]}{f' ({profissao})' if profissao else ''}")
    if not p["elemento_de_afinidade"] and (p["nex"] >= NEX_DA_AFINIDADE or (p["sofre_alteracoes"] and nex >= 10)):
        avisos.append(Aviso("falta escolher o elemento de afinidade", "elemento"))
    if p["afinidade"] and p["nex"] < NEX_DA_AFINIDADE:
        avisos.append("a afinidade só vem a partir de NEX 50%")
    if virou_agente(p) and p["sem_sanidade"]:
        avisos.append("o livro não diz quantos PD o Sobrevivente ganha ao virar agente: o mestre dá em um ajuste")

    # Vagas de poder da classe
    vagas = [momento for (momento,) in conexao.execute("""
        SELECT coalesce(nex, -estagio) FROM classe_ganhos WHERE classe_id = ? AND ganho = 'escolher poder'
        AND (nex <= ? OR estagio <= ?)""", (p["classe_id"], nex, estagio))]
    escolhidos = [poder["no_nex"] for poder in poderes if poder["como_recebeu"] == "escolha"]
    contar(len(escolhidos), len(vagas), "poder de classe", "poder", como="escolha",
           no_nex=None if por_estagio else _livre(vagas, escolhidos))

    # Treinos
    motivos = Counter(treino["motivo"] for treino in ficha["treinos"])
    escolher, por_grau = conexao.execute("SELECT pericias_a_escolher, pericias_por_grau FROM classes WHERE id = ?",
                                         (p["classe_id"],)).fetchone()
    if virou_agente(p):  # 1 de Sobrevivente, mais as livres do treinamento especial
        escolher = 1 + PERICIAS_DO_TREINAMENTO[p["classe_id"]]
    fixas = conexao.execute("SELECT count(*) FROM classe_pericias WHERE classe_id = ?", (p["classe_id"],)).fetchone()[0]
    treinadas_pela_classe = {t["pericia_id"] for t in ficha["treinos"] if t["motivo"] == "classe"}
    # "Uma ou outra" vem antes das livres e não conta nelas: senão, daria para gastar tudo nas livres.
    pares = [par for par in conexao.execute("""SELECT pericia_id, ou_pericia_id FROM classe_pericias
                                               WHERE classe_id = ? AND ou_pericia_id IS NOT NULL""", (p["classe_id"],))
             if not set(par) & treinadas_pela_classe]
    for uma, outra in pares:
        avisos.append(Aviso(f"a classe pede {pericias[uma][0]} ou {pericias[outra][0]}", "treino", motivo="classe", so=[uma, outra]))
    devidas = fixas + escolher + iniciais["INT"]
    contar(motivos["classe"] + min(len(pares), max(devidas - motivos["classe"], 0)), devidas, "perícia da classe", "treino", motivo="classe")
    da_origem, regra = conexao.execute("""
        SELECT pericias_a_escolher + (SELECT count(*) FROM origem_pericias WHERE origem_id = o.id), regra_da_escolha
        FROM origens o WHERE id = ?""", (p["origem_id"],)).fetchone()
    contar(motivos["origem"], da_origem, "perícia da origem", "treino", motivo="origem", regra=regra)
    # O NEX de cada ponto importa: a perícia dele já pode subir de grau depois.
    aumentos = [e["recebido"]["no_nex"] or 0 for e in efeitos_ativos(conexao, p, poderes)
                if e["codigo"] == "atributo_int" and e["operacao"] == "somar" and not e["condicao"] and not e["situacao"]
                for _ in range(e["valor_fixo"] or 0)]
    contar(motivos["aumento de Intelecto"], max(permanentes["INT"] - iniciais["INT"], 0), "perícia por aumento de Intelecto",
           "treino", motivo="aumento de Intelecto",
           no_nex=_livre(aumentos, [t["no_nex"] for t in ficha["treinos"] if t["motivo"] == "aumento de Intelecto"]))
    if por_grau is not None:
        for momento in NEX_DOS_GRAUS:
            if nex >= momento:
                ate_ali = [poder for poder in poderes_ativos(conexao, p | {"nex_da_classe": momento})
                           if (poder["no_nex"] or 0) <= momento]
                intelecto = total(somar_atributos(p, efeitos_ativos(conexao, p, ate_ali))["INT"])
                feitos = sum(t["motivo"] == "grau de treinamento" and t["no_nex"] == momento for t in ficha["treinos"])
                contar(feitos, por_grau + intelecto, f"perícia para subir de grau em NEX {momento}%", "treino",
                       motivo="grau de treinamento", no_nex=momento)
    por_pericia = Counter(t["pericia_id"] for t in ficha["treinos"] if t["motivo"] in ("origem", "classe", "aumento de Intelecto"))
    avisos += [f"{pericias[i][0]} foi treinada {vezes} vezes, e só uma conta" for i, vezes in por_pericia.items() if vezes > 1]
    for nome, pericia in pericias.values():
        if pericia["grau"] >= 2 and nex < NEX_DOS_GRAUS[pericia["grau"] - 2]:
            avisos.append(f"{nome} {GRAUS[pericia['grau']]} antes de NEX {NEX_DOS_GRAUS[pericia['grau'] - 2]}%")
        if nome == "Profissão" and pericia["grau"] and not pericia["profissao"]:
            avisos.append(Aviso("falta dizer qual é a Profissão", "profissao"))

    # Poderes
    opcoes = {i for (i,) in conexao.execute("SELECT poder_id FROM classe_poderes WHERE classe_id = ?", (p["classe_id"],))}
    deram = {poder["vem_de_id"] for poder in poderes}
    dao_poder = {i for (i,) in conexao.execute("""SELECT e.poder_id FROM poder_efeitos e JOIN alvos a ON a.id = e.alvo_id
                                                  WHERE a.codigo = 'poder' AND e.operacao = 'conceder' AND e.uso_id IS NULL""")}
    vezes = Counter(poder["poder_id"] for poder in poderes if not poder["pela_afinidade"])
    tidos, ja_avisados = {poder["poder_id"] for poder in poderes}, set()
    for poder in poderes:
        nome = f"{poder['nome']} [{poder['id']}]"
        if not poder["pela_afinidade"]:
            for escolha, regra in conexao.execute("SELECT escolha, regra FROM poder_escolhas WHERE poder_id = ?", (poder["poder_id"],)):
                if escolha not in poder["escolhas"]:
                    avisos.append(Aviso(f"{nome}: falta escolher {escolha}{f' ({regra})' if regra else ''}", "escolha",
                                        linha=poder["id"], escolha=escolha, regra=regra))
        elif not p["afinidade"] or poder["elemento"] not in (None, p["elemento_de_afinidade"]):
            avisos.append(f"{nome}: a segunda vez pede afinidade com o elemento dele")
        elif not vezes[poder["poder_id"]]:
            avisos.append(f"{nome}: a segunda vez pede já ter o poder")
        if poder["poder_id"] in dao_poder and poder["id"] not in deram:
            avisos.append(Aviso(f"{nome}: falta escolher o poder que ele dá", "poder", vem_de=poder["id"]))
        if vezes[poder["poder_id"]] > 1 and not poder["repetivel"] and poder["tipo"] != "habilidade" and poder["poder_id"] not in ja_avisados:
            ja_avisados.add(poder["poder_id"])
            avisos.append(f"{poder['nome']} só pode ser escolhido uma vez")
        if poder["como_recebeu"] == "escolha" and poder["tipo"] != "geral" and poder["poder_id"] not in opcoes:
            avisos.append(f"{nome} não é opção de {p['classe']}")
        if poder["como_recebeu"] in ("escolha", "exposição", "outro poder"):
            avisos += [f"{nome} pede {falta}" for falta in _requisitos_que_faltam(conexao, poder, p, poderes, permanentes, pericias, tidos)]

    avisos += _rituais(conexao, ficha, permanentes) + _itens(conexao, ficha)

    # Valores atuais
    for recurso, conta in ficha["maximos"].items():
        atual = p["san_atual" if recurso == "san" else f"{recurso}_atuais"]
        if atual > max(total(conta), 0):
            avisos.append(f"{recurso.upper()} atual {atual} passa do máximo {total(conta)}")
    return avisos


def _circulo_em(degraus: dict[int, int], nex: int) -> int:
    return max([1] + [circulo for circulo, minimo in degraus.items() if nex >= minimo])


def _rituais(conexao, ficha: dict, atributos: dict) -> list[str]:
    """Quantos rituais cada poder ensina, de que círculo, e o limite de conhecidos."""
    p, avisos = ficha["personagem"], []
    conhecidos = {i: ritual for ritual in ficha["rituais"] for i in ritual["ids"]}
    do_poder = defaultdict(list)
    for linha in linhas(conexao, "SELECT * FROM personagem_rituais WHERE personagem_id = ? ORDER BY id", p["id"]):
        if linha["id"] in conhecidos:
            do_poder[linha["personagem_poder_id"]].append((linha["no_nex"], conhecidos[linha["id"]]))
    atual = _circulo_em(NEX_DOS_CIRCULOS, p["nex_da_classe"])
    # Escolhido pelo Outro Lado: três rituais no começo e um a cada aumento.
    dos_aumentos = [nex for (nex,) in conexao.execute("SELECT nex FROM niveis WHERE nivel BETWEEN 1 AND ? ORDER BY nivel", (p["degrau"],))]
    # Por poder: quantos rituais, e o maior círculo que cabe a quem aprende em cada NEX.
    ensinam = {161: (3 + p["degrau"] - 1, lambda nex: _circulo_em(NEX_DOS_CIRCULOS, nex)),
               168: (1, lambda nex: _circulo_em(NEX_DE_APRENDER_RITUAL, nex)),
               270: (atual, lambda nex: atual),
               271: (max(atributos["INT"], 0) + max(atual - 2, 0), lambda nex: max(atual, 2)),
               299: (1, lambda nex: 1)}
    if p["elemento_de_afinidade"] == "Conhecimento":
        ensinam[229] = (1, lambda nex: 4)
    for poder in ficha["poderes"]:
        if poder["poder_id"] in ensinam and not poder["pela_afinidade"]:
            nome, (quantos, maior) = f"{poder['nome']} [{poder['id']}]", ensinam[poder["poder_id"]]
            tidos = do_poder[poder["id"]]
            if len(tidos) < quantos:
                quando = (_livre(dos_aumentos[:1] * 2 + dos_aumentos, [nex for nex, _ in tidos]) if poder["poder_id"] == 161
                          else poder["no_nex"] if poder["poder_id"] in (168, 299) else None)
                avisos.append(Aviso(f"{nome}: falta escolher ritual ({quantos - len(tidos)})", "ritual", pelo_poder=poder["id"],
                                    no_nex=quando, circulo=maior(p["nex_da_classe"] if quando is None else quando)))
            elif len(tidos) > quantos:
                avisos.append(f"{nome}: sobra ritual ({len(tidos) - quantos})")
            avisos += [f"{nome}: {ritual['nome']} é de {ritual['circulo']}º círculo, e o máximo era {maior(nex)}º"
                       for nex, ritual in tidos if ritual["circulo"] > maior(nex)]
        predileto = poder["escolhas"].get("ritual") if poder["poder_id"] == RITUAL_PREDILETO else None
        if predileto and not any(r["ritual_id"] == predileto and r["conhece"] for r in ficha["rituais"]):
            avisos.append(f"{poder['nome']} [{poder['id']}]: ele não conhece {ficha['nome_do_ritual'][predileto]}")
    geral = ficha["geral_dos_rituais"]
    if geral["no_limite"] > geral["limite_de_conhecidos"]:
        avisos.append(f"{geral['no_limite']} rituais contam no limite de conhecidos, que é {geral['limite_de_conhecidos']}")
    itens = {item["id"]: item for item in ficha["itens"]}
    for ativo in ficha["rituais_ativos"]:
        nome, item = f"{ativo['nome']} [{ativo['id']}]", itens.get(ativo["personagem_item_id"])
        pede_item = ativo["ritual_id"] == AMALDICOAR_TECNOLOGIA or any(
            texto in COM_A_ARMA for texto in [e["situacao_do_ritual"] for e in ativo["efeitos"]] + [r["quando"] for r in ativo["rolagens"]])
        if pede_item and not item:
            avisos.append(f"{nome}: falta dizer em qual item ele está")
        if item and not CABE_NO_ITEM.get(ativo["em_que"], lambda item: True)(item):
            avisos.append(f"{nome}: é só para {ativo['em_que']}, e está em {item['nome']}")
        if any(r["tipo_de_dano"] == "o do ritual" for r in ativo["rolagens"]) and not ativo["elemento"]:
            avisos.append(f"{nome}: falta escolher o elemento")
        if ativo["ritual_id"] == AMALDICOAR_TECNOLOGIA and item:
            postas = [m for m in item["modificacoes"] if m["personagem_ritual_ativo_id"] == ativo["id"]]
            if len(postas) != MODIFICACOES_DO_RITUAL[ativo["forma"]]:
                quantas = MODIFICACOES_DO_RITUAL[ativo["forma"]]
                avisos.append(f"{nome}: a forma {ativo['forma']} dá {quantas} {'modificação' if quantas == 1 else 'modificações'}, "
                              f"e o item recebeu {len(postas)}")
            avisos += [f"{nome}: {m['nome']} é maldição, e ele só dá modificações" for m in postas if m["especie"] == "maldição"]
    sustentados = [ativo["nome"] for ativo in ficha["rituais_ativos"] if ativo["duracao"] == "sustentada"]
    if len(sustentados) > 1:
        avisos.append(f"cada conjurador só sustenta um ritual por vez, e estão ativos {', '.join(sustentados)}")
    return avisos


def _itens(conexao, ficha: dict) -> list[str]:
    """Patente, carga, mãos, vestimentas, proficiência e as regras de modificações e maldições."""
    itens, patente, avisos = ficha["itens"], ficha["patente"], []
    em_uso = [item for item in itens if item["em_uso"]]

    # O que ele pode levar
    pelo_prestigio = linhas(conexao, "SELECT nome, prestigio FROM patentes WHERE prestigio <= ? ORDER BY prestigio DESC LIMIT 1",
                            ficha["personagem"]["prestigio"])
    if pelo_prestigio and pelo_prestigio[0]["prestigio"] > patente["prestigio"]:
        avisos.append(f"o prestígio já dá para {pelo_prestigio[0]['nome']}, e a patente é {patente['nome']}")
    for categoria, quantos in sorted(patente["usados"].items()):
        if not quantos:
            continue
        if categoria > 4:
            avisos.append(f"{quantos} na categoria {nome_da_categoria(categoria)}, que nenhuma patente libera")
        elif categoria and quantos > patente[f"categoria_{categoria}"]:
            avisos.append(f"{quantos} na categoria {CATEGORIAS[categoria]}, e {patente['nome']} libera {patente[f'categoria_{categoria}']}")
    capacidade = total(ficha["valores"]["carga"])
    if ficha["espacos"] > 2 * capacidade:
        avisos.append(f"{numero(ficha['espacos'])} espaços passam do dobro da carga, que é {numero(capacidade)}")
    elif ficha["sobrecarregado"]:
        avisos.append(f"sobrecarregado: {numero(ficha['espacos'])} espaços para {numero(capacidade)} de carga")

    # O que está em uso
    maos = sum(2 if item["arma"] and item["arma"]["empunhadura"] == "duas mãos" else 1
               for item in em_uso if item["modo"] == "empunhado" and not item["vale_no_desarmado"])
    if maos > 2:
        avisos.append(f"os itens em uso pedem {maos} mãos")
    vestimentas = sum(item["vestimenta"] for item in em_uso)
    if vestimentas > total(ficha["valores"]["vestimentas"]):
        avisos.append(f"{vestimentas} vestimentas com bônus em uso, e o limite é {total(ficha['valores']['vestimentas'])}")
    pesos = Counter("escudo" if item["protecao"]["peso"] == "escudo" else "proteção" for item in em_uso if item["protecao"])
    avisos += [f"{quantos} itens do tipo {peso} em uso: só vale a Defesa do maior" for peso, quantos in pesos.items() if quantos > 1]
    avisos += [f"sem proficiência com {nome}: –2 dados em testes de Força e Agilidade" for nome in ficha["sem_proficiencia"]]
    avisos += [f"sem proficiência com {ataque['nome']}: –2 dados no ataque" for ataque in ficha["ataques"]
               if ataque["em_uso"] and not ataque["proficiente"]]

    # Cada item
    libera_maldicoes = conexao.execute("SELECT nome, prestigio FROM patentes WHERE id = ?", (AGENTE_ESPECIAL,)).fetchone()
    for item in itens:
        nome = f"{item['nome']} [{item['id']}]"
        if item["escolhe"] and not (item["pericia_id"] or item["elemento"] or item["ritual_id"] or item["poder_id"] or item["ser"]):
            avisos.append(Aviso(f"{nome}: falta escolher {item['escolhe']}", "item", linha=item["id"]))
        if item["unico"] and item["quantidade"] > 1:
            avisos.append(f"{nome}: só existe um")
        for m in item["modificacoes"]:
            if m["escolhe"] and not m["escolha_opcional"] and not (m["pericia_id"] or m["elemento"] or m["ritual_id"]):
                avisos.append(f"{nome}: falta escolher {m['escolhe']} para {m['nome']}")
            if not cabe(m, item):
                avisos.append(f"{nome}: {m['nome']} é só para {m['cabe_em']}")
            if m["nao_combina_com_id"] in {outra["modificacao_id"] for outra in item["modificacoes"]}:
                avisos.append(f"{nome}: {m['nome']} não combina com outra modificação dele")
        elementos = set(item["maldicoes"])
        avisos += [f"{nome}: maldições de {e} e {OPOSTOS[e]} não ficam no mesmo item" for e in sorted(elementos & set(OPOSTOS))
                   if OPOSTOS[e] in elementos]
        if item["maldicoes"] and item["conta_no_limite"] and patente["prestigio"] < libera_maldicoes[1]:
            avisos.append(f"{nome}: a Ordem só libera itens amaldiçoados a partir de {libera_maldicoes[0]}")
    unicos = Counter(item["nome_do_item"] for item in itens if item["unico"])
    return avisos + [f"{nome}: só existe um" for nome, vezes in unicos.items() if vezes > 1]


def _requisitos_que_faltam(conexao, poder, p, poderes, atributos, pericias, tidos) -> list[str]:
    """Compara com o personagem de agora, e não com o de quando ele recebeu o poder."""
    faltam, i = [], poder["poder_id"]
    for r in linhas(conexao, "SELECT * FROM requisito_atributos WHERE poder_id = ?", i):
        if atributos[r["atributo"]] < r["valor_minimo"]:
            faltam.append(f"{r['atributo']} {r['valor_minimo']}")
    for r in linhas(conexao, "SELECT * FROM requisito_pericias WHERE poder_id = ?", i):
        aceitas = [x for x in (r["pericia_id"] or poder["escolhas"].get("perícia 1"), r["ou_pericia_id"]) if x]
        if aceitas and all(pericias[x][1]["grau"] < r["grau_minimo"] for x in aceitas):
            faltam.append(f"{GRAUS[r['grau_minimo']]} em {' ou '.join(pericias[x][0] for x in aceitas)}")
    for r in linhas(conexao, """SELECT r.*, e.nome FROM requisito_poderes r JOIN poderes e ON e.id = r.poder_exigido_id
                                WHERE r.poder_id = ?""", i):
        iguais = [x for x in poderes if x["poder_id"] == r["poder_exigido_id"]]
        if r["poder_exigido_id"] not in tidos:
            faltam.append(r["nome"])
        elif r["mesma_escolha"] and poder["escolhas"] and all(x["escolhas"] != poder["escolhas"] for x in iguais):
            faltam.append(f"{r['nome']} com a mesma escolha")
    nex_minimo, elemento, quantos = conexao.execute(
        "SELECT nex_minimo, elemento, poderes_do_elemento_minimo FROM poderes WHERE id = ?", (i,)).fetchone()
    if nex_minimo and p["nex" if poder["tipo"] in PELA_EXPOSICAO else "nex_da_classe"] < nex_minimo:
        faltam.append(f"NEX {nex_minimo}%")
    if quantos:
        # Resistir a Elemento conta como poder do elemento escolhido, e Aprender Ritual, como do elemento do ritual.
        do_ritual = {linha["personagem_poder_id"] for linha in linhas(conexao, """
            SELECT pr.personagem_poder_id FROM personagem_rituais pr JOIN rituais r ON r.id = pr.ritual_id
            WHERE pr.personagem_id = ? AND coalesce(pr.elemento, r.elemento) = ?""", p["id"], elemento)}
        do_elemento = {("linha", x["id"]) if x["id"] in do_ritual else x["poder_id"] for x in poderes if x["tipo"] == "paranormal" and x["poder_id"] != i
                       and ((x["elemento"] or x["escolhas"].get("elemento")) == elemento or x["id"] in do_ritual)}
        if len(do_elemento) < quantos:
            faltam.append(f"{quantos} outros poderes de {elemento}")
    return faltam
