"""Os números de cada ataque: teste, dano, crítico e alcance, com cada conta aberta.

O que muda um ataque chega por um destes caminhos:
- sempre ligado: poderes, modificações, itens em uso e ajustes do mestre;
- um ritual ativo, na pessoa ou preso a uma arma;
- marcado naquele ataque: tudo o que se paga, se escolhe ou depende da situação.

Cada ataque traz em "opcoes" o que dá para marcar nele. Quem marca é ficha.atacar().
"""

import re

from contas import aplicar_ajustes, numero, sem_acumular, total
from inventario import (A_FAVORITA, MUDAM_O_ATAQUE, _efeito, de_ataque, e_este, municao_da, texto_da_consequencia)

ARTISTA_MARCIAL, ATIRAR_PARA_MATAR, ATAQUE_FURTIVO, ASSASSINAR = 2, 233, 234, 236
# Golpe Pesado e Ninja Urbano falam da arma. Um ataque desarmado só conta como arma com uma soqueira.
SO_COM_ARMA = (91, 119)
ALCANCES = (None, "curto", "médio", "longo", "extremo")
PROFICIENCIAS = {
    ("tática", "corpo a corpo"): ("prof_taticas_corpo",), ("tática", "disparo"): ("prof_taticas_disparo",),
    ("tática", "fogo"): ("prof_taticas_fogo",),
    # O livro não separa as de arremesso: quem sabe usar uma das outras duas também sabe usá-las.
    ("tática", "arremesso"): ("prof_taticas_corpo", "prof_taticas_disparo")}
DESARMADO = {"proficiencia": None, "empunhadura": "leve", "classe": "corpo a corpo", "dano": "1d3", "dano_duas_maos": None,
             "tipo_de_dano": "impacto", "margem": 20, "multiplicador": 2, "alcance": None, "municao": None, "agil": 0,
             "automatica": 0, "arremessavel": 0, "soma_forca": 1, "conta_como_fogo": 0}
CORONHADA = {"classe": "corpo a corpo", "tipo_de_dano": "impacto", "margem": 20, "multiplicador": 2, "alcance": None,
             "municao": None, "agil": 0, "automatica": 0, "soma_forca": 1, "dano_duas_maos": None}
CONDICOES = ("arma_corpo_a_corpo", "arma_de_fogo", "arma_de_disparo", "arma_de_balas_longas", "arma_escolhida", "arma_favorita",
             "desarmado")
PERICIAS_DE_ATAQUE = {"pericia_luta": "Luta", "pericia_pontaria": "Pontaria"}

# Textos que têm um sentido certo, em qualquer poder, item ou ritual, do livro ou da mesa.
# As situações dos rituais que dá para saber pela arma.
SITUACOES = {"corpo a corpo": lambda arma, desarmado: arma["classe"] == "corpo a corpo",
             "em ataques desarmados": lambda arma, desarmado: desarmado}
COM_A_ARMA = ("com a arma do ritual", "cada ataque com a arma")  # o ritual fica preso a uma arma
EM_CORPO_A_CORPO = "cada ataque corpo a corpo seu"
SE_ACERTAR = "se o ataque acertar"  # um ritual conjurado junto com o ataque
DO_RITUAL = {"com a arma amaldiçoada pelo ritual": 3}  # só com este ritual ativo na arma
# Um item que atrapalha outro: a baioneta presa ao fuzil.
DE_OUTRA_ARMA = {"à distância com a arma de fogo":
                 lambda arma: arma["classe"] == "fogo" and arma["empunhadura"] == "duas mãos"}
CONTAGEM = ("para cada ", "por ")  # o valor é multiplicado: "para cada 10 de dano sofrido"
AO_ATACAR = ("ao atacar", "ao acertar", "no crítico")


def somar_dados(dados: str, quantos: int) -> str:
    """Mais dados do mesmo tipo: somar_dados('2d6', 1) é '3d6'."""
    numero_de_dados, faces = map(int, dados.split("d"))
    return f"{max(numero_de_dados + quantos, 1)}d{faces}"


def e_proficiente(arma: dict, item: dict | None, proficiencias: set, escolhidas: list[str]) -> bool:
    """proficiencias: os códigos que ele tem. escolhidas: os nomes das armas de Ferramenta de Trabalho."""
    if arma["proficiencia"] is None or any(e_este(nome, item) for nome in escolhidas):
        return True
    aceitas = {"simples": ("prof_armas_simples",), "pesada": ("prof_armas_pesadas",)}.get(
        arma["proficiencia"]) or PROFICIENCIAS[arma["proficiencia"], arma["classe"]]
    return bool(set(aceitas) & proficiencias) or (arma["municao"] == "balas longas" and "prof_balas_longas" in proficiencias)


