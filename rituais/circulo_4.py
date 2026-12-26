"""Rituais de 4º círculo. O formato está explicado em formato.py."""

from rituais.formato import basica, dado, dano, muda, pv_temporarios, ritual, soma

CORPO_A_CORPO = "corpo a corpo"
RESISTENCIAS = ("Fortitude", "Reflexos", "Vontade")

RITUAIS = [
    ritual(1, "Alterar Destino", 4, "Energia",
           "Você vê o futuro próximo e escolhe a melhor possibilidade.",
           basica("reação", "pessoal", "você", "instantânea",
                  "Você recebe +15 em um teste de resistência ou na Defesa contra um ataque.",
                  soma(RESISTENCIAS, 15, opcao="Teste de resistência", situacao="em um só teste"),
                  soma("defesa", 15, opcao="Defesa", situacao="contra um só ataque")),
           None,
           muda(5, "O alvo recebe +15 em um teste de resistência ou na Defesa contra um ataque.",
                alcance="curto", em_que="1 aliado")),

    ritual(10, "Canalizar o Medo", 4, "Medo",
           "Você empresta um ritual seu para outra pessoa.",
           basica("padrão", "toque", "1 pessoa", "especial",
                  "Escolha um ritual de até 3º círculo que você conheça. O alvo pode conjurá-lo uma vez na forma básica, sem "
                  "gastar PE, ou pagar só o adicional de uma forma avançada. Dura até o alvo conjurar e, até lá, seus PE "
                  "máximos diminuem no valor do custo do ritual.")),

    ritual(11, "Capturar o Coração", 4, "Sangue",
           "O alvo desenvolve uma paixão obcecada por você.",
           basica("padrão", "curto", "1 pessoa", "cena",
                  "No início de cada turno, o alvo faz um teste de Vontade. Se falhar, age naquele turno para ajudar você como "
                  "puder, mesmo contra os amigos. Dois sucessos seguidos encerram o efeito.",
                  resistencia=("Vontade", "parcial"))),

    ritual(17, "Conhecendo o Medo", 4, "Medo",
           "O alvo encara o medo absoluto.",
           basica("padrão", "toque", "1 pessoa", "instantânea",
                  "Se falhar no teste, a Sanidade do alvo cai a 0 e ele fica enlouquecendo. Se passar, sofre 10d6 de dano "
                  "mental e fica apavorado por 1 rodada. Quem ficar insano por este ritual vira uma criatura paranormal, a "
                  "critério do mestre.", dano("10d6", "mental", resultado="passou"), resistencia=("Vontade", "parcial"))),

    ritual(21, "Controle Mental", 4, "Conhecimento",
           "Você domina a mente do alvo.",
           basica("padrão", "médio", "1 pessoa ou animal", "sustentada",
                  "O alvo obedece a todos os seus comandos, exceto ordens suicidas. No fim de cada turno, ele refaz o teste para "
                  "se livrar. Quem passa no teste fica pasmo por 1 rodada (uma vez por cena).",
                  resistencia=("Vontade", "parcial")),
           muda(5, "Como a básica, em cada alvo.", em_que="até 5 pessoas ou animais"),
           muda(10, "Como a básica, em cada alvo.", em_que="até 10 pessoas ou animais", afinidade=True)),

    ritual(23, "Convocar o Algoz", 4, "Morte",
           "O maior medo do alvo ganha forma e o persegue.",
           basica("padrão", "1,5m", "1 pessoa", "sustentada",
                  "O algoz surge ao seu lado e, no fim de cada turno seu, flutua 12m em direção à vítima, mesmo além do alcance. "
                  "Se terminar em alcance curto dela, ela testa Vontade e, se falhar, fica abalada. Se terminar adjacente, ela "
                  "testa Fortitude: se falhar, cai a 0 PV; se passar, sofre 6d6 de dano de Morte, que não a deixa com menos de 1 "
                  "PV. O algoz é incorpóreo e imune a dano, e só some se deixar a vítima morrendo ou se for dissipado.",
                  dano("6d6", "Morte", resultado="passou", quando="em Fortitude, com o algoz adjacente"),
                  resistencia=("Vontade", "parcial"))),

    ritual(27, "Deflagração de Energia", 4, "Energia",
           "Você explode como uma estrela.",
           basica("completa", "pessoal", "explosão com 15m de raio", "instantânea",
                  "Todos na área, menos você, sofrem 3d10 × 10 de dano de Energia, e os itens tecnológicos deles quebram. Quem "
                  "passa no teste sofre metade do dano, e os itens voltam a funcionar após 1d4 rodadas.",
                  dano("3d10", "Energia", vezes=10), onde="área", resistencia=("Fortitude", "parcial")),
           None,
           muda(5, "Como a básica, mas afeta só os alvos que você escolher na área.")),

    ritual(33, "Distorção Temporal", 4, "Morte",
           "Você ganha tempo dentro de um bolsão temporal.",
           basica("padrão", "pessoal", "você", "rodadas",
                  "Por 3 rodadas, você age enquanto o resto do mundo fica parado. Não pode sair do lugar nem interagir com seres e "
                  "objetos. Efeitos contínuos não o afetam, e o que você iniciar não afeta a área ao redor. Efeitos de área que "
                  "durem mais que o bolsão agem normalmente quando ele acaba.", rodadas=3)),

    ritual(42, "Fim Inevitável", 4, "Morte",
           "Um buraco negro puxa tudo ao redor.",
           basica("completa", "extremo", "buraco negro com 1,5m de diâmetro", "rodadas",
                  "No início de cada turno seu, todos os seres a até 90m do vácuo, inclusive você, fazem o teste. Quem falha cai e "
                  "é puxado 30m na direção dele; objetos soltos também são puxados. Gastar uma ação de movimento para se segurar "
                  "em algo fixo dá +5 no teste. Quem começa o turno tocando o vácuo sofre 100 de dano de Morte.",
                  dano(None, "Morte", mais=100, quando="ao começar o turno tocando o vácuo"),
                  onde="efeito", rodadas=4, resistencia=("Fortitude", "parcial")),
           muda(5, "Como a básica, mas dura 5 rodadas e não afeta você.", duracao="rodadas", rodadas=5, afinidade=True),
           muda(10, "Como a básica, mas dura 6 rodadas e não afeta os seres que você escolher dentro do alcance.",
                duracao="rodadas", rodadas=6, afinidade=True)),

    ritual(47, "Inexistir", 4, "Conhecimento",
           "Você tenta apagar o alvo da existência.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "O alvo sofre 10d12+10 de dano de Conhecimento. Se passar no teste, sofre 2d12 e fica debilitado por 1 rodada. "
                  "Se os PV dele caírem a 0, passando ou não, ele é apagado por completo.",
                  dano("10d12", "Conhecimento", mais=10, resultado="falhou"),
                  dano("2d12", "Conhecimento", resultado="passou"), resistencia=("Vontade", "parcial")),
           muda(5, "Como a básica, mas com 15d12+15 de dano, ou 3d12 se passar no teste.",
                dano("15d12", "Conhecimento", mais=15, resultado="falhou"),
                dano("3d12", "Conhecimento", resultado="passou")),
           muda(10, "Como a básica, mas com 20d12+20 de dano, ou 4d12 se passar no teste.",
                dano("20d12", "Conhecimento", mais=20, resultado="falhou"),
                dano("4d12", "Conhecimento", resultado="passou"), afinidade=True)),

    ritual(49, "Invólucro de Carne", 4, "Sangue",
           "Uma cópia sua emerge de uma poça de sangue.",
           basica("padrão", "curto", "1 clone seu", "cena",
                  "A cópia tem os seus valores e o seu equipamento mundano, mas não tem consciência (Intelecto e Presença nulos). "
                  "Com uma ação de movimento, você dá uma ordem, que ela segue no fim de cada turno seu. Ou então, no início do "
                  "turno, você entra em transe e a controla como se fosse seu corpo. Quem interage com ela pode notar a farsa com "
                  "Percepção (DT do ritual). Ela se desfaz a 0 PV ou se sair do alcance.", onde="efeito")),

    ritual(50, "Lâmina do Medo", 4, "Medo",
           "Você golpeia com uma fenda na Realidade.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "Se falhar no teste, o alvo cai a 0 PV e fica morrendo. Se passar, sofre 10d8 de dano de Medo, que ignora toda "
                  "resistência, e fica apavorado por 1 rodada. A ferida de quem sobreviver nunca cicatriza e dói para sempre. Só o "
                  "poder de trilha com o mesmo nome ensina este ritual.",
                  dano("10d8", "Medo", resultado="passou", quando="ignora resistência"),
                  resistencia=("Fortitude", "parcial"))),

    ritual(53, "Medo Tangível", 4, "Medo",
           "Seu corpo vira uma manifestação do Medo, imune ao que é mundano.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você fica imune a doenças, a venenos e às condições atordoado, cego, debilitado, enjoado, envenenado, exausto, "
                  "fatigado, fraco, lento, ofuscado e paralisado. Não sofre dano extra de críticos e ataques furtivos. Dano "
                  "balístico, de corte, de impacto ou de perfuração não o deixa com menos de 1 PV.")),

    ritual(63, "Possessão", 4, "Conhecimento",
           "Você assume o corpo de uma pessoa viva ou morta.",
           basica("padrão", "longo", "1 pessoa viva ou morta", "1 dia",
                  "Você controla o corpo do alvo, com sua ficha, mas com a Agilidade, a Força, o Vigor e o deslocamento dele. Se "
                  "ele estiver vivo, a mente dele fica presa no seu corpo desacordado. Se passar no teste, percebe a tentativa e "
                  "fica imune por 1 dia. Se um dos dois morrer, a mente que sobrar fica no corpo novo, até usar o ritual de novo. "
                  "Voltar por vontade própria é uma ação livre.", resistencia=("Vontade", "anula"))),

    ritual(64, "Presença do Medo", 4, "Medo",
           "Você emana ondas de pavor puro.",
           basica("padrão", "pessoal", "emanação com 9m de raio", "sustentada",
                  "Quem está na área ao conjurar, ou no início de cada turno seu, sofre 5d8 de dano mental e 5d8 de dano de Medo. Se "
                  "passar no teste, sofre metade dos dois; se falhar, fica atordoado por 1 rodada (uma vez por cena).",
                  dano("5d8", "mental", quando="ao conjurar e no início de cada turno seu"),
                  dano("5d8", "Medo", quando="ao conjurar e no início de cada turno seu"),
                  onde="área", resistencia=("Vontade", "parcial"))),

    ritual(72, "Teletransporte", 4, "Energia",
           "Transporta um grupo para um lugar distante.",
           basica("padrão", "toque", "até 5 seres voluntários", "instantânea",
                  "Os alvos reaparecem em um lugar a até 1.000km. Faça um teste de Ocultismo: DT 25 para um lugar que você "
                  "frequenta, 30 para um que já visitou e 35 para um que só conhece por descrição. Se falhar, vocês chegam a um "
                  "lugar parecido, mas errado, ou a até 1d10 × 10km do destino. Se falhar por 5 ou mais, ninguém sai do lugar e você "
                  "fica atordoado por 1d4 rodadas."),
           None,
           muda(5, "Como a básica, mas para qualquer lugar da Terra.")),

    ritual(80, "Vínculo de Sangue", 4, "Sangue",
           "Você divide com o alvo o dano que um dos dois sofrer.",
           basica("padrão", "curto", "1 ser", "cena",
                  "Sempre que você sofrer dano, o alvo faz um teste de Fortitude. Se falhar, cada um sofre metade. Um alvo "
                  "voluntário não faz o teste. Você pode inverter o efeito ao conjurar e sofrer metade do dano que o alvo "
                  "sofreria.", resistencia=("Fortitude", "anula"))),

    ritual(86, "Martírio de Sangue", 4, "Sangue",
           "Você se entrega ao Sangue: ganha poder imenso e perde o personagem no fim da cena.",
           basica("padrão", "pessoal", "você", "especial",
                  "Você recebe faro, visão no escuro, cura acelerada 10, 30 PV temporários e +10 na Defesa, em testes de ataque e em "
                  "rolagens de dano corpo a corpo. Seus ataques desarmados causam 1 dado a mais e são letais, de corte, impacto ou "
                  "perfuração. Você sofre –3 dados em perícias sociais, como Diplomacia e Enganação, e não faz nada que exija "
                  "concentração, como conjurar rituais. No fim da cena, vira uma criatura de Sangue para sempre.",
                  soma(("defesa", "cura_acelerada"), 10), soma(("ataque", "dano"), 10, situacao=CORPO_A_CORPO),
                  soma("dados_arma", 1, situacao="em ataques desarmados"), dado(("Diplomacia", "Enganação"), -3),
                  pv_temporarios(mais=30)),
           muda(5, "Como a básica, mas o bônus na Defesa, em testes de ataque e em rolagens de dano corpo a corpo é +20, e você "
                   "recebe 50 PV temporários.",
                soma("defesa", 20), soma("cura_acelerada", 10), soma(("ataque", "dano"), 20, situacao=CORPO_A_CORPO),
                soma("dados_arma", 1, situacao="em ataques desarmados"), dado(("Diplomacia", "Enganação"), -3),
                pv_temporarios(mais=50), afinidade=True)),

    ritual(90, "Singularidade Temporal", 4, "Morte",
           "Um objeto envelhece até o limite.",
           basica("padrão", "curto", "1 objeto não paranormal Médio", "instantânea",
                  "O objeto chega ao pior estado que poderia alcançar com o tempo, a critério do mestre: danificado, com –5 em "
                  "testes que o usem, ou destruído. Quem o estiver usando pode passar em Fortitude para protegê-lo.",
                  resistencia=("Fortitude", "anula")),
           muda(5, "Como a básica, em um objeto maior.", em_que="1 objeto não paranormal Grande"),
           muda(10, "Como a básica, em um objeto ainda maior.", em_que="1 objeto não paranormal Enorme")),

    ritual(94, "Pronunciar Sigilo", 4, "Conhecimento",
           "Você pronuncia um sigilo que deturpa a natureza do alvo.",
           basica("padrão", "curto", "1 ser", "instantânea",
                  "Escolha um efeito. Esquecer: fica atordoado por 1d4+1 rodadas (uma vez por cena); se passar no teste ou já tiver "
                  "sido atordoado assim, fica desprevenido por 1d4 rodadas. Cegar: fica cego; se passar, fica ofuscado por 1d4 "
                  "rodadas. Inexistir: some da Realidade por 1d4+1 rodadas, ou 1 se passar, e volta para onde estava (uma vez por "
                  "cena); uma criatura volta em um ponto à escolha dela a até 18m.", resistencia=("Vontade", "parcial")),
           muda(5, "Como a básica, mas de muito mais longe.", alcance="extremo"),
           muda(10, "Como a básica, em cada alvo.", em_que="até 5 seres", afinidade=True)),
]
