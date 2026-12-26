"""Habilidades de classe: recebidas automaticamente, sem escolher entre poderes.

Qual classe dá cada uma, e quando, está em classes.py.
"""

PODERES = [
    dict(id=157, nome="Ataque Especial",
         descricao="Quando faz um ataque, você pode gastar 2 PE para receber +5 no teste de ataque ou na rolagem de dano. O máximo aumenta para 3 PE (+10) em NEX 25%, 4 PE (+15) em NEX 55% e 5 PE (+20) em NEX 85%. Cada +5 pode ir para o ataque ou para o dano."),
    dict(id=158, nome="Eclético",
         descricao="Quando faz um teste de uma perícia, você pode gastar 2 PE para receber os benefícios de ser treinado nela."),
    dict(id=159, nome="Perito",
         descricao="Escolha duas perícias nas quais é treinado, exceto Luta e Pontaria. Em testes delas, você pode gastar 2 PE para somar +1d6. O máximo aumenta para 3 PE (+1d8) em NEX 25%, 4 PE (+1d10) em NEX 55% e 5 PE (+1d12) em NEX 85%."),
    dict(id=160, nome="Engenhosidade",
         descricao="Ao usar Eclético, você pode gastar +2 PE para receber os benefícios de ser veterano na perícia. Em NEX 75%, pode gastar +4 PE para receber os de ser expert."),
    dict(id=161, nome="Escolhido pelo Outro Lado",
         descricao="Você pode lançar rituais de 1º círculo, e de 2º em NEX 25%, 3º em NEX 55% e 4º em NEX 85%. Começa com três rituais de 1º círculo e aprende mais um, de qualquer círculo que possa lançar, a cada avanço de NEX. Eles não contam no limite de rituais conhecidos."),
    dict(id=162, nome="Aumento de Atributo",
         descricao="Aumente um atributo à sua escolha em +1, até o máximo de 5. Você recebe esta habilidade em NEX 20%, 50%, 80% e 95%."),
    dict(id=163, nome="Grau de Treinamento",
         descricao="Aumente em um o grau de treinamento de algumas perícias treinadas: 2 + Intelecto para combatente, 5 + Intelecto para especialista e 3 + Intelecto para ocultista. Você recebe esta habilidade em NEX 35% e 70%."),
    dict(id=164, nome="Versatilidade",
         descricao="Escolha entre receber um poder da sua classe ou o primeiro poder de uma trilha dela que não seja a sua."),
    dict(id=165, nome="Empenho",
         descricao="Quando faz um teste de perícia, você pode gastar 1 PE para receber +2 nele."),
    dict(id=166, nome="Aumento de Atributo",
         descricao="Aumente um atributo à sua escolha em +1, até o máximo de 3."),
    dict(id=167, nome="Cicatrizado",
         descricao="Escolha um tipo de perigo paranormal que já enfrentou, de um elemento específico. Você sofre –1 dado em testes de resistência contra ele. Uma vez por sessão, como reação, pode sacrificar 1 PV permanente para ignorar um dano mental ou gasto de PE, ou 1 PE permanente para reduzir um dano físico à metade."),
]