def _condicao_vale(efeito: dict, arma: dict, item: dict | None, objeto: dict | None, favorita: str | None) -> bool:
    """objeto: o que conta como arma. É o próprio item ou, em um ataque desarmado, a soqueira."""
    if objeto is None and efeito["recebido"]["poder_id"] in SO_COM_ARMA:
        return False
    fogo = arma["classe"] == "fogo" or arma["conta_como_fogo"]
    return {None: True, "arma_corpo_a_corpo": arma["classe"] == "corpo a corpo", "arma_de_fogo": fogo,
            # Armas de fogo também são afetadas pelo que afeta armas de disparo.
            "arma_de_disparo": fogo or arma["classe"] == "disparo",
            "arma_de_balas_longas": arma["municao"] == "balas longas",
            "arma_escolhida": objeto is not None and e_este(efeito["recebido"]["escolhas"].get("arma"), objeto),
            "arma_favorita": objeto is not None and e_este(favorita, objeto), "desarmado": item is None,
            }.get(efeito["condicao"], False)


def _saiu(texto: str | None, resultado: int | None) -> bool:
    """Se o resultado do dado é este. O texto é como '1', 'par', '2 a 4' ou '1 ou 4'."""
    if texto is None or texto in ("par", "ímpar"):
        return texto is None or (texto == "par") == (resultado % 2 == 0)
    if " a " in texto:
        menor, maior = map(int, texto.split(" a "))
        return menor <= resultado <= maior
    return resultado in map(int, texto.split(" ou "))


def _acontece_sempre(habilidade: dict, consequencia: dict) -> bool:
    """O dano que entra em todo acerto, sem pagar, escolher nem testar."""
    h, c = habilidade, consequencia
    return bool(h["quando"] == "ao acertar" and c["o_que"] == "dano" and not c["igual_a"] and not c["situacao"] and not c["saiu"]
                and not (h["custo_pe"] or h["custo_varia"] or h["teste"] or h["exige"] or h["gasta"]))


def _e_arremesso(habilidade: dict) -> bool:
    """O que só vale ao arremessar a arma, como em Empuxo. Entra no modo 'arremessada'."""
    return habilidade["quando"] == "ao atacar" and habilidade["nome"] == "Arremessar"


def _dano_a_mais(motivo: str, dados: str | None, tipo: str, *, mais: int = 0, multiplica: int = 0, da_arma: bool = True) -> dict:
    return {"motivo": motivo, "dados": dados, "mais": mais, "tipo_de_dano": tipo, "multiplica": multiplica, "da_arma": da_arma}


def _dano_do_item(motivo: str, c: dict) -> dict:
    return _dano_a_mais(motivo, c["dados"], c["tipo_de_dano"], mais=(c["mais"] or 0) + (c["valor"] or 0),
                        multiplica=c["multiplica_no_critico"])


