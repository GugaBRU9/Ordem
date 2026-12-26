"""O que cada poder pede para o jogador escolher ao recebê-lo.

Cada linha é (escolha, regra). Escolhas que se repetem a cada uso, como o atributo
de Sangue Fervente, não entram aqui. O elemento de Ser Amaldiçoado também não: ele
é o mesmo da afinidade, e fica na ficha. Os rituais que Aprender Ritual, Iniciado e
outros ensinam também não: cada um é uma linha em personagem_rituais.
"""

SEM_ATAQUE = "exceto Luta e Pontaria"
TREINADA = "em que você é treinado, exceto Luta e Pontaria"

ESCOLHAS = {
    11: [("perícia 1", SEM_ATAQUE)],
    17: [("perícia 1", f"{SEM_ATAQUE}, com aprovação do mestre"), ("perícia 2", f"{SEM_ATAQUE}, com aprovação do mestre")],
    19: [("outra", "o tipo do aliado")],
    48: [("item", "exceto armas")],
    55: [("arma", "simples ou tática que sirva de ferramenta na sua profissão, a critério do mestre")],
    65: [("perícia 1", "com aprovação do mestre"), ("outra", "o tipo do aliado, a partir de NEX 35%")],
    68: [("outra", "o personagem que é seu melhor amigo")],
    72: [("perícia 1", "originalmente de Força, Agilidade ou Vigor")],
    75: [("ritual", "de 1º círculo; pode trocar no início de cada missão")],
    76: [("outra", "seu número da sorte, de 1 a 6")],
    86: [("perícia 1", "veterano só a partir de NEX 35%, e expert a partir de NEX 70%"),
         ("perícia 2", "veterano só a partir de NEX 35%, e expert a partir de NEX 70%")],
    115: [("item", "exceto armas")],
    137: [("elemento", None)],
    138: [("item", "paranormal")],
    144: [("elemento", "o mesmo de Especialista em Elemento")],
    146: [("ritual", "que você conhece")],
    159: [("perícia 1", TREINADA), ("perícia 2", TREINADA)],
    162: [("atributo", "até o máximo de 5")],
    166: [("atributo", "até o máximo de 3")],
    167: [("outra", "o perigo paranormal que já enfrentou, com o elemento")],
    169: [("elemento", None)],
    198: [("arma", None)],
    218: [("perícia 1", "Diplomacia ou Enganação")],
    253: [("perícia 1", "que passa a usar Intelecto")],
    278: [("elemento", "de Amaldiçoar Arma")],
    296: [("perícia 1", "em que você ainda não é treinado")],
    297: [("perícia 1", TREINADA), ("perícia 2", TREINADA)],
    300: [("perícia 1", "Diplomacia, Enganação ou Intimidação")],
    301: [("atributo", "exceto Presença"), ("perícia 1", "Atletismo, Fortitude ou Reflexos")],
}
