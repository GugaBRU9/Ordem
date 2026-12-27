"""Cria e muda personagens. Para ver o resultado, use ficha.py.

Toda mudança que mexe nos máximos mexe junto nos valores atuais: se os PV máximos
sobem 10, os atuais sobem 10. Se descem, os atuais descem o mesmo tanto, mas quem
tinha pelo menos 1 não chega a 0 por causa disso.

Quem abre a conexão decide quando gravar:

    with closing(conectar()) as conexao, conexao:
        ana = criar(conexao, "Ana", "Desgarrado", "Combatente", dict(AGI=2, FOR=2, INT=1, PRE=1, VIG=3))
        ajustar(conexao, ana, "pv_max", 15, "Pacto com a entidade")
"""

import sqlite3
from contextlib import contextmanager

from banco import inserir, linhas
from contas import total
from ficha import ATRIBUTOS, PELA_EXPOSICAO, TRANSCENDER, TREINAMENTO_ESPECIAL, calcular, ler_personagem, poderes_ativos
from inventario import ler_itens, poderes_dos_itens, serve_na_arma

# Aprender Ritual e Iniciado. Os outros poderes dizem que os rituais deles não contam no limite.
# O de Iniciado também não, para o ocultista: ele se soma aos de Escolhido pelo Outro Lado.
CONTAM_NO_LIMITE = (168, 299)
INICIADO, OCULTISTA = 299, 3
COLUNA_ATUAL = {"pv": "pv_atuais", "pe": "pe_atuais", "san": "san_atual", "pd": "pd_atuais"}


def _id(conexao: sqlite3.Connection, tabela: str, nome: str | int, coluna: str = "nome") -> int:
    """Aceita o nome ou o próprio id."""
    if isinstance(nome, int):
        return nome
    achado = conexao.execute(f"SELECT id FROM {tabela} WHERE {coluna} = ?", (nome,)).fetchone()
    if not achado:
        raise ValueError(f"não existe {nome!r} em {tabela}")
    return achado[0]


def _maximos(conexao, personagem_id) -> dict[str, int]:
    return {recurso: max(total(conta), 0) for recurso, conta in calcular(conexao, personagem_id)["maximos"].items()}


@contextmanager
def _mudanca(conexao: sqlite3.Connection, personagem_id: int):
    """Tudo ou nada. No fim, dá os poderes automáticos e acerta os valores atuais."""
    conexao.execute("SAVEPOINT mudanca")
    try:
        antes = _maximos(conexao, personagem_id)
        yield
        _dar_automaticos(conexao, personagem_id)
        _dar_armas_do_corpo(conexao, personagem_id)
        depois = _maximos(conexao, personagem_id)
        personagem = ler_personagem(conexao, personagem_id)
        for recurso, maximo in depois.items():
            coluna = COLUNA_ATUAL[recurso]
            atual = personagem[coluna]
            novo = maximo
            if recurso in antes:
                novo = atual + maximo - antes[recurso]
                if maximo < antes[recurso]:
                    novo = min(max(novo, min(atual, 1)), maximo)
            conexao.execute(f"UPDATE personagens SET {coluna} = ? WHERE id = ?", (novo, personagem_id))
    except BaseException:
        conexao.execute("ROLLBACK TO mudanca")
        conexao.execute("RELEASE mudanca")
        raise
    conexao.execute("RELEASE mudanca")


def _automaticos(conexao, personagem: dict) -> list[dict]:
    """Tudo o que origem, classe, trilha e exposição dão sozinhas, em qualquer NEX, nível ou estágio."""
    por_estagio = personagem["progride_por"] == "estágio"
    inicio = {"no_estagio": 1} if por_estagio else {"no_nex": min(personagem["nex_da_classe"], 5)}
    poderes = [{"poder_id": poder_id, "como_recebeu": "origem"} | inicio for (poder_id,) in conexao.execute(
        "SELECT poder_id FROM origens WHERE id = ?", (personagem["origem_id"],))]
    poderes += linhas(conexao, """
        SELECT poder_id, 'classe' AS como_recebeu, nex AS no_nex, estagio AS no_estagio
        FROM classe_ganhos WHERE classe_id = ? AND poder_id IS NOT NULL
        ORDER BY nex, estagio, id""", personagem["classe_id"])
    poderes += linhas(conexao, """
        SELECT id AS poder_id, 'trilha' AS como_recebeu, ganho_no_nex AS no_nex, ganho_no_estagio AS no_estagio
        FROM poderes WHERE trilha_id = ? ORDER BY ganho_no_nex, ganho_no_estagio""", personagem["trilha_id"])
    if personagem["nivel"] is not None or personagem["sofre_alteracoes"]:
        poderes += linhas(conexao, """
            SELECT g.poder_id, 'exposição' AS como_recebeu, g.nex AS no_nex, NULL AS no_estagio
            FROM exposicao_ganhos g JOIN poderes p ON p.id = g.poder_id
            WHERE p.elemento IS NULL OR p.elemento = ? ORDER BY g.nex""", personagem["elemento_de_afinidade"])
    return poderes