class Ataques:
    """Calcula os ataques a partir do que ficha.calcular() já tem pronto."""

    def __init__(self, *, itens, constantes, efeitos, usos, conjuracoes, rituais, poderes, ajustes, dos_rituais, atributos,
                 valor_de, teste, proficiencias, graus):
        """teste(perícia, atributo): os dados e o bônus de um teste. Sem atributo, usa o da ficha.

        usos: os dos poderes, com os efeitos que mudam um ataque. conjuracoes: os rituais que entram junto com um golpe.
        """
        self.itens, self.constantes, self.usos, self.conjuracoes = itens, constantes, usos, conjuracoes
        self.efeitos = [e for e in efeitos if not e["situacao"]]
        self.situacionais = [e for e in efeitos if e["situacao"]]
        self.rituais, self.ajustes, self.dos_rituais, self.atributos = rituais, ajustes, dos_rituais, atributos
        self.valor_de, self.teste, self.proficiencias, self.graus = valor_de, teste, proficiencias, graus
        self.usados = set()  # os efeitos de poderes que serviram em algum ataque
        self.favorita = next((p["escolhas"].get("arma") for p in poderes if p["poder_id"] == A_FAVORITA), None)
        self.escolhidas = [e["recebido"]["escolhas"].get("arma") for e in efeitos if e["codigo"] == "prof_arma_escolhida"]
        self.tidos = {p["poder_id"] for p in poderes}

    def todos(self) -> list[dict]:
        saida = []
        for item in [*(item for item in self.itens if item["arma"]), None]:
            ataque, *modos = [self._ataque(item=item, **modo) for modo in self._modos(item)]
            saida.append(ataque | {"nome": item["nome"] if item else "Desarmado", "modos": modos})
        return saida

    def um(self, item: dict | None, modo: str | None, marcas: dict) -> dict:
        """Um ataque com o que foi marcado nele. marcas: o nome da opção e a resposta, se ela pede uma."""
        modos = {m["nome"]: m for m in self._modos(item)}
        if modo not in modos:
            raise ValueError(f"esse ataque não tem o modo {modo!r}: {', '.join(filter(None, modos)) or 'só o normal'}")
        ataque = self._ataque(item=item, marcas=marcas, **modos[modo])
        return ataque | {"nome": (item["nome"] if item else "Desarmado") + (f", {modo}" if modo else "")}

    def _modos(self, item: dict | None) -> list[dict]:
        """As formas de atacar com a mesma arma. A primeira, sem nome, é a normal."""
        arma = item["arma"] if item else DESARMADO | {"agil": int(ARTISTA_MARCIAL in self.tidos)}
        fontes, modos = self._fontes(arma, item), [{"nome": None, "arma": arma}]
        if arma["dano_duas_maos"]:
            modos.append({"nome": "com as duas mãos", "arma": arma | {"dano": arma["dano_duas_maos"]}})
        if arma["automatica"] or self._concede("automatica", fontes):
            modos.append({"nome": "rajada", "arma": arma, "rajada": True})
        empuxo = next(((dono, h) for dono in fontes["donos"] for h in dono["habilidades"] if _e_arremesso(h)), None)
        if arma["arremessavel"] or empuxo:
            modos.append({"nome": "arremessada", "arremesso": empuxo,
                          "arma": arma | {"classe": "arremesso", "alcance": arma["alcance"] or "curto"}})
        if arma["classe"] == "fogo":
            modos.append({"nome": "coronhada", "da_arma": False,
                          "arma": arma | CORONHADA | {"dano": "1d6" if arma["empunhadura"] == "duas mãos" else "1d4"}})
        return modos

    def _fontes(self, arma: dict, item: dict | None, da_arma: bool = True) -> dict:
        """De onde vem o que muda este ataque sem marcar nada."""
        municao = municao_da(arma, self.itens) if item and da_arma else None
        donos = [item, municao] if item else [x for x in self.itens if x["em_uso"] and x["vale_no_desarmado"]]
        donos = [dono for dono in donos if dono] if da_arma else []
        ids, objeto = {dono["id"] for dono in donos}, item or next(iter(donos), None)
        return {
            "donos": donos, "ids": ids, "objeto": objeto, "municao": municao,
            # Um item que não é arma, como um amuleto, vale para todos os ataques.
            "itens": [e for e in self.constantes if e["item"]["id"] in ids or (e["item"]["valendo"] and not de_ataque(e["item"]))],
            "poderes": [e for e in self.efeitos if _condicao_vale(e, arma, item, objeto, self.favorita)],
            "ajustes": [a for lista in self.ajustes.values() for a in lista if a["personagem_item_id"] in (None, *ids)],
            "rituais": [e for lista in self.dos_rituais.values() for e in lista if e["personagem_item_id"] in (None, *ids)
                        and (not e["situacao"] or SITUACOES[e["situacao"]](arma, item is None))]}

    @staticmethod
    def _concede(codigo: str, fontes: dict) -> bool:
        """Se algo dá uma propriedade: automática, ágil, ou ignorar toda a resistência."""
        achados = [e for parte in ("itens", "poderes", "ajustes", "rituais") for e in fontes[parte]
                   if (e["codigo"], e["operacao"]) == (codigo, "conceder")]
        return bool(achados)

    # O que dá para marcar
    def _opcoes(self, arma: dict, item: dict | None, fontes: dict) -> list[dict]:
        """Tudo o que se paga, se escolhe ou depende da situação neste ataque.

        pede: 'dividir' (quanto do bônus vai para o ataque), 'vezes', 'sorteio' (o resultado do dado) ou nada.
        muda: se altera algum número. As outras só custam PE e lembram o que acontece.
        """
        opcoes = {}

        def opcao(*partes, **campos) -> dict:
            nome = ": ".join(dict.fromkeys(parte for parte in partes if parte))
            nova = opcoes.setdefault(nome, {
                "nome": nome, "partes": set(), "quando": None, "custo": 0, "por_vez": 0, "pede": None, "sorteio": None,
                "uma_vez_por": None, "poder_id": None, "muda": False, "efeitos": [], "itens": [], "danos": [], "textos": []})
            nova["partes"] |= {parte.casefold() for parte in partes if parte}
            nova["custo"] += campos.pop("custo", 0)
            nova.update({campo: valor for campo, valor in campos.items() if valor})
            return nova

        def dos_poderes(nova, efeitos):
            nova["efeitos"] += efeitos
            nova["muda"] |= bool(efeitos)
            if any(e["codigo"] == "ataque_ou_dano" for e in efeitos):
                nova["pede"] = "dividir"
            self.usados.update(e["id"] for e in efeitos)

        pericia = "pericia_luta" if arma["classe"] == "corpo a corpo" else "pericia_pontaria"
        for uso in self.usos:
            valem = [e for e in uso["efeitos"] if _condicao_vale(e, arma, item, fontes["objeto"], self.favorita)]
            if valem or not uso["efeitos"]:
                nova = opcao(uso["poder"], uso["nome"], custo=uso["custo_pe"] or 0, por_vez=uso["custo_pe_adicional"],
                             pede="vezes" if uso["custo_pe_adicional"] else None, uma_vez_por=uso["uma_vez_por"],
                             poder_id=uso["poder_id"], muda=uso["poder_id"] == ASSASSINAR,
                             quando=next((e["situacao"] for e in valem if e["situacao"]), None))
                nova["textos"] += [f"custa também {uso[campo]} {nome}" for campo, nome in (("custo_pv", "PV"), ("custo_san", "de Sanidade"))
                                   if uso[campo]]
                dos_poderes(nova, valem)
        for e in self.situacionais:
            if (e["codigo"] in PERICIAS_DE_ATAQUE and e["codigo"] != pericia) or not _condicao_vale(
                    e, arma, item, fontes["objeto"], self.favorita):
                continue
            if e["situacao"] in DO_RITUAL and not any(
                    r["ritual_id"] == DO_RITUAL[e["situacao"]] and r["personagem_item_id"] in fontes["ids"] for r in self.rituais):
                continue
            dos_poderes(opcao(e["motivo"], e["situacao"], quando=e["situacao"],
                              pede="vezes" if e["situacao"].startswith(CONTAGEM) else None), [e])
        for ajuste in fontes["ajustes"]:
            if ajuste["codigo"] == "ataque_ou_dano":
                dos_poderes(opcao(ajuste["motivo"]), [ajuste | {
                    "id": None, "valor_fixo": ajuste["valor"], "mais_atributo": None, "mais_dados": None}])
        for dono in fontes["donos"] + [x for x in self.itens if x["valendo"] and not de_ataque(x)]:
            for habilidade in dono["habilidades"]:
                self._opcoes_do_item(opcao, dono, habilidade)
        for outro in self.itens:
            for h in outro["habilidades"] if outro["id"] not in fontes["ids"] else []:
                for c in h["consequencias"]:
                    if c["situacao"] in DE_OUTRA_ARMA and DE_OUTRA_ARMA[c["situacao"]](arma):
                        nova = opcao(outro["nome"], h["nome"], muda=True)
                        nova["itens"].append(self._do_item(outro, h, c))
        for ritual in self.conjuracoes if arma["classe"] == "corpo a corpo" else []:
            nova = opcao(ritual["nome"], ritual["forma"], custo=ritual["custo"], muda=True)
            nova["danos"] += [_dano_a_mais(ritual["nome"], r["dados"], r["tipo_de_dano"], mais=r["mais"], da_arma=False)
                              for r in ritual["rolagens"]]
            nova["textos"].append(ritual["descricao"])
        return list(opcoes.values())

    @staticmethod
    def _do_item(dono: dict, habilidade: dict, c: dict) -> dict:
        return _efeito(dono, habilidade["modificacao"], c["codigo"], c["operacao"], c["valor"]) | {
            "dados": c["dados"], "tipo_de_dano": c["tipo_de_dano"], "saiu": c["saiu"]}

    def _opcoes_do_item(self, opcao, dono: dict, h: dict) -> None:
        if self.graus[h["exige_pericia_id"]] < (h["exige_grau"] or 0) or _e_arremesso(h):
            return
        no_ataque, numeros, danos, resto = h["quando"] in AO_ATACAR, [], [], []
        for c in h["consequencias"]:
            if _acontece_sempre(h, c) or c["situacao"] in DE_OUTRA_ARMA:
                continue
            if c["o_que"] == "muda a ficha" and c["codigo"] in MUDAM_O_ATAQUE and (c["situacao"] or h["quando"] != "em uso"):
                numeros.append(c)
            elif no_ataque and c["o_que"] == "dano" and not (c["igual_a"] or h["teste"] or c["situacao"]):
                danos.append(c)
            elif h["quando"] != "em uso":
                resto.append(c)
        if not (numeros or danos or (no_ataque and h["custo_pe"])):
            return
        nome = h["modificacao"]["nome"] if h["modificacao"] else dono["nome"]
        for situacao in dict.fromkeys(c["situacao"] for c in numeros + danos) or [None]:
            contado = bool(situacao and situacao.startswith(CONTAGEM))
            nova = opcao(nome, h["nome"], h["exige"], situacao, custo=h["custo_pe"] or 0, uma_vez_por=h["uma_vez_por"],
                         quando=h["exige"] or situacao, sorteio=h["sorteio"], muda=bool(numeros or danos),
                         pede="sorteio" if h["sorteio"] else "vezes" if contado else None)
            nova["itens"] += [self._do_item(dono, h, c) for c in numeros if c["situacao"] == situacao]
            nova["danos"] += [_dano_do_item(nome, c) | {"saiu": c["saiu"]} for c in danos if c["situacao"] == situacao]
            nova["textos"] += [texto_da_consequencia(c, h, dono) for c in resto]
            nova["textos"] += [{"carga": "gasta uma carga", "o item": "gasta o item"}.get(h["gasta"])] * bool(h["gasta"])
            nova["textos"] += [f"custa {h['custo_varia']}"] * bool(h["custo_varia"])

    @staticmethod
    def _marcadas(opcoes: list[dict], marcas: dict) -> list[tuple[dict, int | None]]:
        """Acha cada opção pelo nome inteiro, por uma parte dele ou pela situação, e confere a resposta."""
        saida = []
        for texto, valor in marcas.items():
            chave = texto.casefold()
            # O que muda o ataque vem antes do que só tem custo, como o uso de Lâmina Maldita ao conjurar.
            achadas = next((a for muda in (True, False) for a in (
                [o for o in opcoes if o["muda"] == muda and o["nome"].casefold() == chave],
                [o for o in opcoes if o["muda"] == muda and chave in o["partes"]]) if a), [])
            if not achadas:
                raise ValueError(f"não dá para usar {texto!r} neste ataque. Dá para usar: "
                                 f"{', '.join(o['nome'] for o in opcoes if o['muda']) or 'nada'}")
            # Uma situação, como "em contra-ataques", liga tudo o que depende dela.
            if len(achadas) > 1 and any((o["quando"] or "").casefold() != chave for o in achadas):
                raise ValueError(f"{texto!r} pode ser: {', '.join(o['nome'] for o in achadas)}")
            for opcao in achadas:
                _conferir_resposta(opcao, valor)
                if all(opcao is not outra for outra, _ in saida):
                    saida.append((opcao, valor))
        return saida

    # A conta
    def _ataque(self, arma: dict, item: dict | None, nome: str | None = None, *, rajada: bool = False, da_arma: bool = True,
                arremesso: tuple | None = None, marcas: dict | None = None) -> dict:
        """da_arma: se as modificações contam. Em uma coronhada, não."""
        fontes = self._fontes(arma, item, da_arma)
        opcoes = self._opcoes(arma, item, fontes)
        marcadas = self._marcadas(opcoes, marcas or {})
        dos_itens, dos_poderes, dela, dos_rituais = (fontes[parte] for parte in ("itens", "poderes", "ajustes", "rituais"))
        custo, danos, tipo_marcado, textos = [], [], None, []
        if arremesso:
            dono, habilidade = arremesso
            dos_itens += [self._do_item(dono, habilidade, c) for c in habilidade["consequencias"] if c["o_que"] == "muda a ficha"]
            if arma["arremessavel"]:
                dos_itens.append(_efeito(dono, habilidade["modificacao"], "alcance_arma", "somar", 1))
        for opcao, valor in marcadas:
            vezes = 1 if valor is None or opcao["pede"] != "vezes" else valor
            custo += [(opcao["nome"], opcao["custo"] + opcao["por_vez"] * (vezes - 1))] * bool(opcao["custo"])
            textos += [f"{opcao['nome']}: {texto}" for texto in opcao["textos"]]
            for efeito in opcao["efeitos"]:
                dos_poderes += self._dividir(efeito, valor, dos_poderes) if efeito["codigo"] == "ataque_ou_dano" else [
                    efeito | {"vezes": efeito["vezes"] * vezes}]
            for efeito in opcao["itens"]:
                if opcao["pede"] != "sorteio" or _saiu(efeito["saiu"], valor):
                    dos_itens.append(efeito | {"valor": efeito["valor"] and efeito["valor"] * vezes})
                    tipo_marcado = efeito["tipo_de_dano"] if efeito["codigo"] == "tipo_dano_arma" else tipo_marcado
            danos += [d for d in opcao["danos"] if opcao["pede"] != "sorteio" or _saiu(d.get("saiu"), valor)]

        def soma(codigo, operacao="somar", base=()):
            """A arma e a munição contam como um item só. Bônus de outro item não se somam com os delas."""
            conta = list(base) + sem_acumular([("arma" if de_ataque(e["item"]) else e["item"]["id"], e["motivo"], e["valor"])
                                               for e in dos_itens if e["codigo"] == codigo and e["operacao"] == operacao])
            for e in dos_poderes:
                if e["codigo"] == codigo and e["operacao"] == operacao and not e["mais_atributo"] and not e["mais_dados"]:
                    self.usados.add(e["id"])
                    conta.append((e["motivo"], self.valor_de(e)))
            ajustes = [a for a in dela if a["codigo"] == codigo]
            if operacao == "somar":
                aplicar_ajustes(conta, ajustes)
            else:
                conta += [(a["motivo"], a["valor"]) for a in ajustes if a["operacao"] == operacao]
            return conta + sem_acumular([(e["motivo"], e["motivo"], e["valor_fixo"]) for e in dos_rituais
                                         if e["codigo"] == codigo and e["operacao"] == operacao])

        # O teste. Arma ágil pode usar Agilidade no lugar de Força. teste() só troca se for melhor.
        agil = (arma["agil"] or self._concede("agil", fontes)) and self.atributos["AGI"] > self.atributos["FOR"]
        pericia = "Luta" if arma["classe"] == "corpo a corpo" else "Pontaria"
        outra = next((e["pericia_no_lugar"] for opcao, _ in marcadas for e in opcao["efeitos"] if e["operacao"] == "usar_pericia"), None)
        dados, bonus = self.teste(outra or pericia, "AGI" if agil and pericia == "Luta" and not outra else None)
        for e in dos_poderes:
            if e["codigo"] in PERICIAS_DE_ATAQUE and e["operacao"] in ("somar", "dados_no_teste"):
                (bonus if e["operacao"] == "somar" else dados).append((e["motivo"], self.valor_de(e)))
        dados, bonus = dados + soma("ataque", "dados_no_teste"), soma("ataque", base=bonus)
        for e in dos_poderes:
            if e["codigo"] == "ataque" and e["mais_atributo"] and not e["mais_dados"] and e["operacao"] in ("somar", "dados_no_teste"):
                self.usados.add(e["id"])
                (bonus if e["operacao"] == "somar" else dados).append((e["motivo"], self.valor_de(e)))
        proficiente = e_proficiente(arma, item, self.proficiencias, self.escolhidas) or any(
            a["codigo"] == "prof_arma_escolhida" and a["personagem_item_id"] for a in dela)
        if not proficiente:
            dados.append(("falta de proficiência", -2))
        if rajada:
            penalidade = [("rajada", -1)] + soma("dados_rajada")
            dados += penalidade if total(penalidade) <= 0 else []

        # O dano. O mesmo atributo só entra uma vez.
        base = next((e["dados"] for e in reversed(dos_itens) if e["codigo"] == "dano_base" and e["dados"]), arma["dano"])
        dos_golpes = [e for e in dos_poderes if e["codigo"] == "dano_base" and e["mais_dados"]]
        self.usados |= {e["id"] for e in dos_golpes}
        base = max([base] * bool(base) + [e["mais_dados"] for e in dos_golpes], key=_media, default=None)
        mais_dados = soma("dados_arma")
        base = base and somar_dados(base, total(mais_dados) + rajada)
        usados = {"AGI" if agil else "FOR"} if arma["soma_forca"] else set()
        dano = [({"AGI": "Agilidade", "FOR": "Força"}[a], self.atributos[a]) for a in usados]
        for e in dos_poderes:
            if e["codigo"] == "dano" and e["operacao"] == "somar" and e["mais_atributo"] and e["mais_atributo"] not in usados:
                usados.add(e["mais_atributo"])
                self.usados.add(e["id"])
                dano.append((e["motivo"], self.valor_de(e)))
        dano = soma("dano", base=dano)
        tipo = tipo_marcado or next((e["tipo_de_dano"] for e in dos_itens if e["codigo"] == "tipo_dano_arma" and e["tipo_de_dano"]),
                                    arma["tipo_de_dano"])
        danos = self._danos_automaticos(arma, fontes, dos_poderes, any(o["poder_id"] == ASSASSINAR for o, _ in marcadas)) + danos
        # Energética troca o tipo de todo o dano da arma, e não só o dos dados dela.
        extras = [d | {"tipo_de_dano": tipo if d["tipo_de_dano"] == "da arma" or (tipo_marcado and d["da_arma"]) else d["tipo_de_dano"]}
                  for d in danos]

        # Efeitos que dobram a margem vêm antes dos que somam.
        margem = [("a arma", 21 - arma["margem"])]
        for e in dos_itens:
            if e["codigo"] == "margem" and e["operacao"] == "multiplicar":
                margem.append((e["motivo"], total(margem) * (e["valor"] - 1)))
        dela = [a | {"valor": 21 - a["valor"]} if (a["codigo"], a["operacao"]) == ("margem", "definir") else a for a in dela]
        margem = soma("margem", base=margem)
        multiplicador = soma("multiplicador", base=[("a arma", arma["multiplicador"])])
        passo = ALCANCES.index(arma["alcance"] if arma["classe"] != "corpo a corpo" else None)
        alcance = ALCANCES[max(1, min(passo + total(soma("alcance_arma")), 4))] if passo else None
        municao = fontes["municao"]
        return {"nome": nome, "item_id": item and item["id"], "em_uso": bool(item is None or item["em_uso"]), "pericia": outra or pericia,
                "dados": dados, "bonus": bonus, "dano": base, "dados_a_mais": mais_dados, "bonus_do_dano": dano, "tipo_de_dano": tipo,
                "extras": extras, "conta_da_margem": margem, "margem": min(max(21 - total(margem), 2), 20),
                "conta_do_multiplicador": multiplicador, "multiplicador": total(multiplicador), "alcance": alcance,
                "maximo_no_critico": ATIRAR_PARA_MATAR in self.tidos and arma["classe"] == "fogo",
                "proficiente": proficiente, "automatica": bool(arma["automatica"] or self._concede("automatica", fontes)),
                "ignora_rd": total(soma("ignora_rd")), "ignora_toda_rd": self._concede("ignora_rd", fontes),
                "municao": municao and municao["nome"], "pede_municao": arma["municao"], "opcoes": opcoes,
                "marcadas": [opcao for opcao, _ in marcadas], "custo": custo, "textos": textos}

    def _dividir(self, efeito: dict, no_ataque: int, dos_poderes: list[dict]) -> list[dict]:
        """Ataque Especial: uma parte no ataque e o resto no dano, dobrados por Potência Máxima."""
        vezes, motivo = 1, efeito["motivo"]
        for outro in dos_poderes:
            if (outro["codigo"], outro["operacao"]) == ("ataque_ou_dano", "multiplicar"):
                self.usados.add(outro["id"])
                vezes, motivo = vezes * outro["valor_fixo"], f"{motivo} com {outro['motivo']}"
        partes = {"ataque": no_ataque, "dano": self.valor_de(efeito) - no_ataque}
        return [efeito | {"codigo": codigo, "motivo": motivo, "valor_fixo": valor, "mais_atributo": None, "vezes": vezes}
                for codigo, valor in partes.items() if valor]

    def _danos_automaticos(self, arma: dict, fontes: dict, dos_poderes: list[dict], assassinar: bool) -> list[dict]:
        """O dano à parte da arma: de itens, de poderes, com os marcados, e de rituais ativos."""
        danos = [_dano_do_item(h["modificacao"]["nome"] if h["modificacao"] else dono["nome"], c)
                 for dono in fontes["donos"] for h in dono["habilidades"] for c in h["consequencias"] if _acontece_sempre(h, c)]
        juntos = {}
        for e in dos_poderes:
            if e["codigo"] == "dano" and e["operacao"] == "somar" and e["mais_dados"]:
                self.usados.add(e["id"])
                quantos, faces = map(int, e["mais_dados"].split("d"))
                quantos *= e["vezes"] * (2 if assassinar and e["recebido"]["poder_id"] == ATAQUE_FURTIVO else 1)
                chave = (e["motivo"], faces, e["tipo_de_dano"] or "da arma")
                antes, mais = juntos.get(chave, (0, 0))
                juntos[chave] = antes + quantos, mais + self.valor_de(e)
        danos += [_dano_a_mais(motivo, f"{quantos}d{faces}", tipo, mais=mais, da_arma=False)
                  for (motivo, faces, tipo), (quantos, mais) in juntos.items()]
        for ativo in self.rituais:
            na_arma = ativo["personagem_item_id"] in fontes["ids"]
            for r in ativo["rolagens"]:
                if r["o_que"] == "dano" and ((r["quando"] in COM_A_ARMA and na_arma) or (
                        r["quando"] == EM_CORPO_A_CORPO and arma["classe"] == "corpo a corpo")):
                    tipo = r["tipo_de_dano"] if r["tipo_de_dano"] != "o do ritual" else ativo["elemento"] or "um elemento a escolher"
                    danos.append(_dano_a_mais(f"{ativo['nome']} ({ativo['forma']})", r["dados"], tipo, mais=r["mais"], da_arma=na_arma))
        return danos


