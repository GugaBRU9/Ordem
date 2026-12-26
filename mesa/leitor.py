"""Lê o texto copiado de um suplemento e preenche os formulários. Nada é gravado aqui.

Cada autor escreve de um jeito, então a leitura é um rascunho para o usuário conferir.
O que ela não entende continua na descrição: nenhum texto colado se perde.
"""

import re
import unicodedata

ELEMENTOS = ("Conhecimento", "Energia", "Morte", "Sangue", "Medo")
CLASSES = ("Combatente", "Especialista", "Ocultista")
SIGLAS = {"agi": "AGI", "agilidade": "AGI", "for": "FOR", "forca": "FOR", "int": "INT", "intelecto": "INT", "pre": "PRE",
          "presenca": "PRE", "vig": "VIG", "vigor": "VIG"}
MINUSCULAS = {"a", "o", "as", "os", "e", "de", "da", "do", "das", "dos", "em", "na", "no", "nas", "nos", "com", "sem", "por", "para", "ao", "à"}
# Rótulos de dentro de um texto, que não são o nome de uma coisa nova.
ROTULOS = re.compile(r"(execu[çc][ãa]o|alcance|alvos?|[áa]rea|efeito|dura[çc][ãa]o|resist[êe]ncia|afinidade|requer|requisitos?|pr[ée].?requisitos?"
                     r"|especial|discente|verdadeir[oa]|per[íi]cias( treinadas)?|obs|nota|exemplo|nex|dano|cr[íi]tico|categoria|espa[çc]os?)\b", re.I)
FRASE = re.compile(r"\b(voc[êe]|pode|podem|recebe|recebem|ganha|causa|sofre|deve|fica|gasta|gastar)\b", re.I)
PRE_REQUISITO = re.compile(r"(?:Pr[ée].?requisitos?|Requer|Requisitos?)\s*:\s*", re.I)


def _chave(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"\W+", " ", sem_acento.lower()).strip()


def limpar(texto: str) -> list[str]:
    """As linhas com texto, sem marcação de Markdown. As células de uma tabela ficam separadas por tabulação."""
    saida = []
    for linha in texto.replace("&#10;", " ").replace("\xa0", " ").split("\n"):
        linha = re.sub(r"\\([^\w\s])", r"\1", linha)
        if re.fullmatch(r"[\s|:*_-]*", linha):
            continue
        if linha.lstrip().startswith("|"):
            linha = "\t".join(c.strip() for c in linha.strip().strip("|").split("|"))
        linha = re.sub(r"\*+|^\s*#+\s*", "", linha)
        linha = re.sub(r"^\s*(?:[•●▪◦»‣-]|\d(?=\s+[^\W\d_a-zà-ý]))\s*", "", linha)  # o marcador da lista
        celulas = [re.sub(r" +", " ", c).strip() for c in linha.split("\t")]
        while celulas and not celulas[-1]:
            celulas.pop()
        if celulas:
            saida.append("\t".join(celulas).strip(" "))
    return saida


def _nome(texto: str) -> str:
    texto = texto.strip(" .:-–“”\"\t")
    if texto.isupper():
        palavras = texto.lower().split()
        texto = " ".join(x if n and x in MINUSCULAS else x[:1].upper() + x[1:] for n, x in enumerate(palavras))
    return texto


def _so_o_nome(linha: str) -> bool:
    """Uma linha que é só um título."""
    return (len(linha) <= 60 and "\t" not in linha and linha[-1] not in ".,;:!?" and linha.lstrip("“\"")[:1].isupper()
            and not ROTULOS.match(linha) and not FRASE.search(linha))


def _nome_e_texto(linha: str) -> tuple[str, str] | None:
    """'Nome: texto', 'Nome. Texto' ou 'Nome - Texto'."""
    achado = re.match(r"([“\"]?[^\W\d_a-z][^:.\t]{1,59}?[”\"]?)(?:\s*:|\.(?=\s+[^\W\d_a-z])|\s+[-–—](?=\s+[^\W\d_a-z]))\s*(\S.*)", linha)
    if not achado:
        return None
    nome, texto = achado.groups()
    if ROTULOS.match(nome) or FRASE.search(nome) or len(nome.split()) > 8:
        return None
    # 'Estilo de Luta: Boxe: texto' é um nome só.
    if seguinte := re.match(r"([^\W\d_a-z][\w-]*(?: [\w-]+){0,2}):\s+(?=\S)", texto):
        if not ROTULOS.match(seguinte[1]):
            nome, texto = f"{nome}: {seguinte[1]}", texto[seguinte.end():]
    return _nome(nome), texto


