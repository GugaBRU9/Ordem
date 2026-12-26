"""Usos e efeitos dos poderes, pelo ID do poder.

Efeito é o que muda um valor da ficha. Uso é o que o jogador ativa, com custo,
ação, duração e limite. Um efeito dentro de usa(...) só vale quando esse uso é
ativado; fora dele, vale sempre.

Rolagens repetidas, ações extras e decisões do mestre não mudam um valor da
ficha: ficam só na descrição do poder (e no uso, se tiver custo ou limite).

O alvo de um efeito pode ser escrito como o nome da perícia ("Luta"), a sigla do
atributo ("AGI") ou o código em alvos.py ("defesa"). Com escolha=1 ou 2, "pericia"
e "atributo" viram a perícia ou o atributo que o jogador escolhe ao pegar o poder.

As outras opções têm o nome da coluna do banco e estão explicadas em docs/tabelas.md.
"""

import re
import unicodedata

from alvos import ALVOS
from poderes.requisitos import ID_PERICIA
from tipos_de_ser import TIPOS_DE_SER

ID_ALVO = {codigo: id_ for id_, codigo, *_ in ALVOS}
ALVO_DA_PERICIA = {pericia_id: id_ for id_, _, _, _, pericia_id in ALVOS if pericia_id}
ID_TIPO_DE_SER = {nome: id_ for id_, nome, *_ in TIPOS_DE_SER}
ATRIBUTOS = ("AGI", "FOR", "INT", "PRE", "VIG")
TESTES_DE_RESISTENCIA = ("Fortitude", "Reflexos", "Vontade")

CADA_5, CADA_10, NEX_IMPAR = "5% de NEX", "10% de NEX", "NEX ímpar"


def _codigo(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"\W+", "_", sem_acento.lower()).strip("_")


def _alvo_id(alvo, escolha):
    if isinstance(alvo, int):  # uma perícia criada em homebrew.py
        return alvo
    if alvo in ID_PERICIA:
        return ALVO_DA_PERICIA[ID_PERICIA[alvo]]
    if alvo in ATRIBUTOS:
        return ID_ALVO[f"atributo_{alvo.lower()}"]
    if alvo == "pericia":
        return ID_ALVO[f"pericia_escolhida_{escolha}"]
    if alvo == "atributo":
        return ID_ALVO["atributo_escolhido"]
    return ID_ALVO[alvo]


def _efeitos(operacao, alvos, escolha=None, tipo_de_ser=None, **campos):
    """Uma linha por alvo."""
    tipo = {"tipo_de_ser_id": ID_TIPO_DE_SER[tipo_de_ser]} if tipo_de_ser else {}
    return [{"operacao": operacao, "alvo_id": _alvo_id(alvo, escolha)} | tipo | campos
            for alvo in ((alvos,) if isinstance(alvos, (str, int)) else alvos)]


def soma(alvos, valor_fixo=None, **campos):
    """valor_fixo (× a_cada) + mais_atributo + mais_dados. tipo_de_dano: o dos dados, se não for o da arma."""
    return _efeitos("somar", alvos, valor_fixo=valor_fixo, **campos)


def soma_por_atributo(atributo, valor_fixo, **campos):
    """Em qualquer teste que use o atributo."""
    return soma(f"testes_{atributo.lower()}", valor_fixo, **campos)


def resiste(tipos, valor_fixo=None, **campos):
    """Resistência a dano. Tipo None: o elemento que o jogador escolher."""
    tipos = (tipos,) if tipos is None or isinstance(tipos, str) else tipos
    alvos = ["resistencia_escolhida" if tipo is None else f"resistencia_{_codigo(tipo)}" for tipo in tipos]
    return soma(alvos, valor_fixo, **campos)


def dado(alvos, quantidade=None, **campos):
    """d20 a mais (ou a menos) no teste."""
    return _efeitos("dados_no_teste", alvos, valor_fixo=quantidade, **campos)


def define(alvos, valor_fixo=None, **campos):
    """Troca o valor. Havendo mais de um, fica o de maior NEX."""
    return _efeitos("definir", alvos, valor_fixo=valor_fixo, **campos)


def multiplica(alvos, valor_fixo, **campos):
    return _efeitos("multiplicar", alvos, valor_fixo=valor_fixo, **campos)


def divide(alvos, valor_fixo, **campos):
    return _efeitos("dividir", alvos, valor_fixo=valor_fixo, **campos)


def treina(alvos, se_treinado=2, **campos):
    """Fica treinado ou, se já for, soma o valor."""
    return _efeitos("treinar", alvos, valor_fixo=se_treinado, **campos)


def grau_minimo(alvos, grau, **campos):
    """Conta como treinado (1), veterano (2) ou expert (3), se ainda não for."""
    return _efeitos("grau_minimo", alvos, valor_fixo=grau, **campos)


def sobe_grau(alvos, **campos):
    return _efeitos("subir_grau", alvos, **campos)


def pode_usar_atributo(alvos, atributo, **campos):
    """O jogador pode usar esse atributo no lugar do normal."""
    return _efeitos("usar_atributo", alvos, atributo_no_lugar=atributo, **campos)


def pode_usar_pericia(alvos, pericia, **campos):
    """O jogador pode usar essa perícia no lugar do alvo."""
    return _efeitos("usar_pericia", alvos, pericia_no_lugar_id=ID_PERICIA[pericia], **campos)


def concede(alvos, **campos):
    return _efeitos("conceder", alvos, **campos)


def outro_poder(**campos):
    return concede("poder", **campos)


def usa(custo_pe, *efeitos, adicional=None, **campos):
    """Um uso do poder.

    custo_pe   None se variar de um jeito que só a descrição explica
    adicional  (PE a mais, motivo): (1, "alvo adicional")
    campos     nome, acao, duracao, uma_vez_por, custo_pv, custo_san,
               custo_pe_para_manter, a_partir_do_nex, elemento_da_afinidade
    """
    pe_adicional, motivo = adicional or (None, None)
    uso = {"custo_pe": custo_pe, "custo_pe_adicional": pe_adicional, "custo_adicional_por": motivo} | campos
    return [uso | {"efeitos": [e for grupo in efeitos for e in grupo]}]


# Resistências e penalidades do Monstruoso, que crescem a cada poder da trilha.
MONSTRUOSO = {
    "Sangue": (("balístico", "Sangue"), ("Ciências", "Intuição")),
    "Morte": (("perfuração", "Morte"), ("Diplomacia", "Enganação")),
    "Conhecimento": (("balístico", "Conhecimento"), ("Atletismo", "Acrobacia")),
    "Energia": (("corte", "eletricidade", "fogo", "Energia"), ("Investigação", "Percepção")),
}