def _dar_automaticos(conexao, personagem_id: int) -> None:
    """Põe os que faltam até o ponto atual e tira os de uma trilha ou elemento que não é mais o dele."""
    personagem = ler_personagem(conexao, personagem_id)
    devidos = _automaticos(conexao, personagem)
    ids = {poder["poder_id"] for poder in devidos}
    tidos = linhas(conexao, """
        SELECT pp.id, pp.poder_id, pp.como_recebeu, pp.no_nex, pp.no_estagio, p.tipo, t.classe_id
        FROM personagem_poderes pp JOIN poderes p ON p.id = pp.poder_id LEFT JOIN trilhas t ON t.id = p.trilha_id
        WHERE pp.personagem_id = ?""", personagem_id)
    for poder in tidos:
        # Os poderes de trilha de outra classe ficam: são de quem já foi Sobrevivente.
        da_trilha = poder["como_recebeu"] == "trilha" and poder["classe_id"] in (None, personagem["classe_id"])
        if poder["poder_id"] not in ids and (da_trilha or (poder["como_recebeu"] == "exposição" and poder["tipo"] == "alteração")):
            conexao.execute("DELETE FROM personagem_poderes WHERE id = ?", (poder["id"],))
    ja = {(p["poder_id"], p["como_recebeu"], p["no_nex"], p["no_estagio"]) for p in tidos}
    da_origem = any(p["como_recebeu"] == "origem" for p in tidos)
    for poder in devidos:
        chave = (poder["poder_id"], poder["como_recebeu"], poder.get("no_nex"), poder.get("no_estagio"))
        if chave in ja or (poder["como_recebeu"] == "origem" and da_origem):
            continue
        limite = personagem["nex" if poder["como_recebeu"] == "exposição" else "nex_da_classe"]
        chegou = (poder["no_estagio"] <= (personagem["estagio"] or 0) if poder.get("no_estagio") is not None
                  else poder["no_nex"] <= limite)
        if chegou:
            inserir(conexao, "personagem_poderes", poder | {"personagem_id": personagem_id})


def _dar_armas_do_corpo(conexao, personagem_id: int) -> None:
    """Põe na ficha o que um poder ativo traz, como a Mordida, e tira quando ele deixa de valer."""
    personagem = ler_personagem(conexao, personagem_id)
    poderes = {poder["poder_id"] for poder in poderes_ativos(conexao, personagem)}
    poderes |= {poder["poder_id"] for poder in poderes_dos_itens(ler_itens(conexao, personagem_id), set(poderes))}
    do_poder = linhas(conexao, "SELECT * FROM poder_itens")
    devidos = {x["item_id"]: x for x in do_poder if x["poder_id"] in poderes
               and x["elemento_da_afinidade"] in (None, personagem["elemento_de_afinidade"])}
    tidos = {item_id for (item_id,) in conexao.execute("SELECT item_id FROM personagem_itens WHERE personagem_id = ?", (personagem_id,))}
    for item_id in {x["item_id"] for x in do_poder} & tidos - set(devidos):
        conexao.execute("DELETE FROM personagem_itens WHERE personagem_id = ? AND item_id = ?", (personagem_id, item_id))
    for item_id in set(devidos) - tidos:
        inserir(conexao, "personagem_itens", {"personagem_id": personagem_id, "item_id": item_id, "conta_no_limite": 0,
                                              "em_uso": 1 - devidos[item_id]["precisa_criar"]})


def _nex_certo(nex: int, nivel: int | None) -> None:
    """Com a regra de nível, o NEX sobe de 1 em 1 pela exposição. Sem ela, segue os aumentos da classe."""
    if not 0 <= nex <= 99:
        raise ValueError("o NEX vai de 0% a 99%")
    if nivel is None and nex % 5 and nex != 99:
        raise ValueError(f"NEX {nex}% só existe com a regra de nível: sem ela, o NEX sobe de 5 em 5")