def _juntar(linhas: list[str]) -> str:
    """Emenda as linhas que o PDF quebrou no meio da frase."""
    texto = ""
    for linha in linhas:
        texto += ("" if not texto else "\n" if texto[-1] in ".!?:”" else " ") + linha.replace("\t", " ").strip()
    return texto


def _cabecalho(linha: str) -> tuple[str, str] | None:
    """Um título que vale para tudo o que vem depois, como 'ENERGIA' ou 'PODERES DE COMBATENTE'."""
    chave = _chave(linha)
    for campo, nomes in (("elemento", ELEMENTOS), ("classe", CLASSES)):
        for nome in nomes:
            if re.fullmatch(rf"((poderes|rituais|trilhas|maldicoes|itens|objetos)( amaldicoados| paranormais)? (de|do|da) )?{_chave(nome)}s?", chave):
                return campo, nome
    return None


def requisitos(texto: str, listas: dict) -> list[dict]:
    """O que dá para conferir de 'Requer: AGI 2, treinado em Luta e NEX 50%'. O resto fica só no texto."""
    poderes = {_chave(nome): id_ for id_, nome in listas["poderes"]}
    pericias = {_chave(nome): nome for nome in listas["pericias"]}
    saida = []
    for parte in re.split(r",|;| e |\.", texto):
        chave = _chave(parte)
        if achado := re.fullmatch(r"(\w+) (\d)", chave):
            if achado[1] in SIGLAS:
                saida.append({"o_que": "atributo", "atributo": SIGLAS[achado[1]], "valor": int(achado[2])})
        elif achado := re.fullmatch(r"nex (\d+)", chave):
            saida.append({"o_que": "nex", "valor": int(achado[1])})
        elif chave in poderes:
            saida.append({"o_que": "poder", "poder": poderes[chave]})
        elif nome := pericias.get(re.sub(r"\b(ser |estar )?treinad[oa]( em)?\b", "", chave).strip()):
            saida.append({"o_que": "pericia", "pericia": nome})
    return saida


def _soltos(tipo: str, linhas: list[str], listas: dict) -> list[dict]:
    """Uma lista de 'Nome: texto', ou de nomes com o texto embaixo."""
    achados, por_nome, atual, contexto = [], {}, None, {}

    def abrir(nome, texto=""):
        nonlocal atual
        if _chave(nome) in por_nome:  # a tabela traz os números, e o texto vem depois
            atual = por_nome[_chave(nome)]
        else:
            atual = {"nome": nome, "linhas": []} | contexto
            achados.append(atual)
            por_nome[_chave(nome)] = atual
        if texto:
            atual["linhas"].append(texto)

    for linha in linhas:
        # O pré-requisito fica com a coisa de cima. No PDF, a próxima às vezes vem colada nele.
        if atual and re.match(PRE_REQUISITO, linha) and (colada := re.match(r"(.+?\.)\s+(.+)", linha)) and _nome_e_texto(colada[2]):
            atual["linhas"].append(colada[1])
            linha = colada[2]
        celulas = linha.split("\t")
        if _chave(celulas[0]) == "nome" and len(celulas) > 1:
            continue  # o topo da tabela
        if cabecalho := _cabecalho(linha):
            contexto = contexto | dict([cabecalho])
            atual = None
        elif tipo == "item" and len(celulas) >= 3 and re.fullmatch(r"[0-4]|I{1,3}|IV", celulas[1]) and re.fullmatch(r"\d+([.,]\d+)?", celulas[2]):
            abrir(_nome(celulas[0]))
            atual |= {"categoria": {"I": "1", "II": "2", "III": "3", "IV": "4"}.get(celulas[1], celulas[1]), "espacos": celulas[2]}
            atual["linhas"] += [", ".join(c for c in celulas[3:] if c) + "."] * any(celulas[3:])
            atual = None
        elif len(celulas) == 2 and _so_o_nome(celulas[0]):
            abrir(_nome(celulas[0]), celulas[1])
        elif par := _nome_e_texto(linha):
            abrir(*par)
        elif _so_o_nome(linha):
            abrir(_nome(linha))
        elif atual:
            atual["linhas"].append(linha)
    saida = []
    for a in achados:
        texto = _juntar(a.pop("linhas"))
        if not texto and "categoria" not in a:
            continue  # um título de seção
        classe = a.pop("classe", None)
        if tipo == "poder":
            if partes := re.split(r"\s*Afinidade\s*:\s*", texto, maxsplit=1)[1:]:
                texto, a["afinidade"] = re.split(r"\s*Afinidade\s*:\s*", texto, maxsplit=1)[0], partes[0]
            if achado := PRE_REQUISITO.search(texto):
                a["requisitos"] = requisitos(texto[achado.end():].split("\n")[0], listas)
            if classe:
                a["classes"] = [classe]
        elif "elemento" in a and tipo not in ("item", "modificacao"):
            a.pop("elemento")
        saida.append(a | {"descricao": texto or "Sem descrição."})
    return saida


