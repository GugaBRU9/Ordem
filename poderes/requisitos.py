"""Pré-requisitos dos poderes, pelo ID do poder.

Tudo que está na lista do poder precisa valer ao mesmo tempo. Cada função diz
onde o requisito vai parar no banco:

    atributo(...)             tabela requisito_atributos
    treinado(...)             tabela requisito_pericias
    treinado_na_escolhida()   tabela requisito_pericias, sem perícia fixa
    poder(...)                tabela requisito_poderes
    nex(...)                  coluna nex_minimo de poderes
    poderes_do_elemento(...)  coluna poderes_do_elemento_minimo de poderes
"""

from cadastrar_pericias import PERICIAS

ID_PERICIA = {nome: id_ for id_, nome, *_ in PERICIAS}
GRAUS = {"treinado": 1, "veterano": 2, "expert": 3}


def atributo(sigla, valor_minimo):
    """O atributo precisa ser pelo menos esse valor."""
    return {"tabela": "requisito_atributos", "atributo": sigla, "valor_minimo": valor_minimo}


def treinado(pericia, ou=None, grau="treinado"):
    """Pelo menos esse grau na perícia, ou na outra, se houver."""
    return {"tabela": "requisito_pericias", "pericia_id": ID_PERICIA[pericia],
            "ou_pericia_id": ID_PERICIA[ou] if ou else None, "grau_minimo": GRAUS[grau]}


def treinado_na_escolhida():
    """Treinado na perícia que o jogador escolher ao pegar o poder (Foco em Perícia)."""
    return {"tabela": "requisito_pericias", "pericia_id": None, "ou_pericia_id": None, "grau_minimo": 1}


def poder(id_, mesma_escolha=False):
    """Já ter o outro poder; com mesma_escolha, pego com a mesma escolha (Mestre em Elemento)."""
    return {"tabela": "requisito_poderes", "poder_exigido_id": id_, "mesma_escolha": int(mesma_escolha)}


def nex(minimo):
    return {"coluna": "nex_minimo", "valor": minimo}


def poderes_do_elemento(quantidade):
    """Já ter essa quantidade de outros poderes do mesmo elemento deste."""
    return {"coluna": "poderes_do_elemento_minimo", "valor": quantidade}