def monstruoso_resiste():
    return [e for elemento, (tipos, _) in MONSTRUOSO.items()
            for e in resiste(tipos, 5, elemento_da_afinidade=elemento, condicao="etapa_ritualistica")]


def monstruoso_penaliza():
    return [e for elemento, (_, pericias) in MONSTRUOSO.items()
            for e in dado(pericias, -1, elemento_da_afinidade=elemento, condicao="etapa_ritualistica")]


def ritualistico(funcao, *args, **campos):
    return funcao(*args, condicao="etapa_ritualistica", **campos)


CORPO, FOGO, DISPARO = "arma_corpo_a_corpo", "arma_de_fogo", "arma_de_disparo"
FAVORITA = "arma_favorita"
RUIDO = "se o 1d6 da cena deu 1, exceto em Vontade"

# ID do poder: (nome, usos e efeitos). O nome é conferido ao cadastrar.
EFEITOS = {
    # ------------------------------------------------------------------ Gerais
    1: ("Acrobático", treina("Acrobacia")),
    2: ("Artista Marcial",
        define("dano_base", mais_dados="1d6", condicao="desarmado"),
        define("dano_base", mais_dados="1d8", condicao="desarmado", a_partir_do_nex=35),
        define("dano_base", mais_dados="1d10", condicao="desarmado", a_partir_do_nex=70)),
    3: ("Ás do Volante", treina("Pilotagem"), usa(0, uma_vez_por="rodada")),
    4: ("Atlético", treina("Atletismo"), soma("deslocamento", 3)),
    5: ("Atraente", soma(("Artes", "Diplomacia", "Enganação", "Intimidação"), 5, tipo_de_ser="pessoa",
                         situacao="contra quem pode se sentir atraído por você")),
    6: ("Combater com Duas Armas", usa(0, dado("ataque", -1), duracao="rodada")),
    7: ("Dedos Ágeis", treina("Crime")),
    8: ("Detector de Mentiras", treina("Intuição"),
        soma("Enganação", -10, afeta="alvo", tipo_de_ser="ser", situacao="para mentir para você")),
    9: ("Especialista em Emergências", treina("Medicina")),
    11: ("Foco em Perícia", dado("pericia", 1, escolha=1)),
    12: ("Informado", treina("Atualidades"),
         pode_usar_pericia("pericias_todas", "Atualidades",
                           situacao="testes envolvendo informações, com aprovação do mestre")),
    13: ("Interrogador", treina("Intimidação")),
    14: ("Inventário Organizado", soma("carga", mais_atributo="INT")),
    15: ("Mentiroso Nato", treina("Enganação")),
    16: ("Observador", treina("Investigação"), soma("Intuição", mais_atributo="INT")),
    17: ("Pai de Pet", treina("Adestramento"),
         soma("pericia", 2, escolha=1), soma("pericia", 2, escolha=2)),
    18: ("Palavras de Devoção", treina("Religião"),
         usa(3, resiste("mental", 5, afeta="você e aliados"), acao="completa", duracao="cena", uma_vez_por="cena")),
    20: ("Pensamento Tático", treina("Tática")),
    21: ("Personalidade Esotérica", soma("pe_max", 3), treina("Ocultismo")),
    22: ("Persuasivo", treina("Diplomacia")),
    23: ("Pesquisador Científico", treina("Ciências"),
         pode_usar_pericia("Ocultismo", "Ciências", situacao="para identificar criaturas"),
         pode_usar_pericia("Sobrevivência", "Ciências", situacao="para identificar animais")),
    24: ("Proativo", treina("Iniciativa")),
    25: ("Provisões de Emergência", usa(0, acao="interlúdio", uma_vez_por="missão")),
    26: ("Racionalidade Inflexível", pode_usar_atributo(("Vontade", "pe_max"), "INT")),
    27: ("Rato de Computador", treina("Tecnologia"),
         usa(0, pode_usar_pericia("pericias_todas", "Tecnologia",
                                  situacao="procurar pistas com acesso a um computador"),
             duracao="teste", uma_vez_por="cena")),
    28: ("Resposta Rápida", treina("Reflexos"),
         usa(2, pode_usar_pericia("Percepção", "Reflexos", situacao="para evitar ficar desprevenido"),
             duracao="teste")),
    30: ("Sentidos Aguçados", treina("Percepção")),
    31: ("Sobrevivencialista", treina("Sobrevivência"),
         soma(TESTES_DE_RESISTENCIA, 2, situacao="contra efeitos de clima")),
    32: ("Sorrateiro", treina("Furtividade")),
    33: ("Talentoso", treina("Artes")),
    34: ("Teimosia Obstinada", treina("Vontade"),
         usa(2, soma("Vontade", 5, situacao="contra condição mental ou mudança de atitude"), duracao="teste")),
    35: ("Tenacidade", treina("Fortitude")),
    36: ("Tiro Certeiro", soma("dano", mais_atributo="AGI", condicao=DISPARO)),
    37: ("Vitalidade Reforçada", soma("pv_max", 1, a_cada=CADA_5), soma("Fortitude", 2)),
    38: ("Vontade Inabalável", soma("pe_max", 1, a_cada=CADA_10), soma("Vontade", 2)),
    # ------------------------------------------------------------------ Origem
    39: ("Saber é Poder", usa(2, soma_por_atributo("INT", 5), duracao="teste")),
    40: ("Técnica Medicinal", soma("cura", mais_atributo="INT")),
    41: ("Vislumbres do Passado", usa(0, soma("pe_temporarios", mais_dados="1d4"), uma_vez_por="sessão")),
    42: ("Magnum Opus",
         usa(0, soma_por_atributo("PRE", 5, tipo_de_ser="pessoa", situacao="contra quem o reconheceu"), duracao="cena", uma_vez_por="missão")),
    43: ("110%", usa(2, soma_por_atributo("FOR", 5, situacao="perícia, exceto Luta e Pontaria"),
                     soma_por_atributo("AGI", 5, situacao="perícia, exceto Luta e Pontaria"), duracao="teste")),
    46: ("Traços do Outro Lado", outro_poder(), divide("san_inicial", 2)),
    47: ("Calejado", soma("pv_max", 1, a_cada=CADA_5)),
    48: ("Ferramenta Favorita", soma("categoria_item", -1, condicao="item_escolhido")),
    49: ("Processo Otimizado",
         usa(2, soma("pericias_todas", 5, situacao="teste estendido ou revisar documentos"), duracao="teste")),
    50: ("Faro para Pistas",
         usa(1, soma("pericias_todas", 5, situacao="procurar pistas"), duracao="teste", uma_vez_por="cena")),
    51: ("Mão Pesada", soma("dano", 2, condicao=CORPO)),
    52: ("Patrocinador da Ordem", soma("credito", 1)),
    53: ("Posição de Combate", usa(2, uma_vez_por="cena")),
    54: ("Para Bellum", soma("dano", 2, condicao=FOGO)),
    55: ("Ferramenta de Trabalho",
         soma(("ataque", "dano", "margem"), 1, condicao="arma_escolhida"),
         concede("prof_arma_escolhida", condicao="arma_escolhida")),
    56: ("Patrulha", soma("defesa", 2)),
    57: ("Acalentar", soma("Religião", 5, situacao="para acalmar"),
         soma("san", mais_dados="1d6", mais_atributo="PRE", afeta="alvo", tipo_de_ser="pessoa", situacao="ao acalmar a pessoa")),
    58: ("Espírito Cívico", usa(1, soma("bonus_ajudar", 2), duracao="teste")),
    59: ("Eu Já Sabia", resiste("mental", mais_atributo="INT")),
    60: ("Motor de Busca",
         usa(2, pode_usar_pericia("pericias_todas", "Tecnologia",
                                  situacao="com acesso à internet e a critério do mestre"), duracao="teste")),
    61: ("Desbravador", usa(2, soma(("Adestramento", "Sobrevivência"), 5), duracao="teste")),
    62: ("Impostor", usa(2, pode_usar_pericia("pericias_todas", "Enganação"), duracao="teste", uma_vez_por="cena")),
    63: ("Dedicação", soma("pe_max", 1, a_cada=NEX_IMPAR), soma("limite_pe", 1)),
    64: ("Cicatrizes Psicológicas", soma("san_max", 1, a_cada=CADA_5),
         dado("Vontade", 1, condicao="sem_sanidade", situacao="contra efeitos de medo")),
    65: ("Companheiro Animal",
         pode_usar_pericia("Diplomacia", "Adestramento", situacao="para mudar a atitude de animais"),
         soma("pericia", 2, escolha=1)),
    66: ("Acostumado ao Extremo",
         usa(1, soma("dano_recebido", -5, situacao="dano de fogo, de frio ou mental"),
             adicional=(1, "uso anterior na cena"))),
    68: ("Poder da Amizade",
         soma("pericias_todas", 2, situacao="em alcance médio do melhor amigo e podendo trocar olhares"),
         soma("pe_max", -1, a_cada=CADA_5, situacao="se o melhor amigo morreu nesta missão")),
    69: ("Não É Fantasia, É Cosplay!",
         pode_usar_pericia("Enganação", "Artes", situacao="para se disfarçar"),
         soma("pericias_todas", 2, situacao="usando um cosplay relacionado ao teste")),
    70: ("Conexões", soma("Diplomacia", 2),
         usa(2, pode_usar_pericia("pericias_todas", "Diplomacia",
                                  situacao="um teste de perícia que o NPC contatado conheça"), duracao="cena")),
    71: ("Manual do Sobrevivente",
         usa(2, soma(TESTES_DE_RESISTENCIA, 5,
                     situacao="armadilhas, clima, doenças, fome, sede, fumaça, sono, sufocamento ou veneno"),
             duracao="teste")),
    72: ("Mutação", resiste("todos", 2), soma("pericia", 2, escolha=1), dado("Diplomacia", -1)),
    73: ("Conhecimento Oculto",
         soma("pericias_todas", 2, tipo_de_ser="criatura paranormal", situacao="contra a criatura identificada, até o fim da missão")),
    74: ("Através da Lente",
         usa(2, soma("pericias_todas", 5,
                     situacao="Investigação, Percepção ou adquirir pistas, por câmera ou fotos"), duracao="teste")),
    75: ("Invenção Paranormal", usa(0, acao="padrão")),
    76: ("A Culpa é das Estrelas",
         usa(1, soma("pericias_todas", 2, situacao="se caiu o número da sorte"), duracao="cena", uma_vez_por="cena")),
    77: ("Luto Habitual",
         divide("dano_recebido", 2, situacao="dano mental de cenas ligadas à rotina de um legista"),
         usa(2, soma("Medicina", 5, situacao="primeiros socorros ou necropsia"), duracao="teste")),
    78: ("Mapa Celeste", usa(2)),
    79: ("Fôlego de Nadador", soma("pv_max", 5)),
    80: ("Mãos no Volante",
         usa(2, soma(("Pilotagem",) + TESTES_DE_RESISTENCIA, 5, situacao="enquanto pilota"), duracao="teste")),
    81: ("O Inteligentão", soma("dados_ler", 1)),
    82: ("Luta ou Fuga", soma("Vontade", 2),
         soma("pe_temporarios", 2, situacao="ao surgir uma referência à premonição, até o fim da cena")),
    83: ("Terapia", pode_usar_pericia("Diplomacia", "Profissão", situacao="com Profissão (psicólogo)"),
         usa(2, pode_usar_pericia(TESTES_DE_RESISTENCIA, "Profissão", afeta="você e aliados",
                                  situacao="contra dano mental, com Profissão (psicólogo)"),
             duracao="teste", uma_vez_por="rodada")),
    84: ("Encontrar a Verdade",
         pode_usar_pericia("Diplomacia", "Investigação", situacao="para persuadir ou mudar atitude"),
         usa(2, soma("Investigação", 5), duracao="teste")),
    # ------------------------------------------------------------------ Classe
    85: ("Transcender", outro_poder(), define("san_degrau", 0)),
    86: ("Treinamento em Perícia", sobe_grau("pericia", escolha=1), sobe_grau("pericia", escolha=2)),
    87: ("Armamento Pesado", concede("prof_armas_pesadas")),
    88: ("Ataque de Oportunidade", usa(1, acao="reação")),
    89: ("Combate Defensivo", usa(0, dado("ataque", -1), soma("defesa", 5), duracao="rodada")),
    90: ("Golpe Demolidor",
         usa(1, soma("dados_arma", 2, situacao="manobra quebrar ou ataque a objeto"), duracao="teste")),
    91: ("Golpe Pesado", soma("dados_arma", 1, condicao=CORPO)),
    92: ("Incansável",
         usa(2, pode_usar_atributo("pericias_todas", "FOR", situacao="na ação de investigação adicional"),
             pode_usar_atributo("pericias_todas", "AGI", situacao="na ação de investigação adicional"),
             uma_vez_por="cena")),
    93: ("Presteza Atlética",
         usa(1, pode_usar_atributo("pericias_todas", "FOR", situacao="para facilitar a investigação"),
             pode_usar_atributo("pericias_todas", "AGI", situacao="para facilitar a investigação"),
             dado("pericias_todas", 1, afeta="aliados", situacao="próximo aliado que usar o seu bônus"),
             duracao="teste")),
    94: ("Proteção Pesada", concede("prof_protecoes_pesadas")),
    95: ("Reflexos Defensivos", soma(("defesa",) + TESTES_DE_RESISTENCIA, 2)),
    96: ("Segurar o Gatilho", usa(2, adicional=(2, "ataque anterior no turno"))),
    97: ("Sentido Tático",
         usa(2, soma(("defesa",) + TESTES_DE_RESISTENCIA, mais_atributo="INT"), acao="movimento", duracao="cena")),
    98: ("Tanque de Guerra", soma("defesa", 2, condicao="protecao_pesada"),
         resiste("todos", 2, condicao="protecao_pesada")),
    99: ("Tiro de Cobertura", usa(1, soma("ataque", -5, afeta="alvo", tipo_de_ser="ser"), acao="padrão", duracao="rodada")),
    101: ("Caminho para Forca",
          usa(1, dado("pericias_todas", 1, afeta="aliados", situacao="na perseguição"), nome="Sacrifício"),
          usa(1, soma("visibilidade", -1, afeta="aliados"), nome="Chamar atenção")),
    102: ("Ciente das Cicatrizes",
          pode_usar_pericia("pericias_todas", "Luta", situacao="pistas sobre armas ou ferimentos"),
          pode_usar_pericia("pericias_todas", "Pontaria", situacao="pistas sobre armas ou ferimentos")),
    103: ("Correria Desesperada", soma("deslocamento", 3),
          dado("pericias_todas", 1, situacao="para fugir em uma perseguição")),
    105: ("Instinto de Fuga", soma("pericias_todas", 2, situacao="em cenas de perseguição ou semelhantes")),
    106: ("Mochileiro", soma("carga", 5), soma("vestimentas", 1)),
    107: ("Paranoia Defensiva",
          usa(3, soma("defesa", 5, afeta="você e aliados", situacao="se escolheu Defesa, contra o próximo ataque"),
              soma("pericias_todas", 5, afeta="você e aliados", situacao="se escolheu perícia, em um único teste"),
              acao="rodada", duracao="cena", uma_vez_por="cena")),
    108: ("Sacrificar os Joelhos", usa(2, uma_vez_por="cena")),
    109: ("Sem Tempo, Irmão", usa(0, uma_vez_por="cena")),
    110: ("Valentão", pode_usar_atributo("Intimidação", "FOR"), usa(1, acao="livre", uma_vez_por="cena")),
    111: ("Balística Avançada", concede("prof_taticas_fogo"), soma("dano", 2, condicao=FOGO)),
    112: ("Conhecimento Aplicado",
          usa(2, pode_usar_atributo("pericias_todas", "INT", situacao="exceto Luta e Pontaria"), duracao="teste")),
    113: ("Hacker", soma("Tecnologia", 5, situacao="para invadir sistemas")),
    114: ("Mãos Rápidas", usa(1, acao="livre")),
    115: ("Mochila de Utilidades",
          soma(("categoria_item", "espaco_item"), -1, condicao="item_escolhido")),
    116: ("Movimento Tático", usa(1, duracao="turno")),
    117: ("Na Trilha Certa",
          usa(1, dado("pericias_todas", 1, situacao="próximo teste para procurar pistas, por sucesso acumulado"),
              duracao="teste", adicional=(1, "sucesso acumulado"))),
    118: ("Nerd", usa(2, uma_vez_por="cena")),
    119: ("Ninja Urbano", concede(("prof_taticas_corpo", "prof_taticas_disparo")),
          soma("dano", 2, condicao=CORPO), soma("dano", 2, condicao=DISPARO)),
    120: ("Pensamento Ágil", usa(2, uma_vez_por="rodada")),
    121: ("Perito em Explosivos", soma("dt_explosivos", mais_atributo="INT")),
    122: ("Primeira Impressão", dado(("Diplomacia", "Enganação", "Intimidação", "Intuição"), 2,
                                     situacao="primeiro teste dessas perícias na cena")),
    123: ("Acolher o Terror", soma("limite_medo", 1)),
    124: ("Contatos Oportunos", usa(0, acao="interlúdio", duracao="missão")),
    125: ("Disfarce Sutil",
          usa(1, soma("Enganação", 5, situacao="disfarçar-se usando um kit"), acao="completa", duracao="teste")),
    126: ("Esconderijo Desesperado", soma("visibilidade", -1, situacao="ao passar em um teste para se esconder")),
    127: ("Especialista Diletante", outro_poder()),
    128: ("Flashback", outro_poder()),
    129: ("Leitura Fria", usa(0, soma("pe_temporarios", 2, situacao="por pergunta sem resposta"),
                              duracao="missão", uma_vez_por="interlúdio")),
    130: ("Mãos Firmes", usa(2, dado("Furtividade", 1, situacao="esconder-se ou manipular objeto discretamente"),
                             duracao="teste")),
    131: ("Plano de Fuga",
          pode_usar_atributo("testes_for", "INT", situacao="para criar obstáculos em uma perseguição"),
          usa(2, uma_vez_por="cena")),
    132: ("Remoer Memórias", usa(2, duracao="teste", uma_vez_por="cena")),
    133: ("Resistir à Pressão",
          usa(5, soma("urgencia", 1), soma("pericias_todas", 2, afeta="você e aliados", situacao="na rodada adicional"),
              uma_vez_por="cena")),
    134: ("Camuflar Ocultismo", usa(0, acao="livre", nome="Ocultar símbolos"),
          usa(2, nome="Dispensar componentes e gestos")),
    135: ("Criar Selo", usa(None, acao="interlúdio")),
    136: ("Envolto em Mistério", soma(("Enganação", "Intimidação"), 5, tipo_de_ser="pessoa",
                                      situacao="contra leigos em Ocultismo, a critério do mestre")),
    137: ("Especialista em Elemento", soma("dt_rituais", 2, condicao="elemento_escolhido")),
    138: ("Ferramentas Paranormais", soma("categoria_item", -1, condicao="item_escolhido")),
    140: ("Guiado pelo Paranormal", usa(2, uma_vez_por="cena")),
    141: ("Identificação Paranormal",
          soma("Ocultismo", 10, situacao="para identificar criaturas, objetos ou rituais")),
    142: ("Improvisar Componentes", usa(0, acao="completa", uma_vez_por="cena")),
    143: ("Intuição Paranormal",
          usa(0, soma("pericias_todas", mais_atributo="INT"), duracao="teste", nome="Facilitar com Intelecto"),
          usa(0, soma("pericias_todas", mais_atributo="PRE"), duracao="teste", nome="Facilitar com Presença")),
    144: ("Mestre em Elemento", soma("custo_rituais", -1, condicao="elemento_escolhido", acumula=0)),
    145: ("Ritual Potente", soma("dano_rituais", mais_atributo="INT")),
    146: ("Ritual Predileto", soma("custo_rituais", -1, condicao="ritual_escolhido")),
    147: ("Tatuagem Ritualística", soma("custo_rituais", -1, condicao="ritual_pessoal", acumula=0)),
    148: ("Deixe os Sussurros Guiarem",
          usa(2, soma("pericias_todas", 2, situacao="para investigação"), acao="rodada", duracao="cena", uma_vez_por="cena")),
    150: ("Estalos Macabros",
          usa(1, pode_usar_pericia("pericias_todas", "Ocultismo", situacao="para atrapalhar a atenção de outro ser"),
              soma("Ocultismo", 5, tipo_de_ser="pessoa ou animal"), duracao="teste")),
    151: ("Minha Dor me Impulsiona",
          usa(1, soma(("Acrobacia", "Atletismo", "Furtividade"), mais_dados="1d6",
                      situacao="com pelo menos 5 pontos de dano"), duracao="teste")),
    152: ("Nos Olhos do Monstro",
          usa(3, soma("pericias_todas", 5, tipo_de_ser="criatura paranormal", situacao="contra a criatura encarada, exceto ataques"),
              acao="rodada", duracao="cena")),
    153: ("Olhar Sinistro", pode_usar_atributo("Ocultismo", "PRE"),
          pode_usar_pericia("Intimidação", "Ocultismo", situacao="para coagir")),
    154: ("Sentido Premonitório", usa(3, duracao="sustentada", custo_pe_para_manter=1)),
    155: ("Sincronia Paranormal",
          usa(2, dado("pericias_todas", mais_atributo="PRE", afeta="aliados",
                      situacao="total a dividir por rodada, em perícias de Intelecto ou Presença"),
              acao="padrão", duracao="sustentada", custo_pe_para_manter=1)),
    156: ("Traçado Conjuratório",
          usa(1, soma(("Ocultismo",) + TESTES_DE_RESISTENCIA + ("dt_rituais",), 2, situacao="dentro do símbolo"),
              acao="completa", duracao="cena")),
    # --------------------------------------------------- Habilidades de classe
    157: ("Ataque Especial",
          usa(2, soma("ataque_ou_dano", 5), duracao="teste", nome="+5"),
          usa(3, soma("ataque_ou_dano", 10), duracao="teste", nome="+10", a_partir_do_nex=25),
          usa(4, soma("ataque_ou_dano", 15), duracao="teste", nome="+15", a_partir_do_nex=55),
          usa(5, soma("ataque_ou_dano", 20), duracao="teste", nome="+20", a_partir_do_nex=85)),
    158: ("Eclético", usa(2, grau_minimo("pericias_todas", 1), duracao="teste")),
    159: ("Perito", *(
        usa(pe, soma("pericia", mais_dados=dados, escolha=1), soma("pericia", mais_dados=dados, escolha=2),
            duracao="teste", nome=f"+{dados}", a_partir_do_nex=nex)
        for pe, dados, nex in ((2, "1d6", None), (3, "1d8", 25), (4, "1d10", 55), (5, "1d12", 85)))),
    160: ("Engenhosidade",
          usa(2, grau_minimo("pericias_todas", 2), duracao="teste", nome="Veterano, além do custo de Eclético"),
          usa(4, grau_minimo("pericias_todas", 3), duracao="teste", nome="Expert, além do custo de Eclético", a_partir_do_nex=75)),
    161: ("Escolhido pelo Outro Lado", define("circulo_max", 1), define("circulo_max", 2, a_partir_do_nex=25),
          define("circulo_max", 3, a_partir_do_nex=55), define("circulo_max", 4, a_partir_do_nex=85)),
    162: ("Aumento de Atributo", soma("atributo", 1, escolha=1)),
    164: ("Versatilidade", outro_poder()),
    165: ("Empenho", usa(1, soma("pericias_todas", 2), duracao="teste")),
    166: ("Aumento de Atributo", soma("atributo", 1, escolha=1)),
    167: ("Cicatrizado", dado(TESTES_DE_RESISTENCIA, -1, situacao="contra o perigo escolhido"),
          usa(0, soma("pv_max", -1, situacao="para ignorar dano mental ou gasto de PE"),
              soma("pe_max", -1, situacao="para reduzir dano físico à metade"),
              acao="reação", duracao="permanente", uma_vez_por="sessão")),
    # ------------------------------------------------------------- Paranormais
    169: ("Resistir a Elemento", resiste(None, 10), resiste(None, 10, so_com_afinidade=1)),
    170: ("Expansão de Conhecimento", outro_poder(), outro_poder(so_com_afinidade=1)),
    172: ("Precognição", soma(("defesa",) + TESTES_DE_RESISTENCIA, 2)),
    173: ("Sensitivo", soma(("Diplomacia", "Intimidação", "Intuição"), 5),
          dado("pericias_todas", -1, afeta="alvo", tipo_de_ser="ser", so_com_afinidade=1,
               situacao="teste oposto à sua Diplomacia, Intimidação ou Intuição")),
    174: ("Visão do Oculto", soma("Percepção", 5)),
    175: ("Absorver Conhecimento", usa(1, acao="completa"),
          soma("custo_rituais", -1, so_com_afinidade=1, acumula=0,
               situacao="ritual de Conhecimento com alvo 1 pessoa que você possa tocar")),
    176: ("Apatia Herege", usa(2)),
    178: ("Campo Protetor", usa(1, soma("defesa", 5), soma("Reflexos", 5, so_com_afinidade=1), duracao="rodada")),
    179: ("Causalidade Fortuita",
          soma("dt_pistas", -5, situacao="até encontrar uma pista; com Afinidade, sempre")),
    180: ("Golpe de Sorte", soma("margem", 1), soma("multiplicador", 1, so_com_afinidade=1)),
    181: ("Manipular Entropia", usa(2)),
    182: ("Conexão Empática",
          usa(2, soma_por_atributo("INT", 5, so_com_afinidade=1, tipo_de_ser="objeto"),
              soma_por_atributo("PRE", 5, so_com_afinidade=1, tipo_de_ser="objeto"), acao="completa", duracao="cena")),
    183: ("Valer-se do Caos", usa(0, dado("pericias_todas", 1), duracao="teste")),
    184: ("Encarar a Morte", soma("limite_pe", 1, condicao="cena_de_acao"),
          soma("limite_pe", 2, condicao="cena_de_acao", so_com_afinidade=1)),
    185: ("Escapar da Morte", usa(0, uma_vez_por="cena")),
    186: ("Potencial Aprimorado", soma("pe_max", 1, a_cada=CADA_5), soma("pe_max", 1, a_cada=CADA_5, so_com_afinidade=1)),
    187: ("Potencial Reaproveitado",
          usa(0, soma("pe_temporarios", 2), soma("pe_temporarios", 1, so_com_afinidade=1), duracao="cena", uma_vez_por="rodada")),
    188: ("Surto Temporal", usa(3, uma_vez_por="cena")),
    189: ("Antecipar Vitalidade", usa(0, dado("pericias_todas", 1), duracao="teste")),
    190: ("Aura de Pavor", usa(2, acao="movimento", duracao="cena")),
    192: ("Arma de Sangue", usa(2, acao="movimento", duracao="cena", nome="Criar a arma"),
          usa(1, uma_vez_por="turno", nome="Ataque adicional")),
    193: ("Sangue de Ferro", soma("pv_max", 2, a_cada=CADA_5), soma("Fortitude", 5, so_com_afinidade=1)),
    194: ("Sangue Fervente",
          usa(0, soma("AGI", 1, condicao="machucado"), soma("AGI", 1, condicao="machucado", so_com_afinidade=1),
              nome="Agilidade"),
          usa(0, soma("FOR", 1, condicao="machucado"), soma("FOR", 1, condicao="machucado", so_com_afinidade=1),
              nome="Força")),
    195: ("Sangue Vivo",
          usa(0, soma("cura_acelerada", 2, condicao="machucado"),
              soma("cura_acelerada", 3, condicao="machucado", so_com_afinidade=1), duracao="cena", uma_vez_por="cena")),
    196: ("Espreitar da Besta", soma("Furtividade", 5), soma("Furtividade", 5, so_com_afinidade=1),
          pode_usar_pericia("Atletismo", "Furtividade", situacao="em perseguições, se for o caçador")),
    197: ("Instintos Sanguinários",
          soma(TESTES_DE_RESISTENCIA, 5, so_com_afinidade=1, situacao="contra armadilhas")),
    # ---------------------------------------------------- Trilhas: combatente
    198: ("A Favorita", soma("categoria_item", -1, condicao=FAVORITA)),
    199: ("Técnica Secreta", soma("categoria_item", -1, condicao=FAVORITA),
          usa(2, duracao="teste", nome="Amplo"),
          usa(2, soma("multiplicador", 1, condicao=FAVORITA), duracao="teste", nome="Destruidor")),
    200: ("Técnica Sublime",
          usa(2, soma("margem", 2, condicao=FAVORITA), duracao="teste", nome="Letal"),
          usa(4, soma("margem", 5, condicao=FAVORITA), duracao="teste", nome="Letal, duas vezes"),
          usa(2, soma("ignora_rd", 5, condicao=FAVORITA), duracao="teste", nome="Perfurante")),
    201: ("Máquina de Matar", soma("categoria_item", -1, condicao=FAVORITA),
          soma("margem", 2, condicao=FAVORITA), soma("dados_arma", 1, condicao=FAVORITA)),
    202: ("Inspirar Confiança", usa(2, acao="reação")),
    203: ("Estrategista", usa(1, acao="padrão", adicional=(1, "alvo adicional"))),
    204: ("Brecha na Guarda", usa(2, acao="reação", uma_vez_por="rodada")),
    205: ("Oficial Comandante", usa(5, acao="padrão")),
    206: ("Técnica Letal", soma("margem", 2, condicao=CORPO)),
    207: ("Revidar", usa(2, acao="reação")),
    208: ("Força Opressora", usa(1, acao="livre", nome="Derrubar ou empurrar"),
          usa(1, nome="Atacar o alvo caído")),
    209: ("Potência Máxima", multiplica("ataque_ou_dano", 2, condicao=CORPO)),
    210: ("Iniciativa Aprimorada", soma("Iniciativa", 5)),
    211: ("Ataque Extra", usa(2, uma_vez_por="rodada")),
    212: ("Surto de Adrenalina", usa(5, uma_vez_por="rodada")),
    214: ("Casca Grossa", soma("pv_max", 1, a_cada=CADA_5), soma("rd_bloqueio", mais_atributo="VIG")),
    215: ("Cai Dentro", usa(1, acao="reação")),
    216: ("Duro de Matar",
          usa(2, divide("dano_recebido", 2, situacao="dano não paranormal"), acao="reação", nome="Dano comum"),
          usa(2, divide("dano_recebido", 2, situacao="dano paranormal"), acao="reação", nome="Dano paranormal",
              a_partir_do_nex=85)),
    217: ("Inquebrável", soma("defesa", 5, condicao="machucado"), resiste("todos", 5, condicao="machucado")),
    218: ("Carteirada", treina("pericia", escolha=1)),
    219: ("O Sorriso", soma(("Diplomacia", "Enganação"), 2), usa(2, nome="Rolar de novo"),
          usa(0, uma_vez_por="cena", nome="Acalmar a si mesmo")),
    220: ("Método Investigativo", soma("urgencia", 1), usa(2, adicional=(2, "uso anterior na cena"))),
    221: ("Multifacetado", usa(0, custo_san=5, duracao="cena", uma_vez_por="cena")),
    222: ("Rastrear o Paranormal", treina("Sobrevivência"),
          pode_usar_pericia("Ocultismo", "Sobrevivência", situacao="para identificar criaturas"),
          pode_usar_pericia(("Investigação", "Percepção"), "Sobrevivência",
                            situacao="para encontrar rastros, pistas e criaturas paranormais")),
    223: ("Estudar Fraquezas",
          usa(0, soma("pericias_todas", 1, situacao="contra a criatura estudada, por pista"),
              acao="interlúdio", duracao="missão")),
    224: ("Atacar das Sombras", soma("visibilidade", -1, situacao="no início de cenas de furtividade")),
    225: ("Estudar a Presa", dado("pericias_todas", 1, situacao="contra a presa"),
          soma(("margem", "multiplicador"), 1, situacao="contra a presa"),
          resiste("todos", 5, situacao="contra a presa")),
    226: ("Ser Amaldiçoado", treina("Ocultismo"), monstruoso_resiste(), monstruoso_penaliza(),
          ritualistico(soma, "dano", mais_atributo="VIG", elemento_da_afinidade="Sangue", situacao="em contra-ataques"),
          ritualistico(soma, "pv_max", mais_atributo="FOR", elemento_da_afinidade="Morte"),
          ritualistico(soma, "defesa", mais_atributo="INT", elemento_da_afinidade="Conhecimento"),
          ritualistico(soma, "rd_bloqueio", mais_atributo="AGI", elemento_da_afinidade="Energia")),
    227: ("Ser Macabro", monstruoso_resiste(), monstruoso_penaliza(),
          ritualistico(pode_usar_atributo, "pe_max", "FOR", elemento_da_afinidade="Sangue"),
          ritualistico(pode_usar_atributo, "pe_max", "VIG", elemento_da_afinidade="Morte"),
          ritualistico(dado, "Intimidação", 1, elemento_da_afinidade="Morte"),
          ritualistico(soma, "INT", 1, elemento_da_afinidade="Conhecimento"),
          ritualistico(pode_usar_atributo, ("Enganação", "pe_max"), "INT", elemento_da_afinidade="Conhecimento"),
          ritualistico(pode_usar_atributo, "pe_max", "AGI", elemento_da_afinidade="Energia"),
          usa(1, ritualistico(soma, "pv", mais_dados="1d8"), acao="movimento", elemento_da_afinidade="Sangue",
              adicional=(1, "repetir o efeito"), nome="Recuperar PV"),
          usa(1, ritualistico(soma, "dano", mais_dados="1d6", tipo_de_dano="Energia"), elemento_da_afinidade="Energia",
              adicional=(1, "repetir o efeito"), nome="Dano de Energia")),
    228: ("Ser Assustador", monstruoso_resiste(), soma("PRE", -1),
          ritualistico(soma, "pe", 2, elemento_da_afinidade="Morte", situacao="ao fazer um crítico ou reduzir um inimigo a 0 PV"),
          ritualistico(resiste, "químico", 15, elemento_da_afinidade="Energia"),
          usa(1, uma_vez_por="rodada", elemento_da_afinidade="Sangue", nome="Atacar com a mordida"),
          usa(0, duracao="cena", elemento_da_afinidade="Conhecimento", nome="Esquecer uma perícia"),
          usa(0, soma("pe", mais_dados="1d4"), acao="movimento", elemento_da_afinidade="Energia", nome="Drenar fonte portátil"),
          usa(0, soma("pe", mais_dados="2d4"), acao="movimento", elemento_da_afinidade="Energia", nome="Drenar fonte grande"),
          usa(0, soma("pe", mais_dados="4d4"), acao="movimento", elemento_da_afinidade="Energia",
              nome="Drenar fonte do tamanho de uma casa")),
    229: ("Ser Aterrorizante", monstruoso_resiste(),
          ritualistico(resiste, "químico", 5, elemento_da_afinidade="Energia"),
          soma("INT", -1, elemento_da_afinidade="Sangue"), soma("FOR", 1, elemento_da_afinidade="Sangue"),
          soma("PRE", -1, elemento_da_afinidade="Morte"), soma("VIG", 1, elemento_da_afinidade="Morte"),
          soma("FOR", -1, elemento_da_afinidade="Conhecimento"), soma("INT", 1, elemento_da_afinidade="Conhecimento"),
          soma("FOR", -1, elemento_da_afinidade="Energia"), soma("AGI", 1, elemento_da_afinidade="Energia"),
          soma("pv", 5, elemento_da_afinidade="Sangue", situacao="ao causar dano com a mordida"),
          define("deslocamento", 12, elemento_da_afinidade="Energia")),
    # -------------------------------------------------- Trilhas: especialista
    230: ("Mira de Elite", concede("prof_balas_longas"),
          soma("dano", mais_atributo="INT", condicao="arma_de_balas_longas")),
    231: ("Disparo Letal", usa(1, soma("margem", 2, situacao="no próximo ataque"), duracao="rodada")),
    232: ("Disparo Impactante", usa(2)),
    234: ("Ataque Furtivo",
          usa(1, soma("dano", mais_dados="1d6"), soma("dano", mais_dados="1d6", a_partir_do_nex=40),
              soma("dano", mais_dados="1d6", a_partir_do_nex=65), soma("dano", mais_dados="1d6", a_partir_do_nex=99),
              duracao="teste", uma_vez_por="rodada")),
    235: ("Gatuno", soma(("Atletismo", "Crime"), 5)),
    236: ("Assassinar", usa(3, acao="movimento", duracao="rodada")),
    237: ("Sombra Fugaz", usa(3)),
    238: ("Paramédico", *(
        usa(pe, soma("pv", mais_dados=dados, afeta="alvo"), acao="padrão", nome=f"Curar {dados}", a_partir_do_nex=nex)
        for pe, dados, nex in ((2, "2d10", None), (3, "3d10", 40), (4, "4d10", 65), (5, "5d10", 99)))),
    239: ("Equipe de Trauma", usa(2, acao="padrão")),
    240: ("Resgate", usa(0, acao="livre", uma_vez_por="rodada"),
          soma("defesa", 5, afeta="você e aliados", situacao="você e o aliado, ao curar ou remover condição dele")),
    241: ("Reanimação", usa(10, acao="completa", uma_vez_por="cena")),
    242: ("Eloquência", usa(1, acao="completa", adicional=(1, "alvo adicional"))),
    243: ("Discurso Motivador",
          usa(4, dado("pericias_todas", 1, afeta="você e aliados"), acao="padrão", duracao="cena", nome="+1 dado"),
          usa(8, dado("pericias_todas", 2, afeta="você e aliados"), acao="padrão", duracao="cena", nome="+2 dados", a_partir_do_nex=65)),
    244: ("Eu Conheço um Cara", usa(0, uma_vez_por="missão")),
    245: ("Truque de Mestre", usa(5)),
    246: ("Inventário Otimizado", soma("forca_carga", mais_atributo="INT")),
    247: ("Remendão", usa(1, acao="completa", duracao="cena"),
          soma("categoria_item", -1, condicao="equipamento_geral")),
    248: ("Improvisar", usa(2, acao="completa", duracao="cena", adicional=(2, "categoria do item"))),
    249: ("Preparado para Tudo", usa(0, acao="movimento", adicional=(3, "categoria do item"))),
    250: ("Conhecimento Prático",
          usa(2, pode_usar_atributo("pericias_todas", "INT", situacao="exceto Luta e Pontaria"), duracao="teste")),
    251: ("Leitor Contumaz", usa(2, soma("dados_ler", 1), duracao="teste")),
    252: ("Rato de Biblioteca", usa(0, uma_vez_por="cena")),
    253: ("A Força do Saber", soma("INT", 1), soma("pe_max", mais_atributo="INT"),
          pode_usar_atributo("pericia", "INT", escolha=1)),
    254: ("Soluções Improvisadas", usa(2)),
    255: ("Fuga Obstinada", dado("pericias_todas", 1, situacao="para fugir de um inimigo")),
    256: ("Determinação Inquestionável", usa(5, acao="padrão", uma_vez_por="cena")),
    257: ("Só Mais um Passo...", usa(5, uma_vez_por="rodada")),
    258: ("Mascate", grau_minimo("Profissão", 1), soma("carga", 5)),
    260: ("Laboratório de Campo", treina("Profissão", 5)),
    261: ("Achado Conveniente", usa(5, acao="completa", duracao="cena")),
    # ----------------------------------------------------- Trilhas: ocultista
    262: ("Ampliar Ritual", usa(2)),
    263: ("Acelerar Ritual", usa(4, acao="livre", uma_vez_por="rodada")),
    264: ("Anular Ritual", usa(None)),
    267: ("Abraçar a Dor", usa(2, divide("dano_recebido", 2, situacao="dano não paranormal"), acao="reação")),
    272: ("Rituais Eficientes", soma("dt_rituais", 5)),
    274: ("Mente Sã", soma(TESTES_DE_RESISTENCIA, 5, situacao="contra efeitos paranormais")),
    275: ("Presença Poderosa", soma("limite_pe_rituais", mais_atributo="PRE")),
    276: ("Inabalável", resiste(("mental", "paranormal"), 10)),
    278: ("Lâmina Maldita", usa(1, acao="movimento"),
          pode_usar_pericia(("Luta", "Pontaria"), "Ocultismo", situacao="com a arma amaldiçoada pelo ritual")),
    279: ("Gladiador Paranormal",
          soma("pe_temporarios", 2, situacao="ao acertar um ataque corpo a corpo em um inimigo")),
    280: ("Conjuração Marcial", usa(2, acao="livre", uma_vez_por="rodada")),
    282: ("Revelação do Mal", treina("Religião"), pode_usar_pericia("Ocultismo", "Religião"),
          pode_usar_pericia(("Investigação", "Percepção"), "Religião",
                            situacao="para encontrar seres, rastros ou pistas paranormais")),
    283: ("Poder da Fé", grau_minimo("Religião", 2),
          dado("Religião", 1, situacao="se já era veterano ao receber este poder"),
          usa(2, pode_usar_pericia(TESTES_DE_RESISTENCIA, "Religião", situacao="ao repetir um teste que falhou"),
              duracao="teste")),
    284: ("Parareligiosidade", usa(2)),
    285: ("Chagas da Resistência", usa(0, define("san", 1), custo_pv=10)),
    287: ("As Sombras Dentro de Mim",
          usa(2, dado(("Acrobacia", "Atletismo", "Furtividade"), 1),
              soma("visibilidade", -1, situacao="se ela aumentar nessa rodada"), duracao="rodada")),
    288: ("Ele Me Ensina", outro_poder()),
    289: ("Tornamo-nos Um",
          usa(6, soma("pv", 50), uma_vez_por="rodada", duracao="rodada", elemento_da_afinidade="Sangue", nome="Presente da Obsessão"),
          usa(6, uma_vez_por="rodada", elemento_da_afinidade="Morte", nome="Presente do Tempo"),
          usa(6, duracao="cena", uma_vez_por="cena", elemento_da_afinidade="Conhecimento", nome="Presente do Saber"),
          usa(6, uma_vez_por="rodada", elemento_da_afinidade="Energia", nome="Presente do Espaço")),
    290: ("Terapia", pode_usar_pericia("Diplomacia", "Profissão", situacao="com Profissão (psicólogo)"),
          usa(2, pode_usar_pericia(TESTES_DE_RESISTENCIA, "Profissão", afeta="você e aliados",
                                   situacao="contra dano mental, com Profissão (psicólogo)"),
              duracao="teste", uma_vez_por="rodada")),
    291: ("Palavras-chave", usa(1, soma("san", 1, afeta="alvo", tipo_de_ser="pessoa"), adicional=(1, "repetir o efeito"))),
    292: ("Reprogramação Mental", usa(5, acao="interlúdio", duracao="interlúdio")),
    293: ("A Sanidade Está Lá Fora", usa(5, acao="movimento")),
    # -------------------------------------------------- Trilhas: sobrevivente
    294: ("Durão", soma("pv_max", 4), soma("pv_max", 2, a_partir_do_estagio=3)),
    295: ("Pancada Forte", usa(1, dado("ataque", 1), duracao="teste")),
    296: ("Esperto", grau_minimo("pericia", 1, escolha=1)),
    297: ("Entendido", usa(1, soma("pericia", mais_dados="1d4", escolha=1), soma("pericia", mais_dados="1d4", escolha=2),
                           duracao="teste")),
    298: ("Esotérico", usa(1, acao="padrão")),
    # ------------------------------------------------------- Alterações por NEX
    300: ("Alteração: NEX 25%", soma("Ocultismo", 2, condicao="treinado_na_pericia"), soma("pericia", -5, escolha=1)),
    301: ("Alteração: NEX 35%", soma("pe_max", mais_atributo="escolhido"), soma("pericia", -5, escolha=1)),
    302: ("Alteração de Sangue: NEX 60%", dado("Sobrevivência", 1)),
    303: ("Alteração de Sangue: NEX 75%", dado(("Ciências", "Medicina", "Tecnologia"), -1)),
    # As penalidades somam com as da alteração anterior: –1 e –1 dão –2.
    304: ("Alteração de Sangue: NEX 90%", dado(("Ciências", "Medicina", "Tecnologia"), -1),
          usa(2, nome="Eliminar penalidades de Sangue, ao conjurar Forma Monstruosa")),
    305: ("Alteração de Morte: NEX 60%", dado(("Iniciativa", "Reflexos"), 1), dado(("Diplomacia", "Intuição"), -1)),
    306: ("Alteração de Morte: NEX 75%", dado(("Diplomacia", "Intuição"), -1), dado(("Enganação", "Intimidação"), -2)),
    311: ("Alteração de Energia: NEX 60%", dado("testes_pre", -1, situacao=RUIDO)),
    312: ("Alteração de Energia: NEX 75%", dado("testes_pre", -1, situacao=RUIDO)),
    313: ("Alteração de Energia: NEX 90%", dado("testes_pre", -1, situacao=RUIDO),
          soma("dt_rituais", 2, situacao="ao digitar o ritual em um dispositivo eletrônico")),
}