def _conferir_resposta(opcao: dict, valor) -> None:
    nome, pede = opcao["nome"], opcao["pede"]
    certo = isinstance(valor, int) and not isinstance(valor, bool)
    if pede == "dividir":
        bonus = sum(e["valor_fixo"] * e["vezes"] for e in opcao["efeitos"] if e["codigo"] == "ataque_ou_dano")
        if not certo or not 0 <= valor <= bonus or valor % 5:
            raise ValueError(f"{nome}: diga quanto dos +{bonus} vai para o ataque, de 5 em 5. O resto vai para o dano")
    elif pede == "vezes":
        if valor is not None and (not certo or valor < 1):
            raise ValueError(f"{nome}: diga quantas vezes, a partir de 1")
    elif pede == "sorteio":
        faces = re.search(r"d(\d+)$", opcao["sorteio"])
        if not certo or valor < 1 or (faces and valor > int(faces[1])):
            raise ValueError(f"{nome}: diga quanto saiu em {opcao['sorteio']}")
    elif valor not in (None, True):
        raise ValueError(f"{nome} não pede nenhum valor")


def _media(dados: str) -> float:
    quantos, faces = map(int, dados.split("d"))
    return quantos * (faces + 1) / 2


def partes_do_dano(ataque: dict, critico: bool = False) -> list[dict]:
    """O que rolar: dados ("2d8" ou nada), mais e tipo. No crítico, só os dados da arma são multiplicados.

    sorteado: a arma não tem dano fixo, e ele sai do sorteio dela.
    """
    vezes, maximo = (ataque["multiplicador"], ataque["maximo_no_critico"]) if critico else (1, False)

    def parte(dados, mais, tipo, multiplica):
        if dados:
            quantos, faces = map(int, dados.split("d"))
            quantos *= vezes if multiplica else 1
            dados, mais = (None, quantos * faces + mais) if maximo else (f"{quantos}d{faces}", mais)
        return {"dados": dados, "mais": mais, "tipo": tipo, "sorteado": False}

    if ataque["tipo_de_dano"] is None:
        return []
    da_arma = parte(ataque["dano"], total(ataque["bonus_do_dano"]), ataque["tipo_de_dano"], True) | {"sorteado": not ataque["dano"]}
    return [da_arma] + [parte(extra["dados"], extra["mais"], extra["tipo_de_dano"], extra["multiplica"]) for extra in ataque["extras"]]


