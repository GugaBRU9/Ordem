"""Rituais de 2º círculo. O formato está explicado em formato.py."""

from rituais.formato import basica, dano, muda, pv_temporarios, resiste, ritual, soma

RESISTENCIAS = ("Fortitude", "Reflexos", "Vontade")
CONTRA_O_PARANORMAL = "contra rituais e habilidades de criaturas paranormais"


def _um_ou_outro(atributos, valor):
    """O alvo escolhe um dos dois atributos."""
    return [efeito for sigla, nome in atributos for efeito in soma(sigla, valor, opcao=nome)]


FISICO = (("AGI", "Agilidade"), ("FOR", "Força"))
MENTE = (("INT", "Intelecto"), ("PRE", "Presença"))

RITUAIS = [
    ritual(6, "Aprimorar Físico", 2, "Sangue",
           "O alvo fica mais ágil ou mais forte.",
           basica("padrão", "toque", "1 ser", "cena",
                  "O alvo recebe +1 em Agilidade ou Força, à escolha dele.", _um_ou_outro(FISICO, 1)),
           muda(3, "O alvo recebe +2 em Agilidade ou Força, à escolha dele.", _um_ou_outro(FISICO, 2), circulo=3),
           muda(7, "O alvo recebe +3 em Agilidade ou Força, à escolha dele.", _um_ou_outro(FISICO, 3),
                circulo=4, afinidade=True)),

    ritual(7, "Aprimorar Mente", 2, "Conhecimento",
           "O alvo fica mais inteligente ou mais presente.",
           basica("padrão", "toque", "1 ser", "cena",
                  "O alvo recebe +1 em Intelecto ou Presença, à escolha dele. O aumento não dá PE, perícias treinadas "
                  "nem graus de treinamento.", _um_ou_outro(MENTE, 1)),
           muda(3, "O alvo recebe +2 em Intelecto ou Presença, à escolha dele. O aumento não dá PE, perícias treinadas "
                   "nem graus de treinamento.", _um_ou_outro(MENTE, 2), circulo=3),
           muda(7, "O alvo recebe +3 em Intelecto ou Presença, à escolha dele. O aumento não dá PE, perícias treinadas "
                   "nem graus de treinamento.", _um_ou_outro(MENTE, 3), circulo=4, afinidade=True)),

    ritual(12, "Chamas do Caos", 2, "Energia",
           "Você manipula o calor e o fogo.",
           basica("padrão", "curto", "depende do efeito escolhido", "cena",
                  "Escolha um efeito. Chamejar: uma arma corpo a corpo causa +1d6 de dano de fogo. Esquentar: um objeto "
                  "sofre 1d6 de dano de fogo por rodada e causa o mesmo em quem o segura ou veste; uma ação completa o "
                  "resfria e encerra o ritual. Extinguir: apaga uma chama Grande ou menor e cria fumaça com 3m de raio, "
                  "que dá camuflagem leve. Modelar: move uma chama Grande ou menor por 9m por rodada, com uma ação livre, "
                  "e ela causa 3d6 de dano de fogo em quem atravessar, uma vez por rodada.",
                  dano("1d6", "fogo", opcao="Chamejar", quando="cada ataque com a arma"),
                  dano("1d6", "fogo", opcao="Esquentar", quando="cada rodada"),
                  dano("3d6", "fogo", opcao="Modelar", quando="ao atravessar um ser, uma vez por rodada")),
           muda(3, "Uma vez por rodada, com uma ação de movimento, você lança uma labareda em um alvo em alcance curto, "
                   "que causa 4d6 de dano de Energia.",
                dano("4d6", "Energia", quando="uma vez por rodada, com uma ação de movimento"),
                em_que="1 ser por rodada", duracao="sustentada", resistencia=("Reflexos", "reduz à metade")),
           muda(7, "Uma vez por rodada, com uma ação de movimento, você lança uma labareda em um alvo em alcance curto, "
                   "que causa 8d6 de dano de Energia.",
                dano("8d6", "Energia", quando="uma vez por rodada, com uma ação de movimento"),
                como="discente", circulo=3)),

    ritual(20, "Contenção Fantasmagórica", 2, "Energia",
           "Laços de Energia agarram o alvo.",
           basica("padrão", "médio", "1 ser", "cena",
                  "Três laços deixam o alvo agarrado. Com uma ação padrão, ele testa Atletismo contra a DT do ritual e, se "
                  "passar, destrói um laço, mais um a cada 5 pontos acima da DT. Cada laço também pode ser atacado: Defesa "
                  "10, 10 PV, RD 5 e imune a Energia. Sem laços, o ritual acaba. Eles afetam criaturas incorpóreas.",
                  resistencia=("Reflexos", "anula")),
           muda(3, "Como a básica, mas são 6 laços, divididos entre os alvos que você escolher, com pelo menos 2 em cada.",
                em_que="até 3 seres", circulo=3),
           muda(5, "Como a discente. Além disso, cada laço destruído causa 2d6+2 de dano de Energia no alvo agarrado.",
                dano("2d6", "Energia", mais=2, quando="cada laço destruído"), como="discente", circulo=3, afinidade=True)),

    ritual(28, "Desacelerar Impacto", 2, "Morte",
           "O alvo cai devagar e não se machuca.",
           basica("reação", "curto", "1 ser, ou objetos que somem até 10 espaços", "especial",
                  "O alvo cai 18m por rodada, sem sofrer dano. Um projétil em queda ou disparado causa metade do dano. Só "
                  "funciona em queda livre ou parecido, e não freia golpes. Dura até o alvo chegar ao solo ou até o fim da "
                  "cena."),
           None,
           muda(3, "Como a básica, mas em um peso bem maior.", em_que="seres ou objetos que somem até 100 espaços")),

    ritual(29, "Descarnar", 2, "Sangue",
           "Lacerações se abrem no corpo do alvo e causam hemorragia.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "O alvo sofre 6d8 de dano, metade de corte e metade de Sangue, e fica com hemorragia. No início de cada "
                  "turno, faz um teste de Fortitude e, se falhar, sofre 2d8 de dano de Sangue; dois sucessos seguidos "
                  "estancam a hemorragia. Se passar no primeiro teste, sofre metade do dano e evita a hemorragia.",
                  dano("6d8", "corte", outra_metade="Sangue"),
                  dano("2d8", "Sangue", resultado="falhou", quando="hemorragia, no início de cada turno do alvo"),
                  resistencia=("Fortitude", "parcial")),
           muda(3, "Como a básica, mas com 10d8 de dano, metade de corte e metade de Sangue, e hemorragia de 4d8.",
                dano("10d8", "corte", outra_metade="Sangue"),
                dano("4d8", "Sangue", resultado="falhou", quando="hemorragia, no início de cada turno do alvo"),
                circulo=3),
           muda(7, "Seus ataques corpo a corpo causam +4d8 de dano de Sangue e sempre deixam o alvo com hemorragia: 2d8 de "
                   "dano de Sangue no início de cada turno em que ele falhar em Fortitude.",
                dano("4d8", "Sangue", quando="cada ataque corpo a corpo seu"),
                dano("2d8", "Sangue", resultado="falhou", quando="hemorragia, no início de cada turno do alvo"),
                em_que="você", duracao="sustentada", circulo=3, afinidade=True)),

    ritual(30, "Detecção de Ameaças", 2, "Conhecimento",
           "Você pressente perigos ao redor.",
           basica("padrão", "pessoal", "esfera com 18m de raio", "cena",
                  "Quando um ser hostil ou armadilha entra na área, você sente o perigo e pode gastar uma ação de movimento "
                  "para testar Percepção (DT 20). Se passar, sabe a direção e a distância dele.", onde="área"),
           muda(3, "Como a básica. Você também não fica desprevenido contra perigos detectados e recebe +5 em testes de "
                   "resistência contra armadilhas.",
                soma(RESISTENCIAS, 5, situacao="contra armadilhas"), circulo=3),
           muda(5, "Como a discente, mas dura 1 dia.", como="discente", duracao="1 dia", circulo=4)),

    ritual(32, "Dissonância Acústica", 2, "Energia",
           "Uma área onde ninguém ouve nem conjura rituais.",
           basica("padrão", "médio", "esfera com 6m de raio", "sustentada",
                  "Todos os seres na área ficam surdos e não podem conjurar rituais.", onde="área"),
           muda(1, "O objeto emana uma área de silêncio com 3m de raio. Só quem carrega o objeto contra a própria vontade "
                   "faz o teste.", onde="alvo", em_que="1 objeto", resistencia=("Vontade", "anula")),
           muda(3, "Nenhum som sai da área, mas quem está dentro fala, ouve e conjura rituais normalmente.",
                duracao="cena", circulo=3)),

    ritual(35, "Eco Espiral", 2, "Morte",
           "Uma cópia de cinzas devolve ao alvo o dano que ele sofreu.",
           basica("padrão", "curto", "1 ser", "rodadas",
                  "No início do seu próximo turno, gaste uma ação padrão para se concentrar na cópia. No turno seguinte, "
                  "gaste outra para descarregá-la: o alvo sofre dano de Morte igual ao que sofreu na rodada da "
                  "concentração. Se não gastar uma das ações, o ritual acaba sem efeito.",
                  rodadas=2, resistencia=("Fortitude", "reduz à metade")),
           muda(3, "Como a básica, mas com uma cópia para cada alvo.", em_que="até 5 seres"),
           muda(7, "Como a básica, mas você pode se concentrar nas duas primeiras rodadas e descarregar na terceira.",
                duracao="rodadas", rodadas=3, circulo=4, afinidade=True)),

    ritual(39, "Esconder dos Olhos", 2, "Conhecimento",
           "Você fica invisível por um instante.",
           basica("livre", "pessoal", "você", "rodadas",
                  "Você e seu equipamento ficam invisíveis: camuflagem total, +15 em Furtividade, e quem não o vê fica "
                  "desprevenido contra seus ataques. Acaba se você atacar ou usar uma habilidade hostil. Objetos que você "
                  "pega somem, os que solta reaparecem, e a luz que você carrega continua visível.",
                  soma("Furtividade", 15), rodadas=1),
           muda(3, "Você e os aliados a até 3m ficam invisíveis, como na básica. A esfera acompanha você, e quem sai dela "
                   "ou faz algo hostil volta a ser visto.",
                onde="área", em_que="esfera com 3m de raio em volta de você", duracao="sustentada", circulo=3),
           muda(7, "O alvo fica invisível, como na básica, mas o efeito não acaba se ele atacar ou fizer algo hostil.",
                execucao="padrão", alcance="toque", em_que="1 ser", duracao="sustentada", circulo=4, afinidade=True)),

    ritual(43, "Flagelo de Sangue", 2, "Sangue",
           "Uma marca na pele castiga o alvo que desobedece à sua ordem.",
           basica("padrão", "toque", "1 pessoa", "cena",
                  "Dê uma ordem ao marcar o alvo. A cada rodada em que desobedecer, ele sofre 10d6 de dano de Sangue e fica "
                  "enjoado pela rodada. Se passar no teste, sofre metade do dano e evita a condição; dois sucessos seguidos "
                  "apagam a marca.", dano("10d6", "Sangue", quando="cada rodada em que o alvo desobedecer"),
                  resistencia=("Fortitude", "parcial")),
           muda(3, "Como a básica, mas em qualquer ser que não seja criatura de Sangue.",
                em_que="1 ser, exceto criaturas de Sangue", circulo=3),
           muda(7, "Como a discente, mas dura 1 dia.", como="discente", duracao="1 dia", circulo=4, afinidade=True)),

    ritual(46, "Hemofagia", 2, "Sangue",
           "Você arranca o sangue do alvo e se cura com ele.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "O alvo sofre 6d6 de dano de Sangue, e você recupera PV iguais à metade do dano causado.",
                  dano("6d6", "Sangue"), resistencia=("Fortitude", "reduz à metade")),
           muda(3, "Como parte da conjuração, você faz um ataque corpo a corpo contra o alvo. Se acertar, soma 6d6 de dano "
                   "de Sangue ao dano do ataque e recupera PV iguais à metade do total.",
                dano("6d6", "Sangue", quando="se o ataque acertar"), resistencia=None),
           muda(7, "A cada rodada, você pode gastar uma ação padrão para tocar um ser e causar 4d6 de dano de Sangue, "
                   "recuperando PV iguais à metade do dano causado.",
                dano("4d6", "Sangue", quando="cada toque, com uma ação padrão"),
                alcance="pessoal", em_que="você", duracao="cena", circulo=4)),

    ritual(48, "Invadir Mente", 2, "Conhecimento",
           "Você fere a mente do alvo ou liga a mente de duas pessoas.",
           basica("padrão", "médio", "1 ser", "instantânea",
                  "Escolha um efeito. Rajada Mental: o alvo sofre 6d6 de dano de Conhecimento e fica atordoado por 1 rodada "
                  "(uma vez por cena); se passar no teste, sofre metade do dano e evita a condição. Ligação Telepática: ao "
                  "toque, 2 pessoas voluntárias se comunicam a qualquer distância por 1 dia, sem teste.",
                  dano("6d6", "Conhecimento", opcao="Rajada Mental"), resistencia=("Vontade", "parcial")),
           muda(3, "Rajada Mental: como a básica, com 10d6 de dano. Ligação Telepática: por 1 dia, você gasta uma ação de "
                   "movimento para ver e ouvir pelos sentidos do alvo tocado; um alvo involuntário pode passar em Vontade "
                   "para suprimir o ritual por 1 hora.",
                dano("10d6", "Conhecimento", opcao="Rajada Mental"), circulo=3),
           muda(7, "Rajada Mental: como a básica, com 10d6 de dano em cada ser escolhido. Ligação Telepática: como a "
                   "básica, entre até 5 pessoas.",
                dano("10d6", "Conhecimento", opcao="Rajada Mental"), em_que="seres escolhidos", circulo=4)),

    ritual(51, "Localização", 2, "Conhecimento",
           "Você sente onde está uma pessoa ou objeto.",
           basica("padrão", "pessoal", "círculo com 90m de raio", "cena",
                  "Pense em uma pessoa ou objeto, em termos gerais ou específicos, e saiba a direção e a distância do mais "
                  "próximo na área. Você pode se mover para continuar procurando. Algo muito específico exige uma imagem "
                  "mental precisa, senão o ritual falha. Uma camada fina de chumbo o bloqueia.", onde="área"),
           muda(3, "O alvo descobre o caminho mais direto para entrar ou sair de um lugar. Não serve para achar pessoas nem "
                   "objetos.", alcance="toque", onde="alvo", em_que="1 pessoa", duracao="1 hora"),
           muda(7, "Como a básica, em uma área muito maior.", em_que="círculo com 1km de raio", circulo=4)),

    ritual(55, "Miasma Entrópico", 2, "Morte",
           "Uma explosão tóxica fere e enjoa quem está na área.",
           basica("padrão", "médio", "nuvem com 6m de raio", "instantânea",
                  "Seres na área sofrem 4d8 de dano químico e ficam enjoados por 1 rodada. Quem passa no teste sofre metade "
                  "do dano e evita a condição.", dano("4d8", "químico"), onde="área", resistencia=("Fortitude", "parcial")),
           muda(3, "Seres na área sofrem 6d8 de dano de Morte e ficam enjoados por 1 rodada. Quem passa no teste sofre "
                   "metade do dano e evita a condição.", dano("6d8", "Morte")),
           muda(7, "Como a discente, mas a nuvem fica por 3 rodadas, e quem começa o turno nela sofre o dano de novo.",
                dano("6d8", "Morte", quando="ao conjurar e no início do turno de quem está na área"),
                como="discente", duracao="rodadas", rodadas=3, circulo=3)),

    ritual(59, "Paradoxo", 2, "Morte",
           "Uma implosão de tempo distorcido fere quem está na área.",
           basica("padrão", "médio", "esfera com 6m de raio", "instantânea",
                  "Todos os seres na área sofrem 6d6 de dano de Morte.", dano("6d6", "Morte"), onde="área",
                  resistencia=("Fortitude", "reduz à metade")),
           muda(3, "Você cria uma esfera que causa 4d6 de dano de Morte em qualquer ser no mesmo espaço, uma vez por rodada. "
                   "Com uma ação de movimento, você a faz voar 9m.",
                dano("4d6", "Morte", quando="ao ocupar o mesmo espaço, uma vez por rodada"),
                onde="efeito", em_que="esfera com 1,5m de diâmetro", duracao="cena"),
           muda(7, "Todos os seres na área sofrem 13d6 de dano de Morte. Quem cair a 0 PV por esse dano morre na hora, virando "
                   "cinzas, se falhar em outro teste de Fortitude.", dano("13d6", "Morte"), circulo=4)),

    ritual(65, "Proteção contra Rituais", 2, "Medo",
           "Uma aura de Medo protege o alvo de efeitos paranormais.",
           basica("padrão", "toque", "1 ser", "cena",
                  "O alvo recebe resistência 5 a dano paranormal e +5 em testes de resistência contra rituais e habilidades "
                  "de criaturas paranormais.",
                  resiste("paranormal", 5), soma(RESISTENCIAS, 5, situacao=CONTRA_O_PARANORMAL)),
           muda(3, "Como a básica, em cada ser tocado.", em_que="até 5 seres", circulo=3),
           muda(6, "Cada alvo recebe resistência 10 a dano paranormal e +10 em testes de resistência contra rituais e "
                   "habilidades de criaturas paranormais.",
                resiste("paranormal", 10), soma(RESISTENCIAS, 10, situacao=CONTRA_O_PARANORMAL),
                em_que="até 5 seres", circulo=4)),

    ritual(67, "Rejeitar Névoa", 2, "Medo",
           "Um redemoinho de névoa atrapalha os rituais conjurados nele.",
           basica("padrão", "curto", "nuvem com 6m de raio", "cena",
                  "Rituais conjurados na área custam +2 PE por círculo, e a execução sobe um passo: livre, movimento, padrão, "
                  "completa, duas rodadas. Anula Cinerária, a menos que quem a conjurou gaste uma ação completa por rodada; "
                  "nesse caso, um ritual neutraliza o outro.", onde="área"),
           muda(2, "Como a básica. Além disso, a DT para resistir a rituais conjurados na área diminui em 5.",
                soma("dt_rituais", -5, situacao="ao conjurar dentro da névoa")),
           muda(5, "Como a discente. Além disso, rituais conjurados na área causam o dano mínimo.", como="discente")),

    ritual(69, "Sopro do Caos", 2, "Energia",
           "Você controla as massas de ar.",
           basica("padrão", "médio", "depende do efeito escolhido", "sustentada",
                  "Escolha um efeito. Ascender: ergue um ser ou objeto Médio, que fica vulnerável; com uma ação de "
                  "movimento, você o sobe ou desce 6m por rodada, até 30m de altura, e um alvo involuntário testa Fortitude "
                  "em cada turno para se livrar. Também derruba alvos voadores, com Ocultismo no lugar de Luta. Sopro: um "
                  "cone de 4,5m empurra alvos Médios ou menores, com Ocultismo no lugar de Luta; manter custa uma ação "
                  "padrão por turno. Vento: cria vento forte, ou aumenta ou reduz o que já existe; manter custa uma ação de "
                  "movimento.", onde="área", resistencia=("Fortitude", "anula")),
           muda(3, "Como a básica, mas também afeta alvos Grandes."),
           muda(9, "Como a básica, mas também afeta alvos Grandes e Enormes.")),

    ritual(71, "Tela de Ruído", 2, "Energia",
           "Uma película de Energia absorve impactos.",
           basica("padrão", "pessoal", "você", "cena",
                  "Você recebe 30 PV temporários, que só absorvem dano balístico, de corte, de impacto ou de perfuração. Ou "
                  "então conjura como reação ao sofrer dano e recebe resistência 15, só contra esse dano.",
                  pv_temporarios(mais=30, opcao="Película", quando="só contra dano balístico, corte, impacto e perfuração"),
                  soma("resistencia_todos", 15, opcao="Reação", situacao="só contra o dano que causou a reação")),
           muda(3, "Como a básica, mas com 60 PV temporários ou resistência 30.",
                pv_temporarios(mais=60, opcao="Película", quando="só contra dano balístico, corte, impacto e perfuração"),
                soma("resistencia_todos", 30, opcao="Reação", situacao="só contra o dano que causou a reação")),
           muda(7, "Uma esfera imóvel, do tamanho do alvo, se forma em volta dele. Nada passa por ela, nem seres, nem "
                   "objetos, nem dano, mas dá para respirar dentro.",
                sem="tudo", alcance="curto", em_que="1 ser ou objeto Enorme ou menor", resistencia=("Reflexos", "anula"),
                circulo=4)),

    ritual(77, "Transfusão Vital", 2, "Sangue",
           "Você dá seus próprios PV para curar outro ser.",
           basica("padrão", "toque", "1 ser", "instantânea",
                  "Você perde até 30 PV, e o alvo recupera a mesma quantidade. Você não pode ficar com menos de 1 PV."),
           muda(3, "Você perde até 50 PV, e o alvo recupera a mesma quantidade. Você não pode ficar com menos de 1 PV.",
                circulo=3),
           muda(7, "Você perde até 100 PV, e o alvo recupera a mesma quantidade. Você não pode ficar com menos de 1 PV.",
                circulo=4)),

    ritual(78, "Velocidade Mortal", 2, "Morte",
           "O tempo corre mais rápido para o alvo, que ganha ações extras.",
           basica("padrão", "curto", "1 ser", "sustentada",
                  "O alvo tem uma ação de movimento a mais por turno, que não serve para conjurar rituais."),
           muda(3, "O alvo tem uma ação padrão a mais por turno, que não serve para conjurar rituais."),
           muda(7, "Cada alvo tem uma ação de movimento a mais por turno, que não serve para conjurar rituais.",
                em_que="alvos escolhidos", circulo=4, afinidade=True)),

    ritual(84, "Sede de Adrenalina", 2, "Sangue",
           "Um transe de Sangue refaz um teste físico ou segura uma pancada.",
           basica("reação", "pessoal", "você", "instantânea",
                  "Uma vez por rodada, escolha um uso. Ao falhar em Acrobacia ou Atletismo: repete o teste com Presença no "
                  "lugar do atributo. Ao sofrer dano de impacto: reduz esse dano em 20, mas fica atordoado por 1 rodada.",
                  soma("resistencia_impacto", 20, opcao="Reduzir dano", situacao="só contra o dano que causou a reação")),
           muda(3, "Como a básica, mas reduz o dano de impacto em 40.",
                soma("resistencia_impacto", 40, opcao="Reduzir dano", situacao="só contra o dano que causou a reação")),
           muda(7, "Como a básica, mas reduz o dano de impacto em 70.",
                soma("resistencia_impacto", 70, opcao="Reduzir dano", situacao="só contra o dano que causou a reação"),
                circulo=4, afinidade=True)),

    ritual(88, "Língua Morta", 2, "Morte",
           "Um cadáver volta a se mexer para responder às suas perguntas.",
           basica("padrão", "toque", "1 cadáver humano", "sustentada",
                  "O cadáver responde uma pergunta por rodada, sem teste, por até 3 rodadas. A clareza depende do estado do "
                  "corpo, a critério do mestre. Se você parar antes, ele vira Lodo. Depois da terceira resposta, vira um "
                  "esqueleto de Lodo."),
           muda(3, "Como a básica, por até 4 rodadas. No fim da quarta, o cadáver vira um enraizado."),
           muda(7, "Como a básica, por até 5 rodadas. No fim da quinta, o cadáver vira uma marionete.",
                circulo=4, afinidade=True)),

    ritual(92, "Aurora da Verdade", 2, "Conhecimento",
           "Uma luz dourada obriga quem está nela a dizer a verdade.",
           basica("padrão", "curto", "esfera com 3m de raio", "sustentada",
                  "Quem está na área, inclusive você, só pode dizer a verdade. Quem passa no teste consegue mentir, mas "
                  "Intuição ainda pode perceber. Ninguém consegue se esconder, ter camuflagem ou ficar invisível na luz.",
                  onde="área", resistencia=("Vontade", "parcial")),
           muda(3, "Como a básica, mas você não é afetado.", alcance="médio", em_que="esfera com 9m de raio"),
           muda(7, "Como a discente. Além disso, você ouve tudo o que é dito na área, a qualquer distância.",
                como="discente", alcance="longo", duracao="cena", circulo=4, afinidade=True)),

    ritual(96, "Tremeluzir", 2, "Energia",
           "Seu corpo pisca como uma tela e atravessa objetos sólidos.",
           basica("padrão", "pessoal", "você", "sustentada",
                  "Você e o que carrega atravessam objetos sólidos. Cada objeto custa uma ação de movimento e tem 25% de "
                  "chance (1 em 1d4) de não ser atravessado. Você não fica incorpóreo. Em perseguições, pode cortar caminho "
                  "sem a penalidade em Atletismo. Você sofre 1d4 de dano de Energia por rodada, que ignora resistência, e "
                  "mais 1d4 se terminar a rodada dentro de um objeto.",
                  dano("1d4", "Energia", quando="cada rodada ativo, em quem está sob o ritual; ignora resistência"),
                  dano("1d4", "Energia", quando="ao terminar a rodada dentro de um objeto; ignora resistência")),
           muda(3, "Como a básica, mas em outro ser.", alcance="toque", em_que="1 ser voluntário"),
           muda(7, "Como a básica, mas em vários seres.", alcance="curto", em_que="até 5 seres voluntários", circulo=4)),
]