def criar(conexao: sqlite3.Connection, nome: str, origem: str | int, classe: str | int, atributos: dict[str, int], *,
          nex: int | None = None, nivel: int | None = None, estagio: int | None = None, trilha: str | int | None = None,
          elemento: str | None = None, sem_sanidade: bool = False, jogador: str | None = None,
          patente: str | int = "Recruta") -> int:
    """Cria o personagem com tudo o que é automático e os valores atuais cheios. Devolve o id."""
    if set(atributos) != set(ATRIBUTOS):
        raise ValueError(f"informe os 5 atributos: {', '.join(ATRIBUTOS)}")
    origem_id, classe_id = _id(conexao, "origens", origem), _id(conexao, "classes", classe)
    achado = conexao.execute("SELECT progride_por, pd_inicial FROM classes WHERE id = ?", (classe_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe classe com id {classe_id}")
    progride_por, pd_inicial = achado
    if progride_por == "NEX":
        nex = (5 if nivel is None else 0) if nex is None else nex
        if estagio is not None or (nivel is None and nex < 5) or nivel == 0:
            raise ValueError("esta classe começa em NEX 5% (ou nível 1) e não tem estágio")
        _nex_certo(nex, nivel)
    else:
        if nex or nivel or (estagio is not None and progride_por != "estágio"):
            raise ValueError("Mundano e Sobrevivente ficam em NEX 0%, e só o Sobrevivente tem estágio")
        nex, estagio = 0, (estagio or 1) if progride_por == "estágio" else None
    if sem_sanidade and pd_inicial is None:
        raise ValueError("o livro não dá PD para esta classe")

    conexao.execute("SAVEPOINT criacao")
    try:
        personagem_id = inserir(conexao, "personagens", {
            "nome": nome, "jogador": jogador, "origem_id": origem_id, "classe_id": classe_id,
            "trilha_id": _id(conexao, "trilhas", trilha) if trilha is not None else None,
            "nex": nex, "nivel": nivel, "estagio": estagio, "elemento_de_afinidade": elemento,
            "patente_id": _id(conexao, "patentes", patente),
            "sem_sanidade": int(sem_sanidade), "pv_atuais": 0,
            **({"pd_atuais": 0} if sem_sanidade else {"pe_atuais": 0, "san_atual": 0}),
            **{f"{atributo.lower()}_inicial": valor for atributo, valor in atributos.items()}})
        conexao.execute("""INSERT INTO personagem_pericias (personagem_id, pericia_id, atributo_de_rolagem, profissao)
                           SELECT ?, p.id, p.atributo_padrao, o.profissao FROM pericias p
                           LEFT JOIN origem_pericias o ON o.pericia_id = p.id AND o.origem_id = ?""",
                        (personagem_id, origem_id))
        inicio = min(ler_personagem(conexao, personagem_id)["nex_da_classe"], 5)
        conexao.execute("""INSERT INTO personagem_treinos (personagem_id, pericia_id, motivo, no_nex)
                           SELECT ?, pericia_id, 'origem', ? FROM origem_pericias WHERE origem_id = ?""", (personagem_id, inicio, origem_id))
        _treinar_na_classe(conexao, personagem_id, classe_id, inicio)
        _dar_automaticos(conexao, personagem_id)
        _dar_armas_do_corpo(conexao, personagem_id)
        encher(conexao, personagem_id)
    except BaseException:
        conexao.execute("ROLLBACK TO criacao")
        conexao.execute("RELEASE criacao")
        raise
    conexao.execute("RELEASE criacao")
    return personagem_id


def _treinar_na_classe(conexao, personagem_id: int, classe_id: int, no_nex: int) -> None:
    """As perícias que a classe dá sem escolha."""
    conexao.execute("""INSERT INTO personagem_treinos (personagem_id, pericia_id, motivo, no_nex)
                       SELECT ?, pericia_id, 'classe', ? FROM classe_pericias
                       WHERE classe_id = ? AND ou_pericia_id IS NULL""", (personagem_id, no_nex, classe_id))


def virar_agente(conexao: sqlite3.Connection, personagem_id: int, classe: str | int, *, com_nivel: bool = False) -> None:
    """O treinamento especial: o Sobrevivente passa a ser um agente de NEX 5%, ou de nível 1 na regra de nível.

    Ele guarda o que já tinha e o estágio em que parou, e soma o que a classe dá na troca.
    """
    classe_id = _id(conexao, "classes", classe)
    if ler_personagem(conexao, personagem_id)["progride_por"] != "estágio":
        raise ValueError("só o Sobrevivente vira agente")
    if classe_id not in TREINAMENTO_ESPECIAL:
        raise ValueError("ele só pode virar Combatente, Especialista ou Ocultista")
    with _mudanca(conexao, personagem_id):
        conexao.execute("UPDATE personagens SET classe_id = ?, trilha_id = NULL, nex = ?, nivel = ? WHERE id = ?",
                        (classe_id, 0 if com_nivel else 5, 1 if com_nivel else None, personagem_id))
        _treinar_na_classe(conexao, personagem_id, classe_id, 5)
        if classe_id == OCULTISTA:
            conexao.execute("""UPDATE personagem_rituais SET conta_no_limite = 0 WHERE personagem_id = ? AND personagem_poder_id IN
                               (SELECT id FROM personagem_poderes WHERE poder_id = ?)""", (personagem_id, INICIADO))


def apagar(conexao: sqlite3.Connection, personagem_id: int) -> None:
    """Apaga o personagem com tudo o que é dele. Não tem volta."""
    if not conexao.execute("DELETE FROM personagens WHERE id = ?", (personagem_id,)).rowcount:
        raise ValueError(f"não existe personagem com id {personagem_id}")


def encher(conexao: sqlite3.Connection, personagem_id: int) -> None:
    """Deixa todos os valores atuais iguais aos máximos."""
    for recurso, maximo in _maximos(conexao, personagem_id).items():
        conexao.execute(f"UPDATE personagens SET {COLUNA_ATUAL[recurso]} = ? WHERE id = ?", (maximo, personagem_id))


def mudar_atual(conexao: sqlite3.Connection, personagem_id: int, recurso: str, quantidade: int) -> int:
    """Dano, gasto (negativo) ou cura (positivo) em pv, pe, san ou pd. Fica entre 0 e o máximo. Devolve o novo valor."""
    maximos = _maximos(conexao, personagem_id)
    if recurso not in maximos:
        raise ValueError(f"este personagem não tem {recurso!r}: use {', '.join(maximos)}")
    coluna = COLUNA_ATUAL[recurso]
    atual = ler_personagem(conexao, personagem_id)[coluna]
    # Quem já está acima do máximo não perde nada por ser curado.
    novo = max(min(atual + quantidade, max(maximos[recurso], atual)), 0)
    conexao.execute(f"UPDATE personagens SET {coluna} = ? WHERE id = ?", (novo, personagem_id))
    return novo


def mudar(conexao: sqlite3.Connection, personagem_id: int, **campos) -> None:
    """Muda nome, jogador, nex, nivel, estagio, trilha, elemento_de_afinidade, afinidade, sem_sanidade,
    patente, prestigio ou um atributo inicial, como for_inicial. O prestígio não muda a patente sozinho.

    Subir o NEX traz sozinho o que a classe e a trilha dão. Baixar não apaga nada:
    os poderes acima do NEX atual só deixam de valer.
    """
    aceitos = {"nome", "jogador", "nex", "nivel", "estagio", "trilha", "elemento_de_afinidade", "afinidade", "sem_sanidade",
               "patente", "prestigio", *(f"{atributo.lower()}_inicial" for atributo in ATRIBUTOS)}
    if errados := set(campos) - aceitos:
        raise ValueError(f"não dá para mudar {', '.join(sorted(errados))} por aqui")
    if "trilha" in campos:
        trilha = campos.pop("trilha")
        campos["trilha_id"] = None if trilha is None else _id(conexao, "trilhas", trilha)
    if "patente" in campos:
        campos["patente_id"] = _id(conexao, "patentes", campos.pop("patente"))
    personagem = ler_personagem(conexao, personagem_id)
    if "sem_sanidade" in campos:
        campos["sem_sanidade"] = int(campos["sem_sanidade"])
        if campos["sem_sanidade"] == personagem["sem_sanidade"]:
            del campos["sem_sanidade"]
        elif campos["sem_sanidade"]:
            if personagem["pd_inicial"] is None:
                raise ValueError("o livro não dá PD para esta classe")
            campos |= {"pe_atuais": None, "san_atual": None, "pd_atuais": 0}
        else:
            campos |= {"pe_atuais": 0, "san_atual": 0, "pd_atuais": None}
    if personagem["progride_por"] == "NEX":
        nex, nivel = campos.get("nex", personagem["nex"]), campos.get("nivel", personagem["nivel"])
        if (nivel is None and nex < 5) or nivel == 0:
            raise ValueError("esta classe precisa de pelo menos NEX 5% ou nível 1")
        _nex_certo(nex, nivel)
    elif campos.get("nex") or campos.get("nivel"):
        raise ValueError("Mundano e Sobrevivente ficam em NEX 0%")
    if campos.get("afinidade", personagem["afinidade"]) and not campos.get("elemento_de_afinidade", personagem["elemento_de_afinidade"]):
        raise ValueError("para ter afinidade, escolha o elemento dela")
    if "estagio" in campos and (personagem["progride_por"] != "estágio" or campos["estagio"] is None):
        raise ValueError("só o Sobrevivente tem estágio, e ele não pode ficar vazio")
    if campos:
        with _mudanca(conexao, personagem_id):
            conexao.execute(f"UPDATE personagens SET {', '.join(f'{campo} = :{campo}' for campo in campos)} WHERE id = :id",
                            campos | {"id": personagem_id})


def dar_poder(conexao: sqlite3.Connection, personagem_id: int, poder_id: int, *, como: str = "escolha",
              vem_de: int | None = None, pela_afinidade: bool = False, no_nex: int | None = None) -> int:
    """Dá um poder escolhido. Devolve o id da linha, usado em escolher() e em vem_de.

    como: 'escolha' (vaga da classe), 'mestre' (presente, sem conferir requisito) ou
    'exposição'. vem_de: a linha do poder que deu este, como o Transcender.
    """
    if como not in ("escolha", "mestre", "exposição"):
        raise ValueError("os de origem, classe e trilha entram sozinhos")
    personagem = ler_personagem(conexao, personagem_id)
    linha = {"personagem_id": personagem_id, "poder_id": poder_id, "pela_afinidade": int(pela_afinidade)}
    if vem_de is not None:
        fonte = linhas(conexao, "SELECT no_nex, no_estagio FROM personagem_poderes WHERE id = ? AND personagem_id = ?",
                       vem_de, personagem_id)
        if not fonte:
            raise ValueError(f"este personagem não tem o poder de linha {vem_de}")
        linha |= fonte[0] | {"como_recebeu": "outro poder", "vem_de_id": vem_de}
    else:
        # Vantagens, poderes de divisão e parecidos não ocupam vaga da classe.
        if conexao.execute("SELECT tipo FROM poderes WHERE id = ?", (poder_id,)).fetchone() == ("extra",):
            como = "mestre"
        # Com a regra de nível, Transcender deixa de ser poder de classe e vem da exposição.
        if como == "escolha" and poder_id == TRANSCENDER and personagem["nivel"] is not None:
            como = "exposição"
        linha["como_recebeu"] = como
        if personagem["progride_por"] == "estágio" and no_nex is None:
            linha["no_estagio"] = personagem["estagio"]
        else:
            linha["no_nex"] = no_nex if no_nex is not None else personagem["nex_do_degrau" if como == "exposição" else "nex_da_classe"]
    with _mudanca(conexao, personagem_id):
        return inserir(conexao, "personagem_poderes", linha)


def tirar_poder(conexao: sqlite3.Connection, personagem_poder_id: int) -> None:
    """Tira um poder escolhido, e junto o que veio dele. Os automáticos saem mudando a trilha, o elemento ou o NEX."""
    achado = linhas(conexao, """SELECT pp.personagem_id, pp.como_recebeu, p.tipo FROM personagem_poderes pp
                                JOIN poderes p ON p.id = pp.poder_id WHERE pp.id = ?""", personagem_poder_id)
    if not achado:
        raise ValueError(f"não existe a linha {personagem_poder_id} em personagem_poderes")
    poder = achado[0]
    if poder["como_recebeu"] in ("origem", "classe", "trilha") or (poder["como_recebeu"], poder["tipo"]) == ("exposição", "alteração"):
        raise ValueError("este poder é automático e voltaria sozinho")
    with _mudanca(conexao, poder["personagem_id"]):
        conexao.execute("DELETE FROM personagem_poderes WHERE id = ?", (personagem_poder_id,))


def escolher(conexao: sqlite3.Connection, personagem_poder_id: int, escolha: str, valor: str | int) -> None:
    """Responde, ou troca, o que o poder pergunta. Por exemplo: escolher(conexao, 12, 'atributo', 'FOR')."""
    achado = conexao.execute("SELECT personagem_id, poder_id FROM personagem_poderes WHERE id = ?",
                             (personagem_poder_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe a linha {personagem_poder_id} em personagem_poderes")
    personagem_id, poder_id = achado
    aceitas = [e for (e,) in conexao.execute("SELECT escolha FROM poder_escolhas WHERE poder_id = ?", (poder_id,))]
    if escolha not in aceitas:
        raise ValueError(f"este poder pede: {', '.join(aceitas) or 'nada'}")
    if escolha.startswith("perícia"):
        coluna, valor = "pericia_id", _id(conexao, "pericias", valor)
    elif escolha == "ritual":
        coluna, valor = "ritual_id", _id(conexao, "rituais", valor)
    else:
        coluna = escolha if escolha in ("atributo", "elemento") else "texto"
    with _mudanca(conexao, personagem_id):
        conexao.execute("DELETE FROM personagem_poder_escolhas WHERE personagem_poder_id = ? AND escolha = ?",
                        (personagem_poder_id, escolha))
        inserir(conexao, "personagem_poder_escolhas", {
            "personagem_poder_id": personagem_poder_id, "poder_id": poder_id, "escolha": escolha,
            coluna: valor if coluna in ("pericia_id", "ritual_id") else str(valor)})


def treinar(conexao: sqlite3.Connection, personagem_id: int, pericia: str | int, motivo: str,
            no_nex: int | None = None) -> int:
    """Registra um treino. 'grau de treinamento' e 'mestre' sobem um grau; os outros só treinam."""
    personagem = ler_personagem(conexao, personagem_id)
    if no_nex is None:
        no_nex = min(personagem["nex_da_classe"], 5) if motivo in ("origem", "classe") else personagem["nex_da_classe"]
    with _mudanca(conexao, personagem_id):
        return inserir(conexao, "personagem_treinos", {
            "personagem_id": personagem_id, "pericia_id": _id(conexao, "pericias", pericia),
            "motivo": motivo, "no_nex": no_nex})


def tirar_treino(conexao: sqlite3.Connection, treino_id: int) -> None:
    conexao.execute("DELETE FROM personagem_treinos WHERE id = ?", (treino_id,))


def mudar_pericia(conexao: sqlite3.Connection, personagem_id: int, pericia: str | int, *,
                  atributo: str | None = None, profissao: str | None = None) -> None:
    """Troca o atributo de rolagem ou a profissão."""
    for coluna, valor in (("atributo_de_rolagem", atributo), ("profissao", profissao)):
        if valor is not None:
            conexao.execute(f"UPDATE personagem_pericias SET {coluna} = ? WHERE personagem_id = ? AND pericia_id = ?",
                            (valor, personagem_id, _id(conexao, "pericias", pericia)))


def ajustar(conexao: sqlite3.Connection, personagem_id: int, alvo: str | int, valor: int | None, motivo: str, *,
            operacao: str = "somar", a_cada: str | None = None, item: int | None = None) -> int:
    """Buff, penalidade ou homebrew do mestre. alvo é um código da tabela alvos, como 'pv_max'. Devolve o id.

    item: a linha em personagem_itens. Em 'ataque', 'dano', 'margem', 'categoria_item'... vale só para
    aquele item; nos outros alvos, vale enquanto ele estiver em uso.
    """
    with _mudanca(conexao, personagem_id):
        return inserir(conexao, "personagem_ajustes", {
            "personagem_id": personagem_id, "alvo_id": _id(conexao, "alvos", alvo, "codigo"),
            "personagem_item_id": item, "operacao": operacao, "valor": valor, "a_cada": a_cada, "motivo": motivo})


def _dono_do_ajuste(conexao, ajuste_id: int) -> int:
    achado = conexao.execute("SELECT personagem_id FROM personagem_ajustes WHERE id = ?", (ajuste_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe ajuste com id {ajuste_id}")
    return achado[0]


def ligar_ajuste(conexao: sqlite3.Connection, ajuste_id: int, ligado: bool = True) -> None:
    with _mudanca(conexao, _dono_do_ajuste(conexao, ajuste_id)):
        conexao.execute("UPDATE personagem_ajustes SET ativo = ? WHERE id = ?", (int(ligado), ajuste_id))


def tirar_ajuste(conexao: sqlite3.Connection, ajuste_id: int) -> None:
    with _mudanca(conexao, _dono_do_ajuste(conexao, ajuste_id)):
        conexao.execute("DELETE FROM personagem_ajustes WHERE id = ?", (ajuste_id,))


def aprender_ritual(conexao: sqlite3.Connection, personagem_id: int, ritual: str | int, pelo_poder: int | None = None, *,
                    elemento: str | None = None, no_nex: int | None = None, conta_no_limite: bool | None = None) -> int:
    """Um ritual escolhido. Devolve o id da linha.

    pelo_poder: a linha do poder que ensinou, como a de Escolhido pelo Outro Lado. Vazio quer
    dizer que veio do mestre ou da história. elemento: só para Amaldiçoar Arma.
    """
    ritual_id = _id(conexao, "rituais", ritual)
    achado = conexao.execute("SELECT nome, elemento FROM rituais WHERE id = ?", (ritual_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe ritual com id {ritual_id}")
    nome, do_ritual = achado
    if (do_ritual == "à escolha") != (elemento is not None):
        raise ValueError(f"{nome} {'pede o elemento' if elemento is None else f'já é de {do_ritual}'}")
    personagem = ler_personagem(conexao, personagem_id)
    da_exposicao, poder_id = False, None
    if pelo_poder is not None:
        poder = linhas(conexao, """SELECT pp.poder_id, p.tipo FROM personagem_poderes pp JOIN poderes p ON p.id = pp.poder_id
                                   WHERE pp.id = ? AND pp.personagem_id = ?""", pelo_poder, personagem_id)
        if not poder:
            raise ValueError(f"este personagem não tem o poder de linha {pelo_poder}")
        da_exposicao, poder_id = poder[0]["tipo"] in PELA_EXPOSICAO, poder[0]["poder_id"]
    if no_nex is None:
        no_nex = personagem["nex_do_degrau" if da_exposicao else "nex_da_classe"]
    if conta_no_limite is None:
        conta_no_limite = poder_id in CONTAM_NO_LIMITE and (poder_id, personagem["classe_id"]) != (INICIADO, OCULTISTA)
    return inserir(conexao, "personagem_rituais", {
        "personagem_id": personagem_id, "ritual_id": ritual_id, "elemento": elemento, "personagem_poder_id": pelo_poder,
        "no_nex": no_nex, "conta_no_limite": int(conta_no_limite)})


def esquecer_ritual(conexao: sqlite3.Connection, personagem_ritual_id: int) -> None:
    """Tira um ritual conhecido, para trocar por outro."""
    if not conexao.execute("DELETE FROM personagem_rituais WHERE id = ?", (personagem_ritual_id,)).rowcount:
        raise ValueError(f"não existe a linha {personagem_ritual_id} em personagem_rituais")


def ativar_ritual(conexao: sqlite3.Connection, personagem_id: int, ritual: str | int, forma: str = "básica",
                  opcao: str | None = None, *, item: int | None = None, elemento: str | None = None, modificacoes=()) -> int:
    """Põe o personagem sob o efeito de um ritual, conjurado por ele ou por outro. Devolve o id.

    item: a linha da arma ou do item que recebe o ritual, como em Arma Atroz. elemento: o de
    Amaldiçoar Arma; vazio, é o que ele aprendeu. modificacoes: as que o item ganha enquanto o
    ritual durar, como em Amaldiçoar Tecnologia. Uma que pede escolha vai como ("Aprimorado", "Luta").

    O mesmo ritual não se soma a si mesmo: outra forma dele troca a que estava ativa. Em outro
    item, fica ativo nos dois. Não gasta PE: para isso, use mudar_atual.
    """
    ritual_id = _id(conexao, "rituais", ritual)
    opcoes = [o for (o,) in conexao.execute("""
        SELECT DISTINCT opcao FROM ritual_efeitos WHERE ritual_id = ?1 AND forma = ?2 AND opcao IS NOT NULL
        UNION SELECT opcao FROM ritual_rolagens WHERE ritual_id = ?1 AND forma = ?2 AND opcao IS NOT NULL""",
        (ritual_id, forma))]
    if opcao is None and len(opcoes) > 1 or opcao is not None and opcao not in opcoes:
        raise ValueError(f"este ritual pede uma opção: {', '.join(opcoes)}" if opcoes else "este ritual não tem opções")
    if item is not None and _item(conexao, item)["personagem_id"] != personagem_id:
        raise ValueError(f"o item de linha {item} é de outro personagem")
    if modificacoes and item is None:
        raise ValueError("diga em qual item as modificações entram")
    pede_elemento = conexao.execute("SELECT elemento = 'à escolha' FROM rituais WHERE id = ?", (ritual_id,)).fetchone()
    if elemento and not (pede_elemento and pede_elemento[0]):
        raise ValueError("este ritual já tem elemento")
    if pede_elemento and pede_elemento[0] and elemento is None:
        aprendidos = [r["elemento"] for r in calcular(conexao, personagem_id)["rituais"] if r["ritual_id"] == ritual_id and r["elemento"]]
        elemento = aprendidos[0] if len(aprendidos) == 1 else None
    with _mudanca(conexao, personagem_id):
        conexao.execute("""DELETE FROM personagem_rituais_ativos WHERE personagem_id = ? AND ritual_id = ? AND opcao IS ?
                           AND (personagem_item_id IS NULL OR personagem_item_id = ?)""", (personagem_id, ritual_id, opcao, item))
        ativo = inserir(conexao, "personagem_rituais_ativos", {
            "personagem_id": personagem_id, "ritual_id": ritual_id, "forma": forma, "opcao": opcao, "personagem_item_id": item,
            "elemento": elemento})
        for modificacao in modificacoes:
            nome, escolha = (modificacao, None) if isinstance(modificacao, (str, int)) else modificacao
            _por_modificacao(conexao, item, nome, escolha, ativo)
    return ativo


def encerrar_ritual(conexao: sqlite3.Connection, ativo_id: int) -> None:
    achado = conexao.execute("SELECT personagem_id FROM personagem_rituais_ativos WHERE id = ?", (ativo_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe ritual ativo com id {ativo_id}")
    with _mudanca(conexao, achado[0]):
        conexao.execute("DELETE FROM personagem_rituais_ativos WHERE id = ?", (ativo_id,))


# Itens. A linha é o id em personagem_itens, que pegar_item() devolve.
def _coluna_da_escolha(escolhe: str) -> str:
    return {"perícia": "pericia_id", "ritual": "ritual_id", "poder": "poder_id"}.get(escolhe, escolhe)


def _escolha(conexao, escolhe: str | None, valor, nome: str) -> dict:
    """Confere o que foi escolhido para um item ou modificação. Vazio pode: fica para escolher depois."""
    if valor is None:
        return {}
    if escolhe is None:
        raise ValueError(f"{nome} não pede nenhuma escolha")
    if escolhe in ("perícia", "ritual"):
        valor = _id(conexao, {"perícia": "pericias", "ritual": "rituais"}[escolhe], valor)
    elif escolhe == "poder" and isinstance(valor, str):
        valor = _id(conexao, "poderes", valor)
    return {_coluna_da_escolha(escolhe): valor}


def _item(conexao, linha: int) -> dict:
    achado = linhas(conexao, "SELECT personagem_id FROM personagem_itens WHERE id = ?", linha)
    if not achado:
        raise ValueError(f"não existe a linha {linha} em personagem_itens")
    return next(item for item in ler_itens(conexao, achado[0]["personagem_id"]) if item["id"] == linha)


def _cheio(item: dict) -> int | None:
    """Com quantas cargas um item destes começa."""
    if item["municao"]:
        return item["municao"]["dura"]
    return None if item["guarda"] is None else item["guarda_ate"] if item["comeca_cheio"] else 0


def pegar_item(conexao: sqlite3.Connection, personagem_id: int, item: str | int, quantidade: int = 1, *, escolha=None,
               apelido: str | None = None, conta_no_limite: bool = True, em_uso: bool = False) -> int:
    """Põe um item com o personagem. Devolve a linha dele.

    escolha: a perícia, o elemento, o ritual, o poder ou o ser, nos itens que pedem.
    conta_no_limite: falso para o que não gasta a patente, como um achado ou um item dado pelo mestre.
    """
    item_id = _id(conexao, "itens", item)
    achado = conexao.execute("SELECT nome, escolhe FROM itens WHERE id = ?", (item_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe item com id {item_id}")
    if conexao.execute("SELECT 1 FROM poder_itens WHERE item_id = ?", (item_id,)).fetchone():
        raise ValueError(f"{achado[0]} entra sozinha com o poder que a dá")
    linha = {"personagem_id": personagem_id, "item_id": item_id, "quantidade": quantidade, "apelido": apelido,
             "em_uso": int(em_uso), "conta_no_limite": int(conta_no_limite)} | _escolha(conexao, achado[1], escolha, achado[0])
    with _mudanca(conexao, personagem_id):
        novo = inserir(conexao, "personagem_itens", linha)
        conexao.execute("UPDATE personagem_itens SET cargas = ? WHERE id = ?", (_cheio(_item(conexao, novo)), novo))
    return novo


def largar_item(conexao: sqlite3.Connection, linha: int, quantidade: int | None = None) -> None:
    """Tira o item, ou só parte da quantidade."""
    item = _item(conexao, linha)
    if conexao.execute("SELECT 1 FROM poder_itens WHERE item_id = ?", (item["item_id"],)).fetchone():
        raise ValueError(f"{item['nome']} vem de um poder e sai junto com ele. Para desfazer, guarde o item")
    with _mudanca(conexao, item["personagem_id"]):
        if quantidade is None or quantidade == item["quantidade"]:
            conexao.execute("DELETE FROM personagem_itens WHERE id = ?", (linha,))
        elif 0 < quantidade < item["quantidade"]:
            conexao.execute("UPDATE personagem_itens SET quantidade = quantidade - ? WHERE id = ?", (quantidade, linha))
        else:
            raise ValueError(f"ele tem {item['quantidade']} de {item['nome']}")


def mudar_item(conexao: sqlite3.Connection, linha: int, *, escolha=None, **campos) -> None:
    """Troca a escolha, o apelido, a quantidade, conta_no_limite, em_uso ou as cargas."""
    if errados := set(campos) - {"apelido", "quantidade", "conta_no_limite", "em_uso", "cargas"}:
        raise ValueError(f"não dá para mudar {', '.join(sorted(errados))} por aqui")
    item = _item(conexao, linha)
    campos |= _escolha(conexao, item["escolhe"], escolha, item["nome_do_item"])
    campos |= {campo: int(campos[campo]) for campo in ("conta_no_limite", "em_uso") if campo in campos}
    if campos:
        with _mudanca(conexao, item["personagem_id"]):
            conexao.execute(f"UPDATE personagem_itens SET {', '.join(f'{campo} = :{campo}' for campo in campos)} WHERE id = :id",
                            campos | {"id": linha})


def usar_item(conexao: sqlite3.Connection, linha: int) -> None:
    """Empunha, veste ou carrega na arma. Uma munição nova tira de uso a que servia nas mesmas armas."""
    item = _item(conexao, linha)
    with _mudanca(conexao, item["personagem_id"]):
        if item["municao"]:
            tipos = [{"municao": m} for m in ("balas curtas", "balas longas") if item["municao"]["municao"] in (m, "qualquer bala")]
            tipos = tipos or [{"municao": item["municao"]["municao"]}]
            for outra in ler_itens(conexao, item["personagem_id"]):
                if outra["municao"] and any(serve_na_arma(outra["municao"], arma) for arma in tipos):
                    conexao.execute("UPDATE personagem_itens SET em_uso = 0 WHERE id = ?", (outra["id"],))
        conexao.execute("UPDATE personagem_itens SET em_uso = 1 WHERE id = ?", (linha,))


def guardar_item(conexao: sqlite3.Connection, linha: int) -> None:
    mudar_item(conexao, linha, em_uso=False)


def _por_modificacao(conexao, linha: int, modificacao: str | int, escolha, ritual_ativo: int | None = None) -> int:
    modificacao_id = _id(conexao, "modificacoes", modificacao)
    achado = conexao.execute("SELECT nome, escolhe FROM modificacoes WHERE id = ?", (modificacao_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe modificação com id {modificacao_id}")
    escolhida = _escolha(conexao, achado[1], escolha, achado[0])
    if conexao.execute("""SELECT 1 FROM personagem_item_modificacoes
                          WHERE personagem_item_id = ? AND modificacao_id = ? AND pericia_id IS ?""",
                       (linha, modificacao_id, escolhida.get("pericia_id"))).fetchone():
        raise ValueError(f"o item já tem {achado[0]}, e modificações iguais não se somam")
    return inserir(conexao, "personagem_item_modificacoes", {
        "personagem_item_id": linha, "modificacao_id": modificacao_id, "personagem_ritual_ativo_id": ritual_ativo} | escolhida)


def modificar_item(conexao: sqlite3.Connection, linha: int, modificacao: str | int, escolha=None) -> int:
    """Aplica uma modificação ou maldição. Devolve o id, usado em tirar_modificacao(). O que não cabe vira aviso."""
    with _mudanca(conexao, _item(conexao, linha)["personagem_id"]):
        return _por_modificacao(conexao, linha, modificacao, escolha)


def tirar_modificacao(conexao: sqlite3.Connection, personagem_item_modificacao_id: int) -> None:
    achado = conexao.execute("""SELECT pi.personagem_id FROM personagem_item_modificacoes m
                                JOIN personagem_itens pi ON pi.id = m.personagem_item_id WHERE m.id = ?""",
                             (personagem_item_modificacao_id,)).fetchone()
    if not achado:
        raise ValueError(f"não existe a linha {personagem_item_modificacao_id} em personagem_item_modificacoes")
    with _mudanca(conexao, achado[0]):
        conexao.execute("DELETE FROM personagem_item_modificacoes WHERE id = ?", (personagem_item_modificacao_id,))


def gastar_item(conexao: sqlite3.Connection, linha: int, quanto: int = 1) -> str:
    """Gasta cargas ou unidades. Um pacote de munição vazio é descartado e o próximo é aberto. Diz o que sobrou."""
    item = _item(conexao, linha)
    if quanto < 1:
        raise ValueError("gaste pelo menos 1")
    quantidade, cargas = item["quantidade"], item["cargas"]
    if item["municao"]:
        dura = item["municao"]["dura"]
        resto = (quantidade - 1) * dura + (cargas if cargas is not None else dura) - quanto
        quantidade, cargas = -(-resto // dura), (resto - 1) % dura + 1
    elif cargas is not None:
        resto = cargas = cargas - quanto
    else:
        resto = quantidade = quantidade - quanto
    if resto < 0:
        raise ValueError(f"não sobra tanto em {item['nome']}")
    with _mudanca(conexao, item["personagem_id"]):
        if quantidade == 0:
            conexao.execute("DELETE FROM personagem_itens WHERE id = ?", (linha,))
        else:
            conexao.execute("UPDATE personagem_itens SET quantidade = ?, cargas = ? WHERE id = ?", (quantidade, cargas, linha))
    if quantidade == 0:
        return f"{item['nome']} acabou"
    return f"{item['nome']}: {quantidade}" + (f", com {cargas} no atual" if cargas is not None else "")


def recarregar_item(conexao: sqlite3.Connection, linha: int, quanto: int | None = None) -> int:
    """Enche o item, ou põe só um tanto. Não passa do que cabe. Devolve com quanto ficou."""
    item = _item(conexao, linha)
    ate = item["municao"]["dura"] if item["municao"] else item["guarda_ate"]
    if ate is None:
        raise ValueError(f"{item['nome']} não guarda cargas")
    novo = ate if quanto is None else max(0, min((item["cargas"] or 0) + quanto, ate))
    conexao.execute("UPDATE personagem_itens SET cargas = ? WHERE id = ?", (novo, linha))
    return novo
