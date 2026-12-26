"""Rituais de 1º círculo. O formato está explicado em formato.py."""

from rituais.formato import A_ESCOLHA, FISICOS, basica, cura, dado, dano, define, muda, pv_temporarios, resiste, ritual, soma

NA_ARMA = "com a arma do ritual"
CORPO_A_CORPO = "corpo a corpo"

RITUAIS = [
    ritual(3, "Amaldiçoar Arma", 1, A_ESCOLHA,
           "A arma ou munição causa dano extra do elemento do ritual, escolhido ao aprendê-lo.",
           basica("padrão", "toque", "1 arma corpo a corpo ou pacote de munição", "cena",
                  "A arma ou munição causa +1d6 de dano do elemento do ritual.",
                  dano("1d6", "o do ritual", quando="cada ataque com a arma")),
           muda(2, "A arma ou munição causa +2d6 de dano do elemento do ritual.",
                dano("2d6", "o do ritual", quando="cada ataque com a arma"), circulo=2),
           muda(5, "A arma ou munição causa +4d6 de dano do elemento do ritual.",
                dano("4d6", "o do ritual", quando="cada ataque com a arma"), circulo=3, afinidade=True)),

    ritual(4, "Amaldiçoar Tecnologia", 1, "Energia",
           "Um acessório ou arma de fogo recebe modificações enquanto durar a cena.",
           basica("padrão", "toque", "1 acessório ou arma de fogo", "cena",
                  "O item recebe uma modificação à sua escolha."),
           muda(2, "O item recebe duas modificações à sua escolha.", circulo=2),
           muda(5, "O item recebe três modificações à sua escolha.", circulo=3, afinidade=True)),

    ritual(8, "Arma Atroz", 1, "Sangue",
           "Uma arma corpo a corpo fica mais certeira e mais letal.",
           basica("padrão", "toque", "1 arma corpo a corpo", "sustentada",
                  "A arma dá +2 em testes de ataque e +1 na margem de ameaça.",
                  soma("ataque", 2, situacao=NA_ARMA), soma("margem", 1, situacao=NA_ARMA)),
           muda(2, "A arma dá +5 em testes de ataque e +1 na margem de ameaça.",
                soma("ataque", 5, situacao=NA_ARMA), soma("margem", 1, situacao=NA_ARMA), circulo=2),
           muda(5, "A arma dá +5 em testes de ataque, +2 na margem de ameaça e +2 no multiplicador de crítico.",
                soma("ataque", 5, situacao=NA_ARMA), soma(("margem", "multiplicador"), 2, situacao=NA_ARMA),
                circulo=3, afinidade=True)),

    ritual(9, "Armadura de Sangue", 1, "Sangue",
           "Uma carapaça do seu próprio sangue aumenta sua Defesa.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você recebe +5 na Defesa. O bônus se acumula com o de outros rituais, mas não com o de equipamento.",
                  soma("defesa", 5)),
           muda(5, "Você recebe +10 na Defesa e resistência 5 a balístico, corte, impacto e perfuração. O bônus de "
                   "Defesa se acumula com o de outros rituais, mas não com o de equipamento.",
                soma("defesa", 10), resiste(FISICOS, 5), circulo=3),
           muda(9, "Você recebe +15 na Defesa e resistência 10 a balístico, corte, impacto e perfuração. O bônus de "
                   "Defesa se acumula com o de outros rituais, mas não com o de equipamento.",
                soma("defesa", 15), resiste(FISICOS, 10), circulo=4, afinidade=True)),

    ritual(13, "Cicatrização", 1, "Morte",
           "Acelera o tempo sobre as feridas do alvo e recupera PV, ao custo de um ano de vida.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "O alvo recupera 3d8+3 PV e envelhece 1 ano.", cura("3d8", mais=3)),
           muda(2, "O alvo recupera 5d8+5 PV e envelhece 1 ano.", cura("5d8", mais=5), circulo=2),
           muda(9, "Cada alvo recupera 7d8+7 PV e envelhece 1 ano.", cura("7d8", mais=7),
                alcance="curto", em_que="seres escolhidos", circulo=4, afinidade=True)),

    ritual(14, "Cinerária", 1, "Medo",
           "Uma névoa fortalece os rituais conjurados dentro dela.",
           basica("padrão", "curto", "nuvem com 6m de raio", "cena",
                  "A DT dos rituais conjurados dentro da névoa aumenta em 5.",
                  soma("dt_rituais", 5, situacao="ao conjurar dentro da névoa"), onde="área"),
           muda(2, "Rituais conjurados dentro da névoa têm +5 na DT e custam –2 PE.",
                soma("dt_rituais", 5, situacao="ao conjurar dentro da névoa"),
                soma("custo_rituais", -2, situacao="ao conjurar dentro da névoa")),
           muda(5, "Rituais conjurados dentro da névoa têm +5 na DT e causam o dano máximo, sem rolar.")),

    ritual(15, "Coincidência Forçada", 1, "Energia",
           "O acaso favorece o alvo, que recebe bônus em testes de perícia.",
           basica("padrão", "curto", "1 ser", "cena",
                  "O alvo recebe +2 em testes de perícia.", soma("pericias_todas", 2)),
           muda(2, "Os alvos recebem +2 em testes de perícia.", em_que="aliados escolhidos", circulo=2),
           muda(5, "Os alvos recebem +5 em testes de perícia.", soma("pericias_todas", 5),
                em_que="aliados escolhidos", circulo=3, afinidade=True)),

    ritual(16, "Compreensão Paranormal", 1, "Conhecimento",
           "Você entende qualquer idioma humano, falado ou escrito.",
           basica("padrão", "toque", "1 ser ou objeto", "cena",
                  "Ao tocar um objeto com informação, você entende as palavras em qualquer idioma humano, mas não "
                  "símbolos paranormais. Ao tocar uma pessoa, vocês conversam como se falassem a mesma língua. Ao "
                  "tocar um ser não inteligente, você percebe os sentimentos básicos dele. Só um alvo involuntário "
                  "faz o teste.", resistencia=("Vontade", "anula")),
           muda(2, "Como a básica, mas você entende todos os alvos ao mesmo tempo, sem precisar tocá-los.",
                alcance="curto", em_que="alvos escolhidos", circulo=2),
           muda(5, "Você fala, entende e escreve qualquer idioma humano.",
                alcance="pessoal", em_que="você", resistencia=None, circulo=3)),

    ritual(18, "Consumir Manancial", 1, "Morte",
           "Você suga o tempo de vida dos seres ao redor e ganha PV temporários.",
           basica("padrão", "pessoal", "você", "instantânea",
                  "Você recebe 3d6 PV temporários, que somem no fim da cena.", pv_temporarios("3d6")),
           muda(2, "Você recebe 6d6 PV temporários, que somem no fim da cena.", pv_temporarios("6d6"), circulo=2),
           muda(5, "Cada ser vivo na área sofre 3d6 de dano de Morte. Você recebe PV temporários iguais ao total de "
                   "dano causado, que somem no fim da cena.", dano("3d6", "Morte"),
                onde="área", em_que="esfera com 6m de raio centrada em você",
                resistencia=("Fortitude", "reduz à metade"), circulo=3, afinidade=True)),

    ritual(24, "Corpo Adaptado", 1, "Sangue",
           "O alvo sobrevive em ambientes hostis.",
           basica("padrão", "toque", "1 pessoa ou animal", "cena",
                  "O alvo fica imune a calor e frio extremos, respira tanto no ar quanto na água e não sufoca em "
                  "fumaça densa."),
           muda(2, "Como a básica, mas dura 1 dia.", duracao="1 dia"),
           muda(5, "Como a básica, mas afeta vários alvos à distância.",
                alcance="curto", em_que="pessoas ou animais escolhidos")),

    ritual(25, "Decadência", 1, "Morte",
           "Espirais de trevas definham o alvo e causam dano de Morte.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "O alvo sofre 2d8+2 de dano de Morte.", dano("2d8", "Morte", mais=2),
                  resistencia=("Fortitude", "reduz à metade")),
           muda(2, "Como parte da conjuração, você passa as espirais para uma arma e faz um ataque corpo a corpo "
                   "contra o alvo. Se acertar, soma 3d8+3 de dano de Morte ao dano da arma.",
                dano("3d8", "Morte", mais=3, quando="se o ataque acertar"), resistencia=None),
           muda(5, "Todos os seres na área sofrem 8d8+8 de dano de Morte.", dano("8d8", "Morte", mais=8),
                alcance="pessoal", onde="área", em_que="explosão com 6m de raio", circulo=3)),

    ritual(26, "Definhar", 1, "Morte",
           "Uma lufada de cinzas drena as forças do alvo.",
           basica("padrão", "curto", "1 ser", "cena",
                  "O alvo fica fatigado. Se passar no teste, fica vulnerável em vez disso.",
                  resistencia=("Fortitude", "parcial")),
           muda(2, "O alvo fica exausto. Se passar no teste, fica fatigado em vez disso.", circulo=2),
           muda(5, "Cada alvo fica exausto. Quem passa no teste fica fatigado em vez disso.",
                em_que="até 5 seres", circulo=3, afinidade=True)),

    ritual(34, "Distorcer Aparência", 1, "Sangue",
           "Muda a aparência para parecer outra pessoa.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você parece outra pessoa em tudo, da altura à voz e à impressão digital, e recebe +10 em Enganação "
                  "para se disfarçar. Não ganha as habilidades da nova forma nem muda outros valores.",
                  soma("Enganação", 10, situacao="para se disfarçar"), resistencia=("Vontade", "desacredita")),
           muda(2, "Como a básica, mas em outro ser. Um alvo involuntário anula o efeito se passar em Vontade.",
                alcance="curto", em_que="1 ser"),
           muda(5, "Como a básica, mas em vários seres. Um alvo involuntário anula o efeito se passar em Vontade.",
                como="discente", em_que="seres escolhidos", circulo=3)),

    ritual(36, "Eletrocussão", 1, "Energia",
           "Uma corrente elétrica fere o alvo e o deixa vulnerável.",
           basica("padrão", "curto", "1 ser ou objeto", "instantânea",
                  "O alvo sofre 3d6 de dano de eletricidade e fica vulnerável por 1 rodada. Se passar no teste, sofre "
                  "metade do dano e evita a condição. Objetos eletrônicos sofrem o dobro do dano, que ignora a "
                  "resistência deles.", dano("3d6", "eletricidade"), resistencia=("Fortitude", "parcial")),
           muda(2, "Todos os seres e objetos livres na linha sofrem 6d6 de dano de Energia e ficam vulneráveis por 1 "
                   "rodada. Quem passa no teste sofre metade do dano e evita a condição. Objetos eletrônicos sofrem o "
                   "dobro do dano, que ignora a resistência deles.", dano("6d6", "Energia"),
                onde="área", em_que="linha de 30m", circulo=2),
           muda(5, "Cada alvo é atingido por um relâmpago que causa 8d6 de dano de Energia e o deixa vulnerável por 1 "
                   "rodada. Quem passa no teste sofre metade do dano e evita a condição. Objetos eletrônicos sofrem o "
                   "dobro do dano, que ignora a resistência deles.", dano("8d6", "Energia"),
                em_que="alvos escolhidos", circulo=3)),

    ritual(37, "Embaralhar", 1, "Energia",
           "Cópias ilusórias suas confundem os inimigos e aumentam sua Defesa.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você cria 3 cópias e recebe +6 na Defesa. Cada ataque que erra você desfaz uma cópia e diminui o "
                  "bônus em 2. O bônus não vale contra quem não vê as cópias.", soma("defesa", 6)),
           muda(2, "Você cria 5 cópias e recebe +10 na Defesa. Cada ataque que erra você desfaz uma cópia e diminui o "
                   "bônus em 2. O bônus não vale contra quem não vê as cópias.", soma("defesa", 10), circulo=2),
           muda(5, "Você cria 8 cópias e recebe +16 na Defesa. Cada ataque que erra você desfaz uma cópia, diminui o "
                   "bônus em 2 e deixa o atacante ofuscado por 1 rodada. O bônus não vale contra quem não vê as "
                   "cópias.", soma("defesa", 16), circulo=3)),

    ritual(38, "Enfeitiçar", 1, "Conhecimento",
           "O alvo se torna prestativo com você.",
           basica("padrão", "curto", "1 pessoa", "cena",
                  "O alvo fica prestativo e vê suas palavras e ações da melhor forma possível. Você recebe +10 em "
                  "Diplomacia com ele. Um alvo hostil ou em combate recebe +5 no teste. O efeito acaba se você ou seus "
                  "aliados o prejudicarem.",
                  soma("Diplomacia", 10, situacao="com o alvo do ritual"), resistencia=("Vontade", "anula")),
           muda(2, "Você sugere uma ação que pareça aceitável, a critério do mestre, e o alvo obedece. Pode definir uma "
                   "condição para ela acontecer. O efeito acaba quando ele cumpre a ação. Um alvo hostil ou em combate "
                   "recebe +5 no teste.", sem="efeitos", circulo=2),
           muda(5, "Como a básica, mas afeta todos os alvos dentro do alcance.",
                em_que="todas as pessoas no alcance", circulo=3)),

    ritual(40, "Espirais da Perdição", 1, "Morte",
           "Espirais no corpo do alvo atrapalham os ataques dele.",
           basica("padrão", "curto", "1 ser", "cena",
                  "O alvo sofre –1 dado em testes de ataque.", dado("ataque", -1)),
           muda(2, "O alvo sofre –2 dados em testes de ataque.", dado("ataque", -2), circulo=2),
           muda(8, "Os alvos sofrem –2 dados em testes de ataque.", dado("ataque", -2),
                em_que="seres escolhidos", circulo=3)),

    ritual(45, "Fortalecimento Sensorial", 1, "Sangue",
           "Seus sentidos ficam mais aguçados.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você recebe +1 dado em Investigação, Luta, Percepção e Pontaria.",
                  dado(("Investigação", "Luta", "Percepção", "Pontaria"), 1)),
           muda(2, "Você recebe +1 dado em Investigação, Luta, Percepção e Pontaria, e os inimigos sofrem –1 dado em "
                   "testes de ataque contra você.", circulo=2),
           muda(5, "Você recebe +1 dado em Investigação, Luta, Percepção e Pontaria, +10 na Defesa e em Reflexos e "
                   "fica imune a surpreendido e desprevenido.",
                dado(("Investigação", "Luta", "Percepção", "Pontaria"), 1), soma(("defesa", "Reflexos"), 10),
                circulo=4, afinidade=True)),

    ritual(52, "Luz", 1, "Energia",
           "Um objeto passa a iluminar o ambiente.",
           basica("padrão", "curto", "1 objeto", "cena",
                  "O objeto ilumina uma área com 9m de raio, sem produzir calor. Guardá-lo interrompe a luz. Só quem "
                  "carrega o objeto contra a própria vontade faz o teste.", resistencia=("Vontade", "anula")),
           muda(2, "Você cria 4 esferas que flutuam onde quiser dentro do alcance, e cada uma ilumina 6m de raio. Uma "
                   "vez por rodada, pode movê-las com uma ação livre. Um ser no mesmo espaço de uma esfera fica "
                   "ofuscado e não se beneficia de escuridão nem de invisibilidade.",
                alcance="longo", onde="efeito", em_que="4 esferas brilhantes", resistencia=None, circulo=2),
           muda(5, "O objeto ilumina uma área com 9m de raio com luz como a do sol. Dentro dela, seus aliados recebem "
                   "+1 dado em Vontade e seus inimigos ficam ofuscados.",
                dado("Vontade", 1, situacao="dentro da luz, se for aliado de quem conjurou"), circulo=3)),

    ritual(56, "Nuvem de Cinzas", 1, "Morte",
           "Uma nuvem de fuligem bloqueia a visão.",
           basica("padrão", "curto", "nuvem com 6m de raio e 6m de altura", "cena",
                  "Dentro da nuvem, seres a até 1,5m têm camuflagem leve, e a partir de 3m, camuflagem total. Vento "
                  "forte a dispersa em 4 rodadas, e um vendaval, em 1. Não funciona embaixo d'água.", onde="efeito"),
           muda(2, "Como a básica, mas os seres que você escolher ao conjurar enxergam através da nuvem.", circulo=2),
           muda(5, "Como a básica, mas a nuvem é quase sólida: quem está dentro tem deslocamento 3m e sofre –2 em "
                   "testes de ataque.", define("deslocamento", 3), soma("ataque", -2), circulo=3)),

    ritual(57, "Ódio Incontrolável", 1, "Sangue",
           "O alvo entra em frenesi: luta melhor, mas perde a calma.",
           basica("padrão", "toque", "1 pessoa", "cena",
                  "O alvo recebe +2 em testes de ataque e rolagens de dano corpo a corpo e resistência 5 a balístico, "
                  "corte, impacto e perfuração. Não pode fazer nada que exija calma, como usar Furtividade ou conjurar "
                  "rituais, e precisa atacar em todo turno, mesmo que só haja um aliado ao alcance.",
                  soma(("ataque", "dano"), 2, situacao=CORPO_A_CORPO), resiste(FISICOS, 5)),
           muda(2, "Como a básica. Além disso, sempre que usa a ação agredir, o alvo pode fazer mais um ataque corpo a "
                   "corpo contra o mesmo ser."),
           muda(5, "Como a básica, mas o bônus corpo a corpo é +5 e o alvo sofre só metade do dano balístico, de corte, "
                   "de impacto e de perfuração.",
                soma(("ataque", "dano"), 5, situacao=CORPO_A_CORPO), resiste(FISICOS, 5), circulo=3, afinidade=True)),

    ritual(58, "Ouvir os Sussurros", 1, "Conhecimento",
           "Você consulta as vozes do Outro Lado sobre o que está por vir.",
           basica("completa", "pessoal", "você", "instantânea",
                  "Faça uma pergunta de sim ou não sobre algo que você fará na mesma cena. O mestre rola 1d6 em "
                  "segredo: de 2 a 6, responde \"sim\", \"não\" ou \"sim e não\"; com 1, o ritual falha e a resposta é "
                  "\"não\". Repetir a pergunta dá sempre a primeira resposta."),
           muda(2, "Faça uma pergunta sobre algo que pode acontecer em até um dia. O mestre rola 1d6 em segredo: de 2 a "
                   "6, você recebe uma pista, em frase, profecia ou enigma; com 1, não recebe resposta.",
                execucao="1 minuto", circulo=2),
           muda(5, "Faça uma pergunta por rodada, que possa ser respondida com \"sim\", \"não\" ou \"ninguém sabe\". O "
                   "mestre rola 1d6 em segredo para cada uma; com 1, a resposta é \"ninguém sabe\".",
                execucao="10 minutos", duracao="rodadas", rodadas=5, circulo=3)),

    ritual(60, "Perturbação", 1, "Conhecimento",
           "O alvo é forçado a obedecer a uma ordem curta.",
           basica("padrão", "curto", "1 pessoa", "rodadas",
                  "Dê uma ordem que o alvo possa ouvir. Fuja: gasta o turno se afastando de você. Largue: solta o que "
                  "segura e não pode pegar de volta até o próximo turno. Pare: fica pasmo. Sente-se: senta no chão e não "
                  "se levanta até o próximo turno. Venha: gasta o turno se aproximando de você.",
                  rodadas=1, resistencia=("Vontade", "anula")),
           muda(2, "Como a básica, em qualquer ser, com mais uma ordem. Sofra: o alvo sofre 3d8 de dano de Conhecimento "
                   "e fica abalado por 1 rodada.", dano("3d8", "Conhecimento", opcao="Sofra"), em_que="1 ser"),
           muda(5, "Como a básica, mas escolha entre afetar até 5 seres ou ter mais uma ordem. Ataque: o alvo usa a ação "
                   "agredir, com tudo o que tem, contra outro alvo à sua escolha em alcance médio.",
                em_que="até 5 seres, ou 1 pessoa com a ordem Ataque", circulo=3, afinidade=True)),

    ritual(62, "Polarização Caótica", 1, "Energia",
           "Uma aura magnética atrai ou repele objetos.",
           basica("padrão", "curto", "você", "sustentada",
                  "Escolha um efeito. Atrair: com uma ação de movimento, puxa para suas mãos ou seus pés um objeto "
                  "metálico de até 2 espaços. Repelir: você repele objetos de até 2 espaços e recebe resistência 5 a "
                  "balístico, corte, impacto e perfuração.",
                  resiste(FISICOS, 5, opcao="Repelir"), resistencia=("Vontade", "anula")),
           muda(2, "Você arremessa até 10 objetos, ou 10 espaços no total, que estejam a até 3m uns dos outros. Cada "
                   "espaço causa de 1 (objeto macio) a 1d6 (duro ou afiado) de dano de impacto em quem estiver no "
                   "caminho. Seres dentro desse limite também podem ser arremessados, se não passarem em Vontade, e "
                   "sofrem 1d6 a cada 3m se baterem em algo sólido.",
                dano(None, "impacto", mais=1, opcao="Objeto macio", quando="cada espaço arremessado"),
                dano("1d6", "impacto", opcao="Objeto duro ou afiado", quando="cada espaço arremessado"),
                dano("1d6", "impacto", opcao="Ser arremessado", quando="cada 3m até bater em algo sólido"),
                sem="efeitos", duracao="instantânea", resistencia=("Reflexos", "reduz à metade")),
           muda(5, "Com uma ação de movimento, você levita e move por até 9m um ser ou objeto de até 10 espaços. Um ser "
                   "anula o efeito, em si ou no que carrega, se passar em Vontade. O alvo cai se sair do alcance ou se "
                   "o efeito acabar.", sem="efeitos", alcance="médio", duracao="instantânea")),

    ritual(70, "Tecer Ilusão", 1, "Conhecimento",
           "Cria uma ilusão de imagem ou de som.",
           basica("padrão", "médio", "ilusão de até 4 cubos de 1,5m", "cena",
                  "Você cria uma imagem ou um som simples, sem cheiro, textura nem temperatura. Tudo atravessa a ilusão "
                  "sem sofrer dano. Ela some se você sair do alcance.",
                  onde="efeito", resistencia=("Vontade", "desacredita")),
           muda(2, "A ilusão junta imagem e som e pode ter sons complexos, cheiro, temperatura e textura. Objetos a "
                   "atravessam, mas seres só passam por ela se passarem em Vontade. Com uma ação livre por rodada, você a "
                   "move ou muda o som. Quando você para de sustentar, ela dura mais 1 rodada.",
                em_que="ilusão de até 8 cubos de 1,5m", duracao="sustentada", circulo=2),
           muda(5, "Você cria a ilusão de um perigo mortal. Ao conjurar e no início de cada turno seu, quem interage com "
                   "ela faz um teste de Vontade e, se falhar, sofre 6d6 de dano de Conhecimento. Quem passa em dois "
                   "testes seguidos fica livre do efeito.",
                dano("6d6", "Conhecimento", resultado="falhou", quando="ao conjurar e no início de cada turno seu"),
                circulo=3)),

    ritual(74, "Terceiro Olho", 1, "Conhecimento",
           "Você enxerga auras paranormais.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você vê, em alcance longo, a aura de rituais, itens amaldiçoados e criaturas, com o elemento e a força "
                  "dela: fraca (1º círculo ou VD até 80), moderada (2º e 3º círculos ou VD de 81 a 280) ou poderosa (4º "
                  "círculo ou VD 281 ou mais). Com uma ação de movimento, descobre se um ser em alcance médio tem poderes "
                  "paranormais ou conjura rituais, e de quais elementos."),
           muda(2, "Como a básica, mas dura 1 dia.", duracao="1 dia"),
           muda(5, "Como a básica. Você também vê objetos e seres invisíveis, como formas translúcidas.")),

    ritual(83, "Esfolar", 1, "Sangue",
           "Agulhas e lâminas de sangue cortam o alvo e o deixam sangrando.",
           basica("padrão", "curto", "1 ser", "instantânea",
                  "O alvo sofre 3d4+3 de dano de corte e fica sangrando. Se passar no teste, sofre metade do dano e evita "
                  "a condição.", dano("3d4", "corte", mais=3), resistencia=("Reflexos", "parcial")),
           muda(2, "Quem está na área sofre 5d4+5 de dano de corte e fica sangrando. Quem passa no teste sofre metade do "
                   "dano e evita a condição.", dano("5d4", "corte", mais=5),
                alcance="médio", onde="área", em_que="explosão com 6m de raio", circulo=2),
           muda(5, "Quem está na área sofre 10d4+10 de dano de corte e fica sangrando. Quem passa no teste sofre metade "
                   "do dano, mas ainda fica sangrando.", dano("10d4", "corte", mais=10),
                alcance="longo", onde="área", em_que="explosão com 6m de raio", circulo=3)),

    ritual(87, "Apagar as Luzes", 1, "Morte",
           "Apaga as luzes ao redor e faz você enxergar no escuro.",
           basica("padrão", "pessoal", "você", "instantânea",
                  "Toda fonte de luz em alcance curto de você se apaga, seja natural ou paranormal. O que for temporário, "
                  "como uma nuvem ou janela que bloqueia o sol, fica assim até o fim da cena. Você recebe visão no "
                  "escuro até o fim da cena."),
           muda(2, "Como a básica, mas apaga as luzes em alcance longo.", circulo=2),
           muda(5, "Como a básica, mas apaga as luzes em alcance longo, e até 5 outros seres nesse alcance também "
                   "recebem visão no escuro.", circulo=3)),

    ritual(91, "Desfazer Sinapses", 1, "Conhecimento",
           "Destrói neurônios do alvo, causando dano e frustração.",
           basica("padrão", "curto", "1 ser", "instantânea",
                  "O alvo, que precisa ter cérebro, sofre 2d6+2 de dano de Conhecimento e fica frustrado por 1 rodada. Se "
                  "passar no teste, sofre metade do dano e evita a condição.",
                  dano("2d6", "Conhecimento", mais=2), resistencia=("Vontade", "parcial")),
           muda(2, "Cada alvo, que precisa ter cérebro, sofre 3d6+3 de dano de Conhecimento e fica frustrado por 1 "
                   "rodada. Quem passa no teste sofre metade do dano e evita a condição.",
                dano("3d6", "Conhecimento", mais=3), alcance="longo", em_que="até 5 seres", circulo=2),
           muda(5, "O alvo, que precisa ter cérebro, sofre 8d6+8 de dano de Conhecimento e fica esmorecido por 1 rodada. "
                   "Se passar no teste, sofre metade do dano e fica frustrado em vez disso.",
                dano("8d6", "Conhecimento", mais=8), alcance="extremo", circulo=3)),

    ritual(95, "Overclock", 1, "Energia",
           "Força um aparelho eletrônico a entregar a informação, por meio de um jogo de estátua.",
           basica("reação", "pessoal", "você", "instantânea",
                  "Use ao fazer um teste de Tecnologia com um objeto eletrônico, mesmo depois de saber o resultado. O "
                  "mestre toca uma música, e você mexe os dedos como se digitasse. Quando ele a pausa, você precisa ficar "
                  "imóvel. Se chegar ao fim sem errar, consegue a informação. Depois disso, o objeto fica impossível de "
                  "usar. A mesa pode trocar o jogo por outro."),
           muda(2, "Como a básica, mas você só falha se errar duas vezes no jogo.", circulo=2),
           muda(5, "Como a básica, mas você só falha se errar três vezes no jogo.", circulo=3)),
]