def texto_do_dano(ataque: dict, critico: bool = False) -> str:
    """'1d10+3 de corte + 1d8 de Sangue'."""
    def texto(parte):
        mais = f"{parte['mais']:+d}".replace("-", "–") if parte["mais"] else ""
        if parte["sorteado"]:
            return f"dano sorteado{f' {mais}' if mais else ''} de {parte['tipo']}"
        return f"{parte['dados'] + mais if parte['dados'] else numero(parte['mais'])} de {parte['tipo']}"
    return " + ".join(map(texto, partes_do_dano(ataque, critico))) or "sem dano"


def texto_da_opcao(opcao: dict) -> str:
    """'Ataque Especial: +10 (3 PE, divide entre ataque e dano)'."""
    partes = [f"{opcao['custo']} PE" + (f", +{opcao['por_vez']} por vez a mais" if opcao["por_vez"] else "")] * bool(opcao["custo"])
    partes += [{"dividir": "divide entre ataque e dano", "vezes": None if opcao["por_vez"] else "diga quantas vezes",
                "sorteio": f"diga quanto saiu em {opcao['sorteio']}"}.get(opcao["pede"])]
    partes += [opcao["quando"]] * bool(opcao["quando"] and opcao["quando"] not in opcao["nome"])
    partes += [f"uma vez por {opcao['uma_vez_por']}"] * bool(opcao["uma_vez_por"])
    partes = [parte for parte in partes if parte]
    return opcao["nome"] + (f" ({', '.join(partes)})" if partes else "")