PERICIAS = re.compile(r"Per[íi]cias(?: treinadas)?\s*[:.]\s*", re.I)


def _titulo_de_origem(linha: str) -> bool:
    return bool(re.match(r"origem\s*:", linha, re.I)) or _so_o_nome(linha)


def _origens(linhas: list[str], listas: dict) -> list[dict]:
    inicios = [n for n, linha in enumerate(linhas) if PERICIAS.match(linha)]
    saida, comeco = [], 0
    for vez, n in enumerate(inicios):
        # O nome é a última linha só com um título antes das perícias.
        titulo = next((x for x in range(n - 1, comeco - 1, -1) if _titulo_de_origem(linhas[x])), comeco)
        fim = len(linhas)
        if vez + 1 < len(inicios):
            seguinte = inicios[vez + 1]
            fim = next((x for x in range(seguinte - 1, n, -1) if _titulo_de_origem(linhas[x])), seguinte)
        treinadas, _, resto = PERICIAS.sub("", linhas[n]).partition(".")
        chave = f" {_chave(treinadas)} "
        origem = {"nome": _nome(re.sub(r"^origem\s*:", "", linhas[titulo], flags=re.I)), "descricao": _juntar(linhas[titulo + 1:n]) or "Sem descrição.",
                  "pericias": [nome for nome in listas["pericias"] if f" {_chave(nome)} " in chave]}
        if re.search(r"escolha|escolher|outra", chave):
            origem |= {"escolher": "2" if re.search(r"\bduas\b|\b2\b", chave) else "1", "regra": treinadas.strip()}
            if re.search(r"\bou\b|entre", chave):
                origem["pericias"] = []
        corpo = [resto.strip()] * bool(resto.strip()) + linhas[n + 1:fim]
        poder = {}
        if corpo:
            # Aqui sempre vem um nome, então ele pode ser qualquer coisa antes dos dois pontos: '2000° Fahrenheit: …'
            ate_os_dois_pontos = re.fullmatch(r"([^:.]{2,60}):\s+(.+)", corpo[0])
            nome, texto = (_nome_e_texto(corpo[0]) or ate_os_dois_pontos and (_nome(ate_os_dois_pontos[1]), ate_os_dois_pontos[2])
                           or ((_nome(corpo[0]), "") if _so_o_nome(corpo[0]) else (origem["nome"], corpo[0])))
            poder = {"nome": nome, "descricao": _juntar([texto] * bool(texto) + corpo[1:])}
        saida.append(origem | {"poder": [poder]})
        comeco = fim
    return saida


NEX = re.compile(r"NEX\s*(\d+)\s*%\s*[-–—.:]*\s*(.*)", re.I)


def _titulo(linha: str) -> bool:
    """O nome da trilha, e não a linha que diz a classe."""
    return _so_o_nome(linha) and not _cabecalho(linha) and _chave(linha) != "geral"


