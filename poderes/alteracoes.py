"""Alterações: o que o NEX faz ao corpo e à mente na regra de nível e NEX separados.

Só valem com essa regra, ou para quem segue a trilha Monstruoso. As que têm
elemento valem para quem tem afinidade com ele. São cumulativas.
"""

PODERES = [
    dict(id=300, nome="Alteração: NEX 25%", nex=25,
         descricao="Você pode usar Ocultismo sem ser treinado; se for, recebe +2 nela. Sofre –5 em uma perícia à sua escolha entre Diplomacia, Enganação e Intimidação."),
    dict(id=301, nome="Alteração: NEX 35%", nex=35,
         descricao="Escolha um atributo, exceto Presença, e some-o no seu total de PE. Sofre –5 em uma perícia à sua escolha entre Atletismo, Fortitude e Reflexos."),
    # Sangue
    dict(id=302, nome="Alteração de Sangue: NEX 60%", nex=60, elemento="Sangue",
         descricao="Você recebe +1 dado em Sobrevivência e fica imune a calor e frio extremos. Não pode mais escolher 10 em testes."),
    dict(id=303, nome="Alteração de Sangue: NEX 75%", nex=75, elemento="Sangue",
         descricao="Você pode conjurar Aprimorar Físico, só em si mesmo; se já conhece o ritual, ele custa –1 PE quando o alvo é você. Sofre –1 dado em Ciências, Medicina e Tecnologia."),
    dict(id=304, nome="Alteração de Sangue: NEX 90%", nex=90, elemento="Sangue",
         descricao="A penalidade em Ciências, Medicina e Tecnologia aumenta para –2 dados. Você pode conjurar Forma Monstruosa; se já conhece o ritual, ele custa –1 PE. Ao conjurá-lo, pode gastar +2 PE para eliminar, enquanto ele durar, as penalidades das suas alterações de Sangue."),
    # Morte
    dict(id=305, nome="Alteração de Morte: NEX 60%", nex=60, elemento="Morte",
         descricao="Você recebe +1 dado em Iniciativa e Reflexos, mas sofre –1 dado em Diplomacia e Intuição."),
    dict(id=306, nome="Alteração de Morte: NEX 75%", nex=75, elemento="Morte",
         descricao="Você pode conjurar Velocidade Mortal; se já conhece o ritual, ele custa –1 PE. A penalidade em Diplomacia e Intuição aumenta para –2 dados e passa a valer também para Enganação e Intimidação."),
    dict(id=307, nome="Alteração de Morte: NEX 90%", nex=90, elemento="Morte",
         descricao="Você não pode ser surpreendido. Em cenas com rodadas, pode esperar que os seres com Iniciativa menor declarem suas ações e façam os testes delas antes de decidir as suas. Na primeira vez em que interage socialmente com alguém em uma cena, perde 3 PE."),
    # Conhecimento
    dict(id=308, nome="Alteração de Conhecimento: NEX 60%", nex=60, elemento="Conhecimento",
         descricao="Você enxerga auras paranormais, como no efeito básico de Terceiro Olho; se já conhece o ritual, ele custa –1 PE. Fica permanentemente ofuscado."),
    dict(id=309, nome="Alteração de Conhecimento: NEX 75%", nex=75, elemento="Conhecimento",
         descricao="Você percebe perigos, como no efeito básico de Detecção de Ameaças; se já conhece o ritual, ele custa –1 PE. As penalidades por estar ofuscado aumentam para –2 dados."),
    dict(id=310, nome="Alteração de Conhecimento: NEX 90%", nex=90, elemento="Conhecimento",
         descricao="Fora da escuridão, você fica cego em vez de ofuscado. Pode conjurar Vidência, sem precisar de uma superfície reflexiva; se já conhece o ritual, ele custa –1 PE."),
    # Energia
    dict(id=311, nome="Alteração de Energia: NEX 60%", nex=60, elemento="Energia",
         descricao="Você pode conjurar Coincidência Forçada; se já conhece o ritual, ele custa –1 PE. No início de cada cena, role 1d6, com efeito até o fim dela. 1: –1 dado em testes de Presença e de suas perícias, exceto Vontade. 2: uma vez na cena, o mestre disputa par ou ímpar e, se vencer, troca o alvo de uma ação sua. 3: o mestre define um tique; ao esquecê-lo quando descreve uma ação, você perde 1 de Sanidade. 4: fica confuso por 1 rodada. 5: o mestre anota o resultado de 1d20; sempre que um d20 seu der esse número, você e as criaturas em alcance curto sofrem 1d6 de dano de Energia. 6: nada."),
    dict(id=312, nome="Alteração de Energia: NEX 75%", nex=75, elemento="Energia",
         descricao="Você pode conjurar Tela de Ruído; se já conhece o ritual, ele custa –1 PE. O 1d6 do início da cena piora: –2 dados, dois usos pelo mestre, 2 de Sanidade, 2 rodadas ou dois números anotados."),
    dict(id=313, nome="Alteração de Energia: NEX 90%", nex=90, elemento="Energia",
         descricao="Você pode conjurar Salto Fantasma; se já conhece o ritual, ele custa –1 PE. Não precisa falar para conjurar rituais e, se digitar o ritual em um dispositivo eletrônico, a DT dele aumenta em +2. O 1d6 do início da cena piora: –3 dados, três usos pelo mestre, 3 de Sanidade, 3 rodadas ou três números anotados."),
]
