"""Rituais de 3º círculo. O formato está explicado em formato.py."""

from rituais.formato import basica, dado, dano, muda, pv_temporarios, ritual, soma

CORPO_A_CORPO = "corpo a corpo"

RITUAIS = [
    ritual(2, "Alterar Memória", 3, "Conhecimento",
           "Você muda ou apaga memórias recentes do alvo.",
           basica("padrão", "toque", "1 pessoa", "instantânea",
                  "Você apaga ou altera memórias de até 1 hora atrás. Pode mudar detalhes, como quem o alvo encontrou, mas "
                  "não reescrever tudo. Ele recupera as memórias após 1d4 dias.", resistencia=("Vontade", "anula")),
           None,
           muda(4, "Como a básica, mas alcança memórias de até 24 horas atrás.", circulo=4)),

    ritual(5, "Âncora Temporal", 3, "Morte",
           "Uma aura espiralada prende o alvo no lugar.",
           basica("padrão", "curto", "1 ser", "cena",
                  "No início de cada turno, o alvo faz um teste de Vontade. Se falhar, não pode se deslocar naquele turno, "
                  "mas ainda pode agir. Dois sucessos seguidos encerram o efeito.", resistencia=("Vontade", "parcial")),
           None,
           muda(4, "Como a básica, em cada alvo.", em_que="seres escolhidos", circulo=4)),

    ritual(19, "Contato Paranormal", 3, "Conhecimento",
           "A entidade de Conhecimento ajuda em seus testes, em troca de Sanidade.",
           basica("completa", "pessoal", "você", "1 dia",
                  "Você recebe seis d6. Em cada teste de perícia, pode gastar um deles e somar o resultado. Sempre que "
                  "rolar 6, perde 2 de Sanidade. Acaba quando os dados ou a Sanidade acabarem."),
           muda(4, "Como a básica, mas os dados são d8, e cada 8 custa 3 de Sanidade.", circulo=4),
           muda(9, "Como a básica, mas os dados são d12, e cada 12 custa 5 de Sanidade.", circulo=4, afinidade=True)),

    ritual(22, "Convocação Instantânea", 3, "Energia",
           "Um objeto marcado aparece na sua mão, de onde quer que esteja.",
           basica("padrão", "ilimitado", "1 objeto de até 2 espaços", "instantânea",
                  "O objeto, que você já marcou com o símbolo do ritual, aparece na sua mão. Se alguém o estiver segurando, "
                  "essa pessoa pode passar em Vontade para impedir, mas você descobre onde ele está e com quem. Por até 1 "
                  "hora, uma ação de movimento o manda de volta.", resistencia=("Vontade", "anula")),
           muda(4, "Como a básica, com um objeto maior.", em_que="1 objeto de até 10 espaços"),
           muda(9, "O recipiente fica escondido no Outro Lado. Com uma ação padrão, você o chama para um espaço livre ao seu "
                   "lado ou o manda de volta. Para isso, precisa ter em mãos uma miniatura dele, que é um utensílio de "
                   "categoria II. Conjurar esta forma custa 1 PE permanente.",
                em_que="1 recipiente Médio, com itens que somem até 10 espaços", duracao="permanente")),

    ritual(31, "Dissipar Ritual", 3, "Medo",
           "Encerra rituais ativos.",
           basica("padrão", "médio", "1 ser ou objeto, ou esfera com 3m de raio", "instantânea",
                  "Faça um teste de Ocultismo. Todo ritual ativo no alvo ou na área com DT igual ou menor que o resultado "
                  "acaba. Rituais instantâneos não podem ser dissipados. Se usado em um item amaldiçoado, ele vira um item "
                  "mundano por 1 dia; quem o carrega pode passar em Vontade para impedir.")),

    ritual(41, "Ferver Sangue", 3, "Sangue",
           "O sangue do alvo entra em ebulição.",
           basica("padrão", "curto", "1 ser", "sustentada",
                  "Ao conjurar e no início de cada turno do alvo, ele faz um teste. Se falhar, sofre 4d8 de dano de Sangue e "
                  "fica fraco; se passar, sofre metade do dano e não fica fraco nesta rodada. Dois sucessos seguidos "
                  "encerram o efeito.", dano("4d8", "Sangue", quando="ao conjurar e no início de cada turno do alvo"),
                  resistencia=("Fortitude", "parcial")),
           None,
           muda(4, "Como a básica, em cada alvo.", em_que="seres escolhidos", circulo=4, afinidade=True)),

    ritual(44, "Forma Monstruosa", 3, "Sangue",
           "Você assume uma forma bestial, forte e descontrolada.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você fica Grande e recebe +5 em testes de ataque e rolagens de dano corpo a corpo e 30 PV temporários. O "
                  "equipamento fica inacessível, mas mantém os bônus. Você não fala nem conjura rituais e, a cada rodada, "
                  "precisa atacar o ser mais próximo ou ir até ele. Se for um aliado, pode passar em Vontade (DT do ritual) "
                  "para escolher quem atacar no turno.",
                  soma(("ataque", "dano"), 5, situacao=CORPO_A_CORPO), pv_temporarios(mais=30)),
           muda(3, "Como a básica. Você também fica imune a atordoamento, fadiga, sangramento, sono e veneno."),
           muda(9, "Como a básica, mas com +10 em testes de ataque e rolagens de dano corpo a corpo e 50 PV temporários.",
                soma(("ataque", "dano"), 10, situacao=CORPO_A_CORPO), pv_temporarios(mais=50), circulo=4, afinidade=True)),

    ritual(54, "Mergulho Mental", 3, "Conhecimento",
           "Você entra nos pensamentos do alvo e arranca respostas.",
           basica("padrão", "toque", "1 pessoa", "sustentada",
                  "No início de cada turno em que você sustentar e tocar o alvo, ele faz um teste de Vontade. Se falhar, "
                  "responde a uma pergunta de sim ou não, sem poder mentir. Você fica desprevenido durante o mergulho.",
                  resistencia=("Vontade", "parcial")),
           None,
           muda(4, "Como a básica, mas à distância: você mergulha o rosto, com uma máscara (acessório de categoria II), em "
                   "uma cuba de ouro com água. Precisa saber algo sobre o alvo, como o nome completo, e ter um objeto "
                   "pessoal ou uma foto dele.", execucao="1 dia", alcance="ilimitado", circulo=4)),

    ritual(61, "Poeira da Podridão", 3, "Morte",
           "Uma nuvem de poeira apodrece seres e objetos.",
           basica("padrão", "médio", "nuvem com 6m de raio", "sustentada",
                  "Ao conjurar e no início de cada turno seu, seres e objetos na área sofrem 4d8 de dano de Morte. Se passar "
                  "no teste, sofre metade do dano; se falhar, também não recupera PV por 1 rodada.",
                  dano("4d8", "Morte", quando="ao conjurar e no início de cada turno seu"), onde="área",
                  resistencia=("Fortitude", "parcial")),
           None,
           muda(4, "Como a básica, mas com 4d8+16 de dano de Morte.",
                dano("4d8", "Morte", mais=16, quando="ao conjurar e no início de cada turno seu"))),

    ritual(66, "Purgatório", 3, "Sangue",
           "Uma poça de sangue pegajoso castiga quem tenta sair dela.",
           basica("padrão", "curto", "área com 6m de raio", "sustentada",
                  "Inimigos na área ficam vulneráveis a dano balístico, de corte, de impacto e de perfuração. Quem tenta sair "
                  "sofre 6d6 de dano de Sangue e faz um teste: se falhar, não sai e perde a ação de movimento.",
                  dano("6d6", "Sangue", quando="ao tentar sair da área"), onde="área",
                  resistencia=("Fortitude", "parcial"))),

    ritual(68, "Salto Fantasma", 3, "Energia",
           "Você vira Energia e reaparece em outro ponto.",
           basica("padrão", "médio", "você", "instantânea",
                  "Você se transporta para um ponto que já tenha visto de alguma forma, mesmo por foto ou vídeo, e não age "
                  "pelo resto do turno. Se o lugar estiver ocupado, aparece no espaço livre mais próximo."),
           muda(2, "Você salta para um espaço adjacente e recebe +10 na Defesa e em Reflexos contra o ataque ou efeito que "
                   "estava prestes a atingi-lo.",
                soma(("defesa", "Reflexos"), 10, situacao="só contra o ataque ou efeito que causou a reação"),
                execucao="reação"),
           muda(4, "Como a básica, mais longe e levando até dois seres voluntários que você esteja tocando.",
                alcance="longo", em_que="você e até 2 seres voluntários tocados")),

    ritual(73, "Tentáculos de Lodo", 3, "Morte",
           "Tentáculos de Lodo saem do chão e agarram quem está na área.",
           basica("padrão", "médio", "círculo com 6m de raio", "cena",
                  "Ao conjurar e no início de cada turno seu, você tenta agarrar cada alvo na área, com Ocultismo no lugar de "
                  "Luta. Quem já estava agarrado é esmagado e sofre 4d6 de dano, metade de impacto e metade de Morte. A área "
                  "é terreno difícil, e os tentáculos são imunes a dano.",
                  dano("4d6", "impacto", outra_metade="Morte", quando="ao vencer a manobra contra quem já está agarrado"),
                  onde="área"),
           None,
           muda(5, "Como a básica, em uma área maior e com 6d6 de dano, metade de impacto e metade de Morte.",
                dano("6d6", "impacto", outra_metade="Morte", quando="ao vencer a manobra contra quem já está agarrado"),
                em_que="círculo com 9m de raio")),

    ritual(75, "Transfigurar Água", 3, "Energia",
           "Você dá movimentos paranormais a um corpo de água.",
           basica("padrão", "longo", "esfera com 30m de raio", "cena",
                  "Escolha um efeito. Congelar: a água vira gelo, e quem nada nela fica imóvel até gastar uma ação padrão e "
                  "passar em Atletismo (DT do ritual). Derreter: o gelo vira água, e o ritual acaba. Enchente: a água sobe "
                  "até 4,5m, ou uma embarcação ganha +6m de deslocamento. Evaporar: a água e o gelo somem, cada ser vivo na "
                  "área sofre 5d8 de dano de Energia (Fortitude reduz à metade), e o ritual acaba. Partir: a água desce até "
                  "4,5m e abre um caminho seco ou, se for funda, cria um redemoinho que prende barcos (Pilotagem contra a DT "
                  "do ritual).", dano("5d8", "Energia", opcao="Evaporar"), onde="área",
                  resistencia=("Fortitude", "reduz à metade")),
           None,
           muda(5, "Como a básica, mas Enchente dá +12m de deslocamento à embarcação e Evaporar causa 10d8 de dano de "
                   "Energia.", dano("10d8", "Energia", opcao="Evaporar"))),

    ritual(76, "Transfigurar Terra", 3, "Energia",
           "Você molda terra, pedra, lama, argila ou areia.",
           basica("padrão", "longo", "9 cubos com 1,5m de lado", "instantânea",
                  "Escolha um efeito. Amolecer: um teto ou coluna desaba e causa 10d6 de dano de impacto em quem está na área "
                  "(Reflexos reduz à metade), ou um piso vira terreno difícil. Modelar: cria objetos simples Enormes ou "
                  "menores, sem partes móveis, ou paredes que dão cobertura total (RD 8 e 50 PV a cada 3m). Solidificar: "
                  "lama ou areia endurece e agarra quem está em cima, que se solta com uma ação padrão e Atletismo (DT do "
                  "ritual).", dano("10d6", "impacto", opcao="Amolecer"), onde="área",
                  resistencia=("Reflexos", "reduz à metade")),
           muda(3, "Como a básica, em uma área maior.", em_que="15 cubos com 1,5m de lado"),
           muda(7, "Como a básica, mas também afeta todo tipo de mineral e metal.", circulo=4)),

    ritual(79, "Vidência", 3, "Conhecimento",
           "Você vê e ouve um ser distante por uma superfície reflexiva.",
           basica("completa", "ilimitado", "1 ser", "rodadas",
                  "Você vê e ouve o alvo e o que está a até 6m dele. No início de cada turno, ele pode passar no teste para "
                  "bloquear a visão naquele turno; dois sucessos seguidos encerram o ritual e o deixam imune por uma semana. "
                  "Você precisa saber algo sobre ele, e isso muda o teste do alvo: +10 se sabe o mínimo, +5 se sabe um pouco "
                  "ou já o viu, 0 se o conhece bem, –5 com um pertence dele e –10 com uma parte do corpo.",
                  rodadas=5, resistencia=("Vontade", "anula"))),

    ritual(81, "Vomitar Pestes", 3, "Sangue",
           "Você vomita um enxame de criaturas de Sangue.",
           basica("padrão", "médio", "1 enxame Grande (quadrado de 3m)", "sustentada",
                  "O enxame surge ao seu lado e pode dividir o espaço com outros seres. No fim de cada turno seu, causa 5d12 de "
                  "dano de Sangue em quem está no espaço dele. Com uma ação de movimento, você o move 12m.",
                  dano("5d12", "Sangue", quando="no fim de cada turno seu, em quem está no espaço do enxame"),
                  onde="efeito", resistencia=("Reflexos", "reduz à metade")),
           muda(2, "Como a básica. Quem falha no teste também fica agarrado, até o enxame se mover ou até gastar uma ação "
                   "padrão e passar em Acrobacia ou Atletismo."),
           muda(5, "Como a básica, mas o enxame é maior e voa 18m.", em_que="1 enxame Enorme (cubo de 6m)")),

    ritual(82, "Zerar Entropia", 3, "Morte",
           "O alvo para no tempo e fica paralisado.",
           basica("padrão", "curto", "1 pessoa", "cena",
                  "O alvo fica paralisado. Se passar no teste, fica lento em vez disso. No início de cada turno, pode gastar "
                  "uma ação completa para refazer o teste e, se passar, encerra o efeito.",
                  resistencia=("Vontade", "parcial")),
           muda(4, "Como a básica, em qualquer ser.", em_que="1 ser", circulo=4),
           muda(11, "Como a básica, em cada alvo.", em_que="seres escolhidos", circulo=4, afinidade=True)),

    ritual(85, "Odor da Caçada", 3, "Sangue",
           "Você fareja emoções e caça melhor, mas fica com fome e sede depois.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você recebe faro. Em cenas de perseguição, recebe +5 em Atletismo e não perde PV pelo esforço extra, desde "
                  "que a presa ou o caçador tenha cheiro. Na cena seguinte, sofre fome e sede, como quem falhou no teste de "
                  "Fortitude do primeiro dia.", soma("Atletismo", 5, situacao="em cenas de perseguição")),
           muda(4, "Como a básica, mas em outro ser.", alcance="toque", em_que="1 ser"),
           muda(9, "Como a básica, mas em vários seres.", alcance="curto", em_que="até 5 seres", afinidade=True)),

    ritual(89, "Fedor Pútrido", 3, "Morte",
           "Seu corpo para e cheira como um cadáver.",
           basica("padrão", "pessoal", "você", "sustentada",
                  "Animais se afastam de você. Você sofre –3 dados em Diplomacia e recebe +5 em Furtividade e +10 em Enganação "
                  "para se fingir de morto. Em cenas de furtividade, parado, sua visibilidade conta como 1 a menos. A cada "
                  "rodada, você sofre 1d4 de dano de Morte, que ignora resistência.",
                  dado("Diplomacia", -3), soma("Furtividade", 5), soma("Enganação", 10, situacao="para se fingir de morto"),
                  soma("visibilidade", -1, situacao="parado, em cenas de furtividade"),
                  dano("1d4", "Morte", quando="cada rodada ativo, em quem está sob o ritual; ignora resistência")),
           muda(4, "Como a básica, mas em outro ser.", alcance="toque", em_que="1 ser voluntário"),
           muda(9, "Como a básica, mas em vários seres.", alcance="curto", em_que="até 5 seres voluntários",
                afinidade=True)),

    ritual(93, "Relembrar Fragmento", 3, "Conhecimento",
           "Restaura um texto danificado.",
           basica("padrão", "toque", "1 objeto com texto", "instantânea",
                  "O texto volta a ser como era na última anotação, mesmo que só reste um pedacinho, e fica assim enquanto você "
                  "o tocar. Não funciona em objetos destruídos por meios paranormais."),
           muda(4, "Como a básica, mas o texto fica restaurado até o fim da missão."),
           muda(9, "Em vez de restaurar o texto, você o altera como quiser, sem deixar sinais, até o fim da missão.",
                afinidade=True)),

    ritual(97, "Mutar", 3, "Energia",
           "Você não emite nem ouve nenhum som.",
           basica("padrão", "pessoal", "você", "cena",
                  "Nada do que você faz emite som, e nenhum som chega até você. Você recebe +10 em Furtividade e, em cenas de "
                  "furtividade, ganha 1 ponto de visibilidade a menos, a critério do mestre. O jogador só fala na mesa com a "
                  "permissão do mestre; se falar sem ela, o ritual acaba.",
                  soma("Furtividade", 10), soma("visibilidade", -1, situacao="cada vez que ganhar visibilidade")),
           muda(4, "Como a básica, mas em outro ser.", alcance="toque", em_que="1 ser"),
           muda(9, "Como a básica, mas em vários seres.", alcance="curto", em_que="até 5 seres", afinidade=True)),

    ritual(98, "Milagre Ionizante", 3, "Energia",
           "Cura uma condição, doença ou veneno, com risco de infecção paranormal.",
           basica("completa", "toque", "1 ser", "instantânea",
                  "Você cura uma doença, um veneno ou uma condição: abalado, apavorado, alquebrado, atordoado, cego, confuso, "
                  "debilitado, enjoado, envenenado, esmorecido, exausto, fascinado, fatigado, fraco, frustrado, lento, "
                  "ofuscado, paralisado, pasmo ou surdo. Não cura o que veio da Energia nem o que é permanente. Depois, o alvo "
                  "testa Fortitude (DT 30) e, se falhar, pega o vírus do infectcídio.")),
]