def _trilhas(linhas: list[str], listas: dict) -> list[dict]:
    saida, trilha, antes, classe = [], None, [], None
    # No PDF, os poderes às vezes vêm emendados em um parágrafo só.
    linhas = [parte for linha in linhas for parte in re.split(r"(?<=[.!?”)])\s+(?=NEX (?:10|40|65|99)%\s*[-–.:]?\s*[^\W\d_a-z])", linha)]
    for linha in linhas:
        achado = NEX.match(linha)
        if achado and achado[1] in ("10", "40", "65", "99"):
            if trilha is None or achado[1] == "10":
                # Antes do primeiro poder vêm o nome, a classe e o texto da trilha.
                if trilha:
                    corte = next((n for n in range(len(antes) - 1, -1, -1) if _titulo(antes[n])), None)
                    trilha["poderes"][-1]["linhas"] += antes[:corte]
                    antes = [] if corte is None else antes[corte:]
                titulos = [x for x in antes if _titulo(x)]
                for x in antes:
                    if (c := _cabecalho(x)) and c[0] == "classe":
                        classe = c[1]
                    elif _chave(x) == "geral":
                        classe = ""
                nome = titulos[-1] if titulos else ""
                texto = [x for x in antes[antes.index(nome) + 1:] if not _cabecalho(x) and _chave(x) != "geral"] if nome else antes
                trilha = {"nome": _nome(nome), "descricao": _juntar(texto) or "Sem descrição.", "poderes": []}
                if classe is not None:
                    trilha["classe"] = classe
                saida.append(trilha)
            elif antes:
                trilha["poderes"][-1]["linhas"] += antes
            antes = []
            nome, texto = _nome_e_texto(achado[2]) or (_nome(achado[2]), "")
            trilha["poderes"].append({"nex": achado[1], "nome": nome, "linhas": [texto] * bool(texto)})
        else:
            antes.append(linha)
    if trilha:
        trilha["poderes"][-1]["linhas"] += antes
    for trilha in saida:
        for poder in trilha["poderes"]:
            poder["descricao"] = _juntar(poder.pop("linhas"))
    return saida


ELEMENTO_E_CIRCULO = re.compile(rf"\s*({'|'.join(ELEMENTOS)})((?:\s*[/,e]+\s*(?:{'|'.join(ELEMENTOS)}))*)\s*(\d)\s*[ºo°]?\s*", re.I)
CAMPO_DO_RITUAL = re.compile(r"(Execu[çc][ãa]o|Alcance|Alvos?|[ÁA]rea|Efeito|Dura[çc][ãa]o|Resist[êe]ncia)\s*:\s*", re.I)
FORMA = re.compile(r"(Discente|Verdadeir[oa])\s*\(\s*\+?\s*(\d+)\s*PE\s*\)\s*[:.]?\s*", re.I)
CONHECIDOS = {
    "execucao": ["livre", "reação", "movimento", "padrão", "completa", "1 minuto", "10 minutos", "1 dia"],
    "alcance": ["pessoal", "toque", "1,5m", "curto", "médio", "longo", "extremo", "ilimitado"],
    "duracao": ["instantânea", "cena", "sustentada", "1 hora", "1 dia", "permanente"],
    "se_resistir": ["anula", "parcial", "reduz à metade", "desacredita"],
}


def _escolher(campo: str, texto: str) -> str | None:
    """O valor da lista que é o texto inteiro. 'Curto (9m)' também é curto."""
    chave = _chave(re.sub(r"\(.*?\)", "", texto))
    chave = {"sustentado": "sustentada", "instantaneo": "instantanea"}.get(chave, chave)
    return next((v for v in CONHECIDOS[campo] if _chave(v) == chave or campo == "se_resistir" and _chave(v) in chave), None)


def _valor_e_sobra(texto: str) -> tuple[str, str]:
    """No PDF, a descrição às vezes começa na mesma linha da duração."""
    texto, _, ao_lado = texto.partition("\t")
    achado = re.match(r"(.{3,60}?[^,\s])\.?\s+((?:Você|O|A|Os|As|Ao|Este|Esta|Esse|Essa|Seu|Sua|Um|Uma|Quando|Com)\s.{20,})", texto)
    valor, sobra = achado.groups() if achado else (texto, "")
    return valor.strip(" ."), " ".join(x for x in (sobra, ao_lado.strip()) if x)