REQUISITOS = {
    1: [atributo("AGI", 2)],                                              # Acrobático
    3: [atributo("AGI", 2)],                                              # Ás do Volante
    4: [atributo("FOR", 2)],                                              # Atlético
    5: [atributo("PRE", 2)],                                              # Atraente
    6: [atributo("AGI", 3), treinado("Luta", ou="Pontaria")],             # Combater com Duas Armas
    7: [atributo("AGI", 2)],                                              # Dedos Ágeis
    8: [atributo("PRE", 2)],                                              # Detector de Mentiras
    9: [atributo("INT", 2)],                                              # Especialista em Emergências
    11: [treinado_na_escolhida()],                                        # Foco em Perícia
    12: [atributo("INT", 2)],                                             # Informado
    13: [atributo("FOR", 2)],                                             # Interrogador
    14: [atributo("INT", 2)],                                             # Inventário Organizado
    15: [atributo("PRE", 2)],                                             # Mentiroso Nato
    16: [atributo("INT", 2)],                                             # Observador
    17: [atributo("PRE", 2)],                                             # Pai de Pet
    18: [atributo("PRE", 2)],                                             # Palavras de Devoção
    19: [treinado("Diplomacia"), nex(30)],                                # Parceiro
    20: [atributo("INT", 2)],                                             # Pensamento Tático
    21: [atributo("INT", 2)],                                             # Personalidade Esotérica
    22: [atributo("PRE", 2)],                                             # Persuasivo
    23: [atributo("INT", 2)],                                             # Pesquisador Científico
    24: [atributo("AGI", 2)],                                             # Proativo
    26: [atributo("INT", 3)],                                             # Racionalidade Inflexível
    27: [atributo("INT", 2)],                                             # Rato de Computador
    28: [atributo("AGI", 2)],                                             # Resposta Rápida
    29: [treinado("Iniciativa")],                                         # Saque Rápido
    30: [atributo("PRE", 2)],                                             # Sentidos Aguçados
    31: [atributo("INT", 2)],                                             # Sobrevivencialista
    32: [atributo("AGI", 2)],                                             # Sorrateiro
    33: [atributo("PRE", 2)],                                             # Talentoso
    34: [atributo("PRE", 2)],                                             # Teimosia Obstinada
    35: [atributo("VIG", 2)],                                             # Tenacidade
    36: [treinado("Pontaria")],                                           # Tiro Certeiro
    37: [atributo("VIG", 2)],                                             # Vitalidade Reforçada
    38: [atributo("PRE", 2)],                                             # Vontade Inabalável
    87: [atributo("FOR", 2)],                                             # Armamento Pesado
    89: [atributo("INT", 2)],                                             # Combate Defensivo
    90: [atributo("FOR", 2), treinado("Luta")],                           # Golpe Demolidor
    94: [nex(30)],                                                        # Proteção Pesada
    95: [atributo("AGI", 2)],                                             # Reflexos Defensivos
    96: [nex(60)],                                                        # Segurar o Gatilho
    97: [atributo("INT", 2), treinado("Percepção"), treinado("Tática")],  # Sentido Tático
    98: [poder(94)],                                                      # Tanque de Guerra
    102: [treinado("Luta", ou="Pontaria")],                               # Ciente das Cicatrizes
    105: [treinado("Intuição")],                                          # Instinto de Fuga
    106: [atributo("VIG", 2)],                                            # Mochileiro
    108: [treinado("Atletismo")],                                         # Sacrificar os Joelhos
    112: [atributo("INT", 2)],                                            # Conhecimento Aplicado
    113: [treinado("Tecnologia")],                                        # Hacker
    114: [atributo("AGI", 3), treinado("Crime")],                         # Mãos Rápidas
    116: [treinado("Atletismo")],                                         # Movimento Tático
    124: [treinado("Crime")],                                             # Contatos Oportunos
    125: [atributo("PRE", 2), treinado("Enganação")],                     # Disfarce Sutil
    127: [nex(30)],                                                       # Especialista Diletante
    129: [treinado("Intuição")],                                          # Leitura Fria
    130: [treinado("Furtividade")],                                       # Mãos Firmes
    132: [atributo("INT", 1)],                                            # Remoer Memórias
    133: [treinado("Investigação")],                                      # Resistir à Pressão
    139: [nex(60)],                                                       # Fluxo de Poder
    144: [poder(137, mesma_escolha=True), nex(45)],                       # Mestre em Elemento
    145: [atributo("INT", 2)],                                            # Ritual Potente
    149: [atributo("INT", 3)],                                            # Domínio Esotérico
    151: [atributo("VIG", 2)],                                            # Minha Dor me Impulsiona
    153: [atributo("PRE", 1)],                                            # Olhar Sinistro
    155: [atributo("PRE", 2)],                                            # Sincronia Paranormal
    170: [poderes_do_elemento(1)],                                        # Expansão de Conhecimento
    172: [poderes_do_elemento(1)],                                        # Precognição
    176: [poderes_do_elemento(1)],                                        # Apatia Herege
    178: [poderes_do_elemento(1)],                                        # Campo Protetor
    180: [poderes_do_elemento(1)],                                        # Golpe de Sorte
    181: [poderes_do_elemento(1)],                                        # Manipular Entropia
    182: [poderes_do_elemento(1)],                                        # Conexão Empática
    185: [poderes_do_elemento(1)],                                        # Escapar da Morte
    188: [poderes_do_elemento(2)],                                        # Surto Temporal
    191: [poderes_do_elemento(2)],                                        # Anatomia Insana
    194: [poderes_do_elemento(2)],                                        # Sangue Fervente
    195: [poderes_do_elemento(1)],                                        # Sangue Vivo
}
