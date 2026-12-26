"""Poderes de trilha: ganhos em NEX 10, 40, 65 e 99%. A trilha é o nome dela em classes.py.

As trilhas de sobrevivente usam estágios (2 e 4) no lugar do NEX.
"""

PODERES = [
    # ---------------------------------------------------------------- Combatente
    dict(id=198, nome="A Favorita", trilha="Aniquilador", ganho_no_nex=10,
         descricao="Escolha uma arma para ser sua favorita. A categoria dela diminui em I."),
    dict(id=199, nome="Técnica Secreta", trilha="Aniquilador", ganho_no_nex=40,
         descricao="A categoria da arma favorita passa a diminuir em II. Ao atacar com ela, você pode gastar 2 PE para usar um efeito, e +2 PE por efeito adicional. Amplo: atinge um alvo adicional no alcance e adjacente ao original, com o mesmo teste. Destruidor: +1 no multiplicador de crítico."),
    dict(id=200, nome="Técnica Sublime", trilha="Aniquilador", ganho_no_nex=65,
         descricao="Você adiciona efeitos à Técnica Secreta. Letal: +2 na margem de ameaça, ou +5 se for escolhido duas vezes. Perfurante: ignora até 5 pontos de resistência a dano do alvo."),
    dict(id=201, nome="Máquina de Matar", trilha="Aniquilador", ganho_no_nex=99,
         descricao="A categoria da arma favorita passa a diminuir em III. Ela recebe +2 na margem de ameaça e +1 dado de dano do mesmo tipo."),

    dict(id=202, nome="Inspirar Confiança", trilha="Comandante de Campo", ganho_no_nex=10,
         descricao="Você pode gastar uma reação e 2 PE para fazer um aliado em alcance curto rolar de novo um teste que acabou de fazer."),
    dict(id=203, nome="Estrategista", trilha="Comandante de Campo", ganho_no_nex=40,
         descricao="Você pode gastar uma ação padrão e 1 PE por aliado em alcance curto, até seu Intelecto em aliados. Eles ganham uma ação de movimento adicional no próximo turno deles."),
    dict(id=204, nome="Brecha na Guarda", trilha="Comandante de Campo", ganho_no_nex=65,
         descricao="Uma vez por rodada, quando um aliado causa dano em um inimigo em seu alcance curto, você pode gastar uma reação e 2 PE para que você ou outro aliado em alcance curto faça um ataque adicional contra ele. O alcance de Inspirar Confiança e Estrategista aumenta para médio."),
    dict(id=205, nome="Oficial Comandante", trilha="Comandante de Campo", ganho_no_nex=99,
         descricao="Você pode gastar uma ação padrão e 5 PE para que cada aliado que possa ver em alcance médio receba uma ação padrão adicional no próximo turno dele."),

    dict(id=206, nome="Técnica Letal", trilha="Guerreiro", ganho_no_nex=10,
         descricao="Você recebe +2 na margem de ameaça com todos os seus ataques corpo a corpo."),
    dict(id=207, nome="Revidar", trilha="Guerreiro", ganho_no_nex=40,
         descricao="Sempre que bloquear um ataque, você pode gastar uma reação e 2 PE para fazer um ataque corpo a corpo contra quem o atacou."),
    dict(id=208, nome="Força Opressora", trilha="Guerreiro", ganho_no_nex=65,
         descricao="Quando acerta um ataque corpo a corpo, você pode gastar 1 PE para derrubar ou empurrar o alvo com uma ação livre. Ao empurrar, recebe +5 para cada 10 de dano causado. Se derrubar, pode gastar 1 PE para fazer um ataque adicional contra o alvo caído."),
    dict(id=209, nome="Potência Máxima", trilha="Guerreiro", ganho_no_nex=99,
         descricao="Quando usa Ataque Especial com armas corpo a corpo, todos os bônus numéricos são dobrados."),

    dict(id=210, nome="Iniciativa Aprimorada", trilha="Operações Especiais", ganho_no_nex=10,
         descricao="Você recebe +5 em Iniciativa e uma ação de movimento adicional na primeira rodada."),
    dict(id=211, nome="Ataque Extra", trilha="Operações Especiais", ganho_no_nex=40,
         descricao="Uma vez por rodada, quando faz um ataque, você pode gastar 2 PE para fazer um ataque adicional."),
    dict(id=212, nome="Surto de Adrenalina", trilha="Operações Especiais", ganho_no_nex=65,
         descricao="Uma vez por rodada, você pode gastar 5 PE para realizar uma ação padrão ou de movimento adicional."),
    dict(id=213, nome="Sempre Alerta", trilha="Operações Especiais", ganho_no_nex=99,
         descricao="Você recebe uma ação padrão adicional no início de cada cena de combate."),

    dict(id=214, nome="Casca Grossa", trilha="Tropa de Choque", ganho_no_nex=10,
         descricao="Você recebe +1 PV para cada 5% de NEX e, quando faz um bloqueio, soma seu Vigor na resistência a dano recebida."),
    dict(id=215, nome="Cai Dentro", trilha="Tropa de Choque", ganho_no_nex=40,
         descricao="Quando um oponente em alcance curto ataca um aliado, você pode gastar uma reação e 1 PE para fazê-lo testar Vontade (DT Vigor). Se falhar, ele ataca você no lugar do aliado. Você precisa poder ser atacado por ele. Quem passa no teste fica imune até o fim da cena."),
    dict(id=216, nome="Duro de Matar", trilha="Tropa de Choque", ganho_no_nex=65,
         descricao="Ao sofrer dano não paranormal, você pode gastar uma reação e 2 PE para reduzi-lo à metade. Em NEX 85%, também funciona contra dano paranormal."),
    dict(id=217, nome="Inquebrável", trilha="Tropa de Choque", ganho_no_nex=99,
         descricao="Enquanto estiver machucado, você recebe +5 na Defesa e resistência a dano 5. Enquanto estiver morrendo, não fica indefeso e ainda pode agir, mas segue as regras de morte normalmente."),

    dict(id=218, nome="Carteirada", trilha="Agente Secreto", ganho_no_nex=10,
         descricao="Escolha Diplomacia ou Enganação. Você recebe treinamento nela ou, se já for treinado, +2. No início de cada missão, recebe documentos com privilégios especiais, como acesso a locais restritos, porte de armas de fogo e autoridade sobre investigações, a critério do mestre. São itens operacionais que não ocupam espaço. Membros de agências de segurança e veteranos em Crime podem desconfiar deles."),
    dict(id=219, nome="O Sorriso", trilha="Agente Secreto", ganho_no_nex=40,
         descricao="Você recebe +2 em Diplomacia e Enganação. Quando falha em um teste delas, pode gastar 2 PE para rolar de novo, uma vez por teste, aceitando o novo resultado. Uma vez por cena, pode fazer um teste de Diplomacia para acalmar a si mesmo."),
    dict(id=220, nome="Método Investigativo", trilha="Agente Secreto", ganho_no_nex=65,
         descricao="A urgência de cenas de investigação em que você esteja aumenta em 1 rodada. Quando o mestre rola na tabela de eventos de investigação, você pode gastar 2 PE para mudar o resultado para “sem evento”. O custo aumenta em +2 PE por uso adicional na cena."),
    dict(id=221, nome="Multifacetado", trilha="Agente Secreto", ganho_no_nex=99,
         descricao="Uma vez por cena, você pode gastar 5 de Sanidade para receber, até o fim da cena, todas as habilidades de até NEX 65% de uma trilha de combatente ou especialista, cumprindo os pré-requisitos dela. Não pode repetir a trilha na mesma missão, e essa Sanidade só é recuperada no fim da missão."),

    dict(id=222, nome="Rastrear o Paranormal", trilha="Caçador", ganho_no_nex=10,
         descricao="Você recebe treinamento em Sobrevivência ou, se já for treinado, +2 nela. Pode usá-la no lugar de Ocultismo para identificar criaturas e no lugar de Investigação e Percepção para encontrar rastros, pistas e criaturas com traços paranormais."),
    dict(id=223, nome="Estudar Fraquezas", trilha="Caçador", ganho_no_nex=40,
         descricao="Com uma pista ligada a um ser específico, você pode gastar uma ação de interlúdio para estudá-lo. Recebe uma informação útil sobre ele e +1 por pista em testes de perícia contra a criatura até o fim da missão. Cada pista dá uma única informação."),
    dict(id=224, nome="Atacar das Sombras", trilha="Caçador", ganho_no_nex=65,
         descricao="Você não sofre –1 dado em Furtividade por se mover ao deslocamento normal. Com uma arma silenciosa, a penalidade por atacar na mesma rodada diminui para –1 dado. Sua visibilidade inicial em cenas de furtividade é 1 ponto menor, podendo ser negativa."),
    dict(id=225, nome="Estudar a Presa", trilha="Caçador", ganho_no_nex=99,
         descricao="Ao usar Estudar Fraquezas contra uma criatura paranormal ou cultista, você pode tornar o tipo desse ser sua presa. Contra esse tipo, recebe +1 dado em testes de perícia, +1 na margem de ameaça e no multiplicador de crítico e resistência a dano 5. Só pode ter um tipo de presa por vez."),

    dict(id=226, nome="Ser Amaldiçoado", trilha="Monstruoso", ganho_no_nex=10,
         descricao="Você recebe treinamento em Ocultismo ou, se já for treinado, +2 nela. Escolha um elemento, que também será o da sua afinidade. Uma vez por dia, precisa executar uma etapa ritualística dele; se não fizer, sofre fome e sede. Se fizer, até o fim do dia recebe os efeitos do elemento. "
                   "Sangue: resistência a balístico e Sangue 5, faro e soma Vigor no dano de contra-ataques, mas –1 dado em Ciências e Intuição. "
                   "Morte: resistência a perfuração e Morte 5, imunidade a fadiga e soma Força nos PV, mas –1 dado em Diplomacia e Enganação. "
                   "Conhecimento: resistência a balístico e Conhecimento 5, visão no escuro e soma Intelecto na Defesa, mas –1 dado em Atletismo e Acrobacia. "
                   "Energia: resistência a corte, eletricidade, fogo e Energia 5 e soma Agilidade na RD do bloqueio, mas –1 dado em Investigação e Percepção."),
    dict(id=227, nome="Ser Macabro", trilha="Monstruoso", ganho_no_nex=40,
         descricao="A resistência da etapa ritualística aumenta para 10 e a penalidade em perícias para –2 dados. Ao executá-la, recebe também os efeitos do seu elemento. "
                   "Sangue: pode usar Força no lugar de Presença para os PE e gastar uma ação de movimento e PE (até sua Força) para recuperar 1d8 PV por PE. "
                   "Morte: +1 dado em Intimidação, pode usar Vigor para os PE, só morre ao iniciar quatro turnos morrendo na cena e não precisa comer nem beber, mas ainda sofre a fome paranormal da trilha. "
                   "Conhecimento: +1 em Intelecto e pode usar Intelecto para Enganação e para os PE. "
                   "Energia: pode usar Agilidade para os PE e, ao acertar um ataque corpo a corpo, gastar PE (até sua Agilidade) para causar +1d6 de dano de Energia por PE."),
    dict(id=228, nome="Ser Assustador", trilha="Monstruoso", ganho_no_nex=65,
         descricao="A resistência da etapa ritualística aumenta para 15, mas sua Presença diminui em 1 permanentemente. Ao executá-la, recebe também os efeitos do seu elemento. "
                   "Sangue: 50% de chance de ignorar o dano adicional de críticos e ataques furtivos e uma mordida (1d8, x2, perfuração); uma vez por rodada, ao agredir com outra arma, pode gastar 1 PE para atacar também com ela. "
                   "Morte: no início de cada turno morrendo, um teste de Vigor (DT 15) encerra a condição e o deixa com 1 PV; recupera 2 PE ao fazer um crítico em combate ou reduzir um inimigo a 0 PV. "
                   "Conhecimento: pode deixar de ser treinado em uma perícia para receber dados de bônus iguais ao seu Intelecto, gastos um por teste até o fim da cena; recupera a perícia no fim do próximo interlúdio. "
                   "Energia: a resistência inclui dano químico; com uma ação de movimento, drena uma fonte elétrica e recupera 1d4 PE (portátil), 2d4 (grande) ou 4d4 (do tamanho de uma casa), inutilizando-a."),
    dict(id=229, nome="Ser Aterrorizante", trilha="Monstruoso", ganho_no_nex=99,
         descricao="Os efeitos da etapa ritualística se tornam permanentes, mas ainda é preciso executá-la para evitar fome e sede. Você conta como criatura paranormal, e a resistência aumenta para 20. Recebe também os efeitos do seu elemento. "
                   "Sangue: –1 em Intelecto e +1 em Força; recupera 5 PV ao causar dano com a mordida (valor multiplicado em crítico); aprende Forma Monstruosa e, ao sofrer dano, deve passar em Vontade (DT 10 + dano) ou conjurá-lo na próxima ação padrão. "
                   "Morte: –1 em Presença e +1 em Vigor; imunidade a dano de Morte; se morrer, volta no dia seguinte, exceto se cair a 0 PV por fogo ou Energia; aprende Fim Inevitável. "
                   "Conhecimento: –1 em Força e +1 em Intelecto; Percepção às Cegas; aprende um ritual de Conhecimento de 4º círculo, mas, ao conjurá-lo, esquece tudo desde o início da cena. "
                   "Energia: –1 em Força e +1 em Agilidade; paira a 1,5m do chão com deslocamento 12m, passa por espaços minúsculos e é imune a paralisia física; aprende Deflagração de Energia, mas não se beneficia de itens vestidos e só manipula um objeto por vez, com a mente."),

    # -------------------------------------------------------------- Especialista
    dict(id=230, nome="Mira de Elite", trilha="Atirador de Elite", ganho_no_nex=10,
         descricao="Você recebe proficiência com armas de fogo que usam balas longas e soma seu Intelecto nas rolagens de dano com elas."),
    dict(id=231, nome="Disparo Letal", trilha="Atirador de Elite", ganho_no_nex=40,
         descricao="Quando usa a ação mirar, você pode gastar 1 PE para aumentar em +2 a margem de ameaça do próximo ataque que fizer até o fim do seu próximo turno."),
    dict(id=232, nome="Disparo Impactante", trilha="Atirador de Elite", ganho_no_nex=65,
         descricao="Quando ataca com uma arma de fogo, você pode gastar 2 PE para, em vez de causar dano, derrubar, desarmar, empurrar ou quebrar."),
    dict(id=233, nome="Atirar para Matar", trilha="Atirador de Elite", ganho_no_nex=99,
         descricao="Quando faz um acerto crítico com uma arma de fogo, você causa o dano máximo, sem rolar dados."),

    dict(id=234, nome="Ataque Furtivo", trilha="Infiltrador", ganho_no_nex=10,
         descricao="Uma vez por rodada, ao atingir um alvo desprevenido com um ataque corpo a corpo ou em alcance curto, ou um alvo que esteja flanqueando, você pode gastar 1 PE para causar +1d6 de dano do tipo da arma. O bônus aumenta para +2d6 em NEX 40%, +3d6 em NEX 65% e +4d6 em NEX 99%."),
    dict(id=235, nome="Gatuno", trilha="Infiltrador", ganho_no_nex=40,
         descricao="Você recebe +5 em Atletismo e Crime e pode percorrer seu deslocamento normal ao se esconder sem sofrer penalidade."),
    dict(id=236, nome="Assassinar", trilha="Infiltrador", ganho_no_nex=65,
         descricao="Você pode gastar uma ação de movimento e 3 PE para analisar um alvo em alcance curto. Até o fim do seu próximo turno, seu primeiro Ataque Furtivo que causar dano a ele tem os dados extras dobrados, e o alvo fica inconsciente ou morrendo, à sua escolha (Fortitude DT Agilidade evita)."),
    dict(id=237, nome="Sombra Fugaz", trilha="Infiltrador", ganho_no_nex=99,
         descricao="Quando faz um teste de Furtividade após atacar ou fazer outra ação chamativa, você pode gastar 3 PE para não sofrer a penalidade de –3 dados."),

    dict(id=238, nome="Paramédico", trilha="Médico de Campo", ganho_no_nex=10,
         descricao="Você pode usar uma ação padrão e 2 PE para curar 2d10 PV de si mesmo ou de um aliado adjacente. Pode curar +1d10 em NEX 40%, 65% e 99%, gastando +1 PE por dado adicional."),
    dict(id=239, nome="Equipe de Trauma", trilha="Médico de Campo", ganho_no_nex=40,
         descricao="Você pode usar uma ação padrão e 2 PE para remover uma condição negativa, exceto morrendo, de um aliado adjacente."),
    dict(id=240, nome="Resgate", trilha="Médico de Campo", ganho_no_nex=65,
         descricao="Uma vez por rodada, se estiver em alcance curto de um aliado machucado ou morrendo, você pode se aproximar dele com uma ação livre. Sempre que curar PV ou remover condições do aliado, vocês dois recebem +5 na Defesa até o início do seu próximo turno. Carregar um personagem ocupa metade dos espaços."),
    dict(id=241, nome="Reanimação", trilha="Médico de Campo", ganho_no_nex=99,
         descricao="Uma vez por cena, você pode gastar uma ação completa e 10 PE para trazer de volta à vida um personagem que morreu na mesma cena, exceto por dano massivo."),

    dict(id=242, nome="Eloquência", trilha="Negociador", ganho_no_nex=10,
         descricao="Você pode usar uma ação completa e 1 PE por alvo em alcance curto para testar Diplomacia, Enganação ou Intimidação contra a Vontade deles. Se vencer, ficam fascinados enquanto você se concentrar (uma ação padrão por rodada). Alvos hostis ou em combate recebem +5 e um novo teste por rodada. Quem passa fica imune por um dia."),
    dict(id=243, nome="Discurso Motivador", trilha="Negociador", ganho_no_nex=40,
         descricao="Você pode gastar uma ação padrão e 4 PE para que você e seus aliados em alcance curto recebam +1 dado em testes de perícia até o fim da cena. A partir de NEX 65%, pode gastar 8 PE para um total de +2 dados."),
    dict(id=244, nome="Eu Conheço um Cara", trilha="Negociador", ganho_no_nex=65,
         descricao="Uma vez por missão, você pode pedir um favor à sua rede de contatos, como trocar todo o equipamento do grupo, conseguir um local de descanso ou ser resgatado de uma cena. O mestre decide quando e quais favores são possíveis."),
    dict(id=245, nome="Truque de Mestre", trilha="Negociador", ganho_no_nex=99,
         descricao="Você pode gastar 5 PE para simular qualquer habilidade que tenha visto um aliado usar na cena. Ignora os pré-requisitos, mas paga todos os custos dela e usa seus próprios parâmetros."),

    dict(id=246, nome="Inventário Otimizado", trilha="Técnico", ganho_no_nex=10,
         descricao="Você soma seu Intelecto à sua Força para calcular sua capacidade de carga."),
    dict(id=247, nome="Remendão", trilha="Técnico", ganho_no_nex=40,
         descricao="Você pode gastar uma ação completa e 1 PE para remover a condição quebrado de um equipamento adjacente até o fim da cena. Equipamentos gerais têm a categoria reduzida em I para você."),
    dict(id=248, nome="Improvisar", trilha="Técnico", ganho_no_nex=65,
         descricao="Você pode gastar uma ação completa e 2 PE, mais 2 PE por categoria do item, para criar uma versão funcional de um equipamento geral. Ela segue as regras normais de espaço e categoria e se torna inútil no fim da cena."),
    dict(id=249, nome="Preparado para Tudo", trilha="Técnico", ganho_no_nex=99,
         descricao="Quando precisar de um item, exceto armas, você pode gastar uma ação de movimento e 3 PE por categoria dele para encontrá-lo na bolsa. Depois, ele segue as regras normais de inventário."),

    dict(id=250, nome="Conhecimento Prático", trilha="Bibliotecário", ganho_no_nex=10,
         descricao="Quando faz um teste de perícia, exceto Luta e Pontaria, você pode gastar 2 PE para usar Intelecto como atributo-base. Se tiver Conhecimento Aplicado, o custo diminui em 1 PE."),
    dict(id=251, nome="Leitor Contumaz", trilha="Bibliotecário", ganho_no_nex=40,
         descricao="Os dados de bônus da ação de interlúdio ler aumentam para 1d8 e valem para qualquer perícia. Ao usar esse bônus, você pode gastar 2 PE para aumentá-lo em +1 dado, de 1d8 para 2d8."),
    dict(id=252, nome="Rato de Biblioteca", trilha="Bibliotecário", ganho_no_nex=65,
         descricao="Uma vez por cena, em um ambiente com muitos livros, você pode gastar alguns minutos (ou uma rodada de investigação) para receber os benefícios da ação de interlúdio ler ou revisar caso."),
    dict(id=253, nome="A Força do Saber", trilha="Bibliotecário", ganho_no_nex=99,
         descricao="Seu Intelecto aumenta em +1 e você o soma no seu total de PE. Escolha uma perícia: o atributo-base dela passa a ser Intelecto."),

    dict(id=254, nome="Soluções Improvisadas", trilha="Perseverante", ganho_no_nex=10,
         descricao="Você pode gastar 2 PE para rolar de novo 1 dos dados de um teste que acabou de fazer, uma vez por teste, e ficar com o melhor resultado."),
    dict(id=255, nome="Fuga Obstinada", trilha="Perseverante", ganho_no_nex=40,
         descricao="Você recebe +1 dado em testes de perícia para fugir de um inimigo. Em perseguições, se for a presa, pode acumular até 4 falhas antes de ser pego."),
    dict(id=256, nome="Determinação Inquestionável", trilha="Perseverante", ganho_no_nex=65,
         descricao="Uma vez por cena, você pode gastar 5 PE e uma ação padrão para remover de si uma condição de medo, mental ou de paralisia. O mestre pode impedir a remoção de certas condições, como as causadas por doença."),
    dict(id=257, nome="Só Mais um Passo...", trilha="Perseverante", ganho_no_nex=99,
         descricao="Uma vez por rodada, quando sofre dano que reduziria seus PV a 0, você pode gastar 5 PE para ficar com 1 PV. Não funciona contra dano massivo."),

    dict(id=258, nome="Mascate", trilha="Muambeiro", ganho_no_nex=10,
         descricao="Você recebe treinamento em uma Profissão entre armeiro, engenheiro ou químico e +5 espaços de carga. Ao fabricar um item improvisado, a DT diminui em 10, em vez de 5."),
    dict(id=259, nome="Fabricação Própria", trilha="Muambeiro", ganho_no_nex=40,
         descricao="Você leva metade do tempo para fabricar itens mundanos: duas munições, explosivos ou consumíveis por ação de manutenção, e uma única ação para armas, proteções e equipamentos gerais. Não vale para itens modificados ou paranormais."),
    dict(id=260, nome="Laboratório de Campo", trilha="Muambeiro", ganho_no_nex=65,
         descricao="Você recebe treinamento em uma Profissão entre armeiro, engenheiro ou químico ou, se já for treinado em uma delas, +5 nela. Pode fabricar e consertar itens paranormais em campo. Fabricar um exige três ações de interlúdio, que não precisam ser seguidas."),
    dict(id=261, nome="Achado Conveniente", trilha="Muambeiro", ganho_no_nex=99,
         descricao="Você pode gastar uma ação completa e 5 PE para produzir um item de até categoria III, exceto paranormal, com uma justificativa aprovada pelo mestre. Ele deixa de funcionar no fim da cena."),

    # ----------------------------------------------------------------- Ocultista
    dict(id=262, nome="Ampliar Ritual", trilha="Conduíte", ganho_no_nex=10,
         descricao="Quando lança um ritual, você pode gastar +2 PE para aumentar o alcance em um passo (de curto para médio, de médio para longo ou de longo para extremo) ou dobrar a área de efeito."),
    dict(id=263, nome="Acelerar Ritual", trilha="Conduíte", ganho_no_nex=40,
         descricao="Uma vez por rodada, você pode aumentar o custo de um ritual em 4 PE para conjurá-lo com uma ação livre."),
    dict(id=264, nome="Anular Ritual", trilha="Conduíte", ganho_no_nex=65,
         descricao="Quando for alvo de um ritual, você pode gastar os mesmos PE pagos por ele e fazer um teste oposto de Ocultismo contra o conjurador. Se vencer, cancela todos os efeitos do ritual."),
    dict(id=265, nome="Canalizar o Medo", trilha="Conduíte", ganho_no_nex=99,
         descricao="Você aprende o ritual Canalizar o Medo."),

    dict(id=266, nome="Poder do Flagelo", trilha="Flagelador", ganho_no_nex=10,
         descricao="Ao conjurar um ritual, você pode pagar o custo com seus PV, à taxa de 2 PV por PE. Esses PV só podem ser recuperados com descanso."),
    dict(id=267, nome="Abraçar a Dor", trilha="Flagelador", ganho_no_nex=40,
         descricao="Sempre que sofrer dano não paranormal, você pode gastar uma reação e 2 PE para reduzi-lo à metade."),
    dict(id=268, nome="Absorver Agonia", trilha="Flagelador", ganho_no_nex=65,
         descricao="Sempre que reduz um ou mais inimigos a 0 PV com um ritual, você recebe PE temporários iguais ao círculo dele."),
    dict(id=269, nome="Medo Tangível", trilha="Flagelador", ganho_no_nex=99,
         descricao="Você aprende o ritual Medo Tangível."),

    dict(id=270, nome="Saber Ampliado", trilha="Graduado", ganho_no_nex=10,
         descricao="Você aprende um ritual de 1º círculo e, ao ganhar acesso a um novo círculo, mais um ritual dele. Eles não contam no limite de rituais."),
    dict(id=271, nome="Grimório Ritualístico", trilha="Graduado", ganho_no_nex=40,
         descricao="Você cria um grimório (1 espaço) com rituais de 1º ou 2º círculo em quantidade igual ao seu Intelecto, e inclui mais um ao ganhar acesso a um novo círculo. Eles não contam no limite de rituais. Para conjurá-los, precisa empunhar o grimório e gastar uma ação completa folheando-o. Se o perder, pode refazê-lo com duas ações de interlúdio."),
    dict(id=272, nome="Rituais Eficientes", trilha="Graduado", ganho_no_nex=65,
         descricao="A DT para resistir a todos os seus rituais aumenta em +5."),
    dict(id=273, nome="Conhecendo o Medo", trilha="Graduado", ganho_no_nex=99,
         descricao="Você aprende o ritual Conhecendo o Medo."),

    dict(id=274, nome="Mente Sã", trilha="Intuitivo", ganho_no_nex=10,
         descricao="Você recebe +5 em testes de resistência contra efeitos paranormais."),
    dict(id=275, nome="Presença Poderosa", trilha="Intuitivo", ganho_no_nex=40,
         descricao="Você soma sua Presença ao seu limite de PE por turno, apenas para conjurar rituais e sem afetar a DT."),
    dict(id=276, nome="Inabalável", trilha="Intuitivo", ganho_no_nex=65,
         descricao="Você recebe resistência a dano mental e paranormal 10. Quando passa em um teste de Vontade que reduziria à metade o dano de um efeito paranormal, não sofre dano nenhum."),
    dict(id=277, nome="Presença do Medo", trilha="Intuitivo", ganho_no_nex=99,
         descricao="Você aprende o ritual Presença do Medo."),

    dict(id=278, nome="Lâmina Maldita", trilha="Lâmina Paranormal", ganho_no_nex=10,
         descricao="Você aprende o ritual Amaldiçoar Arma. Se já o conhece, pode gastar +1 PE para conjurá-lo com uma ação de movimento. Ao conjurá-lo, pode usar Ocultismo no lugar de Luta ou Pontaria para atacar com a arma amaldiçoada."),
    dict(id=279, nome="Gladiador Paranormal", trilha="Lâmina Paranormal", ganho_no_nex=40,
         descricao="Sempre que acerta um ataque corpo a corpo em um inimigo, você recebe 2 PE temporários, até um máximo por cena igual ao seu limite de PE. Eles somem no fim da cena."),
    dict(id=280, nome="Conjuração Marcial", trilha="Lâmina Paranormal", ganho_no_nex=65,
         descricao="Uma vez por rodada, quando lança um ritual com execução de ação padrão, você pode gastar 2 PE para fazer um ataque corpo a corpo com uma ação livre."),
    dict(id=281, nome="Lâmina do Medo", trilha="Lâmina Paranormal", ganho_no_nex=99,
         descricao="Você aprende o ritual Lâmina do Medo."),

    dict(id=282, nome="Revelação do Mal", trilha="Exorcista", ganho_no_nex=10,
         descricao="Você recebe treinamento em Religião ou, se já for treinado, +2 nela. Pode usá-la no lugar de Investigação e Percepção para encontrar seres, rastros ou pistas com traços paranormais, e no lugar de Ocultismo."),
    dict(id=283, nome="Poder da Fé", trilha="Exorcista", ganho_no_nex=40,
         descricao="Você se torna veterano em Religião ou, se já for, recebe +1 dado nela. Quando falha em um teste de resistência, pode gastar 2 PE para repeti-lo usando Religião, aceitando o segundo resultado."),
    dict(id=284, nome="Parareligiosidade", trilha="Exorcista", ganho_no_nex=65,
         descricao="Quando conjura um ritual, você pode gastar +2 PE para adicionar o efeito de um catalisador ritualístico à sua escolha."),
    dict(id=285, nome="Chagas da Resistência", trilha="Exorcista", ganho_no_nex=99,
         descricao="Quando sua Sanidade é reduzida a 0, você pode gastar 10 PV para ficar com 1 de Sanidade."),

    dict(id=286, nome="Poder Não Desejado", trilha="Possuído", ganho_no_nex=10,
         descricao="Sempre que receberia um poder de ocultista, você recebe Transcender no lugar. Possui pontos de possessão: 3, mais 2 por Transcender que tiver. Pode gastar por turno até sua Presença em pontos e, para cada um, recupera 10 PV ou 2 PE. Recupera 1 ponto por ação de interlúdio dormir."),
    dict(id=287, nome="As Sombras Dentro de Mim", trilha="Possuído", ganho_no_nex=40,
         descricao="Você passa a recuperar 2 pontos de possessão por ação dormir. Pode gastar 2 PE para receber +1 dado em Acrobacia, Atletismo e Furtividade por uma rodada; em cenas de furtividade, o aumento na sua visibilidade nessa rodada diminui em 1."),
    dict(id=288, nome="Ele Me Ensina", trilha="Possuído", ganho_no_nex=65,
         descricao="Escolha entre transcender ou receber o primeiro poder de uma trilha de ocultista que não seja a sua, cumprindo os pré-requisitos."),
    dict(id=289, nome="Tornamo-nos Um", trilha="Possuído", ganho_no_nex=99,
         descricao="Você recebe um poder conforme o elemento da sua afinidade; cada um custa 6 PE. "
                   "Presente da Obsessão (Sangue): uma vez por rodada, mesmo inconsciente, recupera 50 PV; até o início do próximo turno, o bônus de treinamento das perícias de Força e Vigor e de Intimidação vira +35, e o das outras de Presença vira –10. "
                   "Presente do Tempo (Morte): uma vez por rodada, mesmo inconsciente, recebe um turno adicional no fim da rodada. "
                   "Presente do Saber (Conhecimento): uma vez por cena, recebe até o fim dela um poder qualquer, exceto de trilha de NEX 99%, cumprindo os pré-requisitos; a cada uso, testa Vontade (DT 15, +5 por uso na missão) ou perde 1d6 de Sanidade por uso na missão. "
                   "Presente do Espaço (Energia): uma vez por rodada, teletransporta-se para um ponto em alcance médio, mesmo sem vê-lo."),

    dict(id=290, nome="Terapia", trilha="Parapsicólogo", ganho_no_nex=10,
         descricao="Você pode usar Profissão (psicólogo) como Diplomacia. Uma vez por rodada, quando você ou um aliado em alcance curto falha em resistir a um efeito que causa dano mental, pode gastar 2 PE para fazer um teste de Profissão (psicólogo) e usar esse resultado no lugar do que falhou. Se já tiver esta habilidade, o custo diminui em 1 PE e você recebe +2 em Profissão (psicólogo)."),
    dict(id=291, nome="Palavras-chave", trilha="Parapsicólogo", ganho_no_nex=40,
         descricao="Quando passa em um teste para acalmar, você pode gastar PE até seu limite. A pessoa recupera 1 de Sanidade por PE gasto, ou 1 PD se a regra sem Sanidade estiver em uso."),
    dict(id=292, nome="Reprogramação Mental", trilha="Parapsicólogo", ganho_no_nex=65,
         descricao="Você pode gastar 5 PE e uma ação de interlúdio com uma pessoa voluntária em alcance curto, que também gasta a dela. Até o próximo interlúdio, ela recebe à escolha dela um poder geral, um poder da própria classe ou o primeiro poder de uma trilha que não seja a dela, cumprindo os pré-requisitos."),
    dict(id=293, nome="A Sanidade Está Lá Fora", trilha="Parapsicólogo", ganho_no_nex=99,
         descricao="Você pode gastar uma ação de movimento e 5 PE para remover todas as condições de medo ou mentais de uma pessoa adjacente ou de si mesmo."),

    # ------------------------------------------------------------- Sobrevivente
    dict(id=294, nome="Durão", trilha="Durão", ganho_no_estagio=2,
         descricao="Você recebe +4 PV e, ao subir para o 3º estágio, +2 PV."),
    dict(id=295, nome="Pancada Forte", trilha="Durão", ganho_no_estagio=4,
         descricao="Quando faz um ataque, você pode gastar 1 PE para receber +1 dado no teste. Se virar combatente, perde esta habilidade, mas o custo de Ataque Especial diminui em 1 PE."),
    dict(id=296, nome="Esperto", trilha="Esperto", ganho_no_estagio=2,
         descricao="Você se torna treinado em uma perícia adicional à sua escolha."),
    dict(id=297, nome="Entendido", trilha="Esperto", ganho_no_estagio=4,
         descricao="Escolha duas perícias nas quais é treinado, exceto Luta e Pontaria. Em testes delas, você pode gastar 1 PE para somar +1d4. Se virar especialista, perde esta habilidade, mas o custo de Perito diminui em 1 PE."),
    dict(id=298, nome="Esotérico", trilha="Esotérico", ganho_no_estagio=2,
         descricao="Você pode gastar uma ação padrão e 1 PE para sentir energias paranormais em alcance curto. O mestre diz quais informações você obtém, se houver."),
    dict(id=299, nome="Iniciado", trilha="Esotérico", ganho_no_estagio=4,
         descricao="Você aprende e pode conjurar um ritual de 1º círculo à sua escolha. Se virar ocultista, ele se soma aos três de Escolhido pelo Outro Lado."),
]