def _ritual(linhas: list[str], nome: str) -> dict:
    ritual, notas, texto = {"nome": _nome(nome), "onde": "alvo"}, [], []
    # 'Duração: cena. Resistência: Vontade anula' vem às vezes na mesma linha.
    linhas = [parte for linha in linhas for parte in (
        re.split(r"(?<=[.\w])\s*(?=Resist[êe]ncia\s*:)", linha) if re.match(r"Dura[çc][ãa]o", linha, re.I) else [linha])]
    for linha in linhas:
        if (achado := ELEMENTO_E_CIRCULO.match(linha.split("\t")[0])) and "circulo" not in ritual:
            ritual |= {"elemento": achado[1].capitalize(), "circulo": achado[3]}
            if achado[2]:
                notas.append(f"Elementos: {achado[0].rsplit(maxsplit=1)[0].strip().title()}.")
            continue
        achado = CAMPO_DO_RITUAL.match(linha)
        if not achado or FORMA.match(linha):
            texto.append(linha)
            continue
        campo, (valor, sobra) = _chave(achado[1]), _valor_e_sobra(linha[achado.end():])
        texto += [sobra] * bool(sobra)
        if campo in ("alvo", "alvos", "area", "efeito"):
            ritual |= {"onde": "área" if campo == "area" else "efeito" if campo == "efeito" else "alvo", "em_que": valor}
        elif campo == "resistencia":
            teste = next((t for t in ("Fortitude", "Reflexos", "Vontade") if _chave(t) in _chave(valor)), None)
            como = _escolher("se_resistir", valor)
            if teste and como:
                ritual |= {"resistencia": teste, "se_resistir": como}
            else:
                notas.append(f"Resistência: {valor}.")
        elif campo == "duracao" and (rodadas := re.fullmatch(r"(\d+) rodadas?", valor, re.I)):
            ritual |= {"duracao": "rodadas", "rodadas": int(rodadas[1])}
        else:
            ritual[campo] = _escolher(campo, valor) or "especial"
            if ritual[campo] == "especial":
                notas.append(f"{achado[1].capitalize()}: {valor}.")
    ritual.setdefault("em_que", "veja o texto")
    partes = FORMA.split(_juntar(texto))
    ritual["descricao"] = "\n".join([*notas, partes[0].strip()]).strip() or "Sem descrição."
    for forma, pe, muda in zip(partes[1::3], partes[2::3], partes[3::3]):
        forma = "discente" if forma.lower() == "discente" else "verdadeira"
        ritual |= {forma: True, f"{forma}_pe": int(pe), f"{forma}_descricao": muda.strip()}
        if circulo := re.search(r"Requer (\d|segundo|terceiro|quarto)\S* c[íi]rculo", muda, re.I):
            ritual[f"{forma}_circulo"] = {"segundo": "2", "terceiro": "3", "quarto": "4"}.get(circulo[1].lower(), circulo[1])
        if re.search(r"Requer[^.]*afinidade", muda, re.I):
            ritual[f"{forma}_afinidade"] = True
    return ritual


def _rituais(linhas: list[str], listas: dict) -> list[dict]:
    marcos = []
    for n, linha in enumerate(linhas):
        if re.match(r"Execu[çc][ãa]o\s*:", linha, re.I):
            # Entre o nome e a execução fica a linha 'ENERGIA 3'.
            nome = n - 1
            while nome > 0 and ELEMENTO_E_CIRCULO.fullmatch(linhas[nome].split("\t")[0]):
                nome -= 1
            marcos.append(max(nome, 0))
    saida = []
    for a, b in zip(marcos, [*marcos[1:], len(linhas)]):
        nome, corpo = linhas[a].split("\t")[0], linhas[a + 1:b]
        if juntos := re.fullmatch(rf"(.+?)\s+({ELEMENTO_E_CIRCULO.pattern.strip()})", nome, re.I):  # 'NOME MORTE 1' na mesma linha
            nome, corpo = juntos[1], [juntos[2], *corpo]
        saida.append(_ritual(corpo, nome))
    return saida


def ler(tipo: str, texto: str, listas: dict) -> list[dict]:
    """Um formulário preenchido para cada coisa achada no texto. listas: as de formularios.opcoes()."""
    linhas = limpar(texto)
    if tipo in ("origem", "trilha", "ritual"):
        return {"origem": _origens, "trilha": _trilhas, "ritual": _rituais}[tipo](linhas, listas)
    return _soltos(tipo, linhas, listas)
