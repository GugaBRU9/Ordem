"""Equipamento geral: acessórios, explosivos, itens operacionais, medicamentos e itens paranormais."""

from itens.formato import (RESISTENCIAS, ao_ativar, arma, condicao, cura, dado, dano, define, guarda, imune, item, muda,
                           quando, recupera, regra, sempre, soma, temporarios, tira)

INTERNET = "para adquirir informações, com acesso à internet"


def _acessorio(item_id, nome, categoria, descricao, *habilidades, espacos=1, **campos):
    return item(item_id, nome, "acessório", descricao, *habilidades, categoria=categoria, espacos=espacos, **campos)


ACESSORIOS = [
    _acessorio(58, "Kit de perícia", 0, "As ferramentas que alguns usos de uma perícia exigem.",
               sempre(regra("tira os –5 de usar a perícia sem kit")), modo="guardado", escolhe="perícia"),
    _acessorio(59, "Utensílio", 1, "Item comum com uma utilidade, como canivete, lupa ou smartphone. Não vale para Luta e Pontaria.",
               sempre(soma("pericia_escolhida_1", 2)), escolhe="perícia"),
    _acessorio(60, "Vestimenta", 1, "Roupa que ajuda em uma perícia, como botas militares ou um terno. Não vale para Luta e Pontaria.",
               sempre(soma("pericia_escolhida_1", 2)), modo="vestido", vestimenta=1, escolhe="perícia"),
    _acessorio(61, "Amuleto sagrado", 0, "Objeto que reforça a sua fé, como um rosário ou contas de oração.",
               sempre(soma("religiao+vontade", 2)), modo="vestido"),
    _acessorio(62, "Celular", 0, "Fotos, áudio, vídeo, internet e até ligações.",
               sempre(soma("pericias_todas", 2, situacao=INTERNET)),
               ao_ativar(None, regra("ilumina"), area="cone de 4,5m", nome="Lanterna")),
    _acessorio(63, "Chave de fenda universal", 0, "Ferramenta que resolve quase qualquer problema mecânico.",
               sempre(soma("pericias_todas", 2, situacao="para criar ou reparar objetos"))),
    _acessorio(64, "Chaves", 0, "Molho de chaves de casa, veículo ou cadeado.",
               ao_ativar(None, soma("furtividade", 2, situacao="na mesma rodada"), nome="Distrair com o barulho")),
    _acessorio(65, "Documentos falsos", 1, "Identidade, habilitação e cartões em nome de outra pessoa.",
               sempre(soma("diplomacia+enganacao+intimidacao", 2, situacao="para se passar pela identidade falsa"))),
    _acessorio(66, "Manual operacional", 1, "Livro com lições práticas de uma perícia. Só um manual vale por vez.",
               quando("no interlúdio", muda("pericia_escolhida_1", "treinar", valor=1), acao="interlúdio",
                      duracao="até o próximo interlúdio", nome="Ler"), escolhe="perícia", modo="guardado"),
    _acessorio(67, "Notebook", 0, "Como um celular de tela maior. Vale também para tablets.",
               sempre(soma("pericias_todas", 2, situacao=INTERNET)),
               quando("no interlúdio", recupera("Sanidade", valor=1, situacao="a mais, ao relaxar")),
               ao_ativar(None, regra("ilumina"), area="cone de 4,5m", nome="Luz da tela"), espacos=2),
]


def _granada(item_id, nome, categoria, descricao, *consequencias, area="raio de 6m", espacos=1, **campos):
    return item(item_id, nome, "explosivo", descricao, ao_ativar("padrão", *consequencias, alcance="médio", area=area,
                                                                  gasta="o item", **campos),
                categoria=categoria, espacos=espacos, modo="consumido")


EXPLOSIVOS = [
    _granada(68, "Granada de atordoamento", 0, "Estouro de luz e barulho.",
             condicao("atordoado", se="falhou"), condicao("ofuscado", se="passou"), condicao("surdo", se="passou"),
             teste="Fortitude", dt="AGI", duracao="1 rodada"),
    _granada(69, "Granada de fragmentação", 1, "Espalha estilhaços.", dano("8d6", "perfuração", ao_resistir="metade"),
             teste="Reflexos", dt="AGI"),
    _granada(70, "Granada de fumaça", 0, "Solta uma fumaça espessa e escura.",
             condicao("cego"), regra("quem está na fumaça tem camuflagem total"), duracao="2 rodadas"),
    _granada(71, "Granada incendiária", 1, "Espalha labaredas.", dano("6d6", "fogo", ao_resistir="metade"),
             condicao("em chamas", ao_resistir="evita"), teste="Reflexos", dt="AGI"),
    item(72, "Mina antipessoal", "explosivo", "Explosivo de controle remoto que dispara bolas de aço. Achar a mina instalada pede "
         "Percepção contra o resultado do teste de quem a instalou.",
         ao_ativar("completa", regra("mina instalada, com o cone virado para onde você quiser", se="passou"),
                   regra("a mina se perde", se="falhou"), nome="Instalar", teste="Tática", dt=15, quem="você"),
         ao_ativar("padrão", dano("12d6", "perfuração", ao_resistir="metade"), nome="Detonar", alcance="longo",
                   area="cone de 6m", gasta="o item", teste="Reflexos", dt="INT"), categoria=1, modo="consumido"),
    _granada(73, "Dinamite", 1, "Bastão de nitroglicerina com pavio.", dano("4d6", "impacto", ao_resistir="metade"),
             dano("4d6", "fogo", ao_resistir="metade"), condicao("em chamas", ao_resistir="evita"), teste="Reflexos", dt="AGI"),
    item(74, "Explosivo plástico", "explosivo", "Massa adesiva com pinos e detonador remoto. Fogo ou eletricidade também o detonam.",
         ao_ativar("2 rodadas", regra("gruda o explosivo em uma superfície"), nome="Preparar"),
         ao_ativar("livre", dano("16d6", "impacto", ao_resistir="metade"),
                   regra("nas mãos de um especialista, causa o dobro em objetos e ignora a RD deles"), nome="Detonar",
                   alcance="longo", area="raio de 3m", gasta="o item", teste="Reflexos", dt="INT"),
         categoria=1, modo="consumido"),
    item(75, "Galão vermelho", "explosivo", "Galão de líquido inflamável, que explode se levar um tiro ou pegar fogo.",
         quando("ao sofrer dano", dano("12d6", "fogo", ao_resistir="metade"), condicao("em chamas", ao_resistir="evita"),
                dano("1d6", "fogo", situacao="por rodada na área, até apagar ou a cena acabar"), area="raio de 6m", gasta="o item",
                exige="dano de fogo ou balístico no galão", teste="Reflexos", dt=25), espacos=2, modo="consumido"),
    _granada(76, "Granada de gás sonífero", 1, "Solta uma fumaça branca, que fica 2 rodadas e age em quem começa o turno nela.",
             condicao("inconsciente", se="falhou"), condicao("caído", se="falhou"),
             condicao("exausto", se="falhou", situacao="em vez disso, por 1 rodada, e depois fatigado, se estiver em combate ou "
                      "outro esforço"),
             condicao("fatigado", se="passou", situacao="por 1d4 rodadas"), teste="Fortitude", dt="AGI", duracao="2 rodadas"),
    _granada(77, "Granada de PEM", 1, "Pulso eletromagnético que apaga aparelhos e fere criaturas de Energia.",
             regra("desliga os equipamentos elétricos da área até o fim da cena"),
             dano("6d6", "impacto", ao_resistir="metade", situacao="só criaturas de Energia, uma vez por cena"),
             condicao("paralisado", ao_resistir="evita", situacao="só criaturas de Energia, por 1 rodada"), area="raio de 18m",
             teste="Fortitude", dt="AGI"),
]


def _operacional(item_id, nome, categoria, descricao, *habilidades, espacos=1, **campos):
    return item(item_id, nome, "operacional", descricao, *habilidades, categoria=categoria, espacos=espacos, **campos)


def _tapete(area):
    return (ao_ativar("padrão", regra("cobre a área; em perseguição, faz parte da sua ação, com –1 dado no seu teste"), area=area,
                      nome="Espalhar"),
            quando("ao entrar na área", dano("1d4", "perfuração", ao_resistir="evita"), condicao("lento", ao_resistir="evita"),
                   dado("perseguicao", -1, situacao="até o fim da cena"), duracao="1 dia", em_quem="quem pisar",
                   teste="Reflexos", dt="AGI"))


OPERACIONAIS = [
    _operacional(78, "Algemas", 0, "Para prender alguém que não esteja indefeso, agarre e vença outro teste de agarrar.",
                 ao_ativar(None, regra("prende os dois pulsos e impede conjuração, ou prende um pulso a um objeto"),
                           soma("pericias_todas", -5, situacao="do preso, nos testes que usam as mãos"),
                           em_quem="pessoa agarrada ou indefesa", teste="Acrobacia", dt=30, nome="Prender")),
    _operacional(79, "Arpéu", 0, "Gancho de aço para a ponta de uma corda.",
                 ao_ativar(None, regra("o gancho prende", se="passou"), teste="Pontaria", dt=15, quem="você", nome="Prender"),
                 sempre(soma("atletismo", 5, situacao="para subir com a corda"))),
    _operacional(80, "Bandoleira", 1, "Cinto com bolsos e alças.",
                 ao_ativar("livre", regra("saca ou guarda um item"), uma_vez_por="rodada"), modo="vestido"),
    _operacional(81, "Binóculos", 0, "Modelo militar.", sempre(soma("percepcao", 5, situacao="para observar ao longe"))),
    _operacional(82, "Bloqueador de sinal", 1, "Polui a frequência usada pelos celulares.",
                 sempre(regra("nenhum celular em alcance médio se conecta"), area="alcance médio")),
    _operacional(83, "Corda", 0, "Rolo de 10 metros.", sempre(soma("atletismo", 5, situacao="para descer ou subir com ela")),
                 modo="guardado"),
    _operacional(84, "Equipamento de sobrevivência", 0, "Mochila com saco de dormir, panelas e GPS.",
                 sempre(soma("sobrevivencia", 5, situacao="para acampar e se orientar"),
                        regra("dá para fazer esses testes sem treino")), espacos=2, modo="guardado"),
    _operacional(85, "Lanterna tática", 1, "Lanterna potente.", sempre(regra("ilumina"), area="cone de 9m"),
                 ao_ativar("movimento", condicao("ofuscado"), regra("depois o alvo fica imune à lanterna pela cena"),
                           alcance="curto", duracao="1 rodada", nome="Mirar nos olhos")),
    _operacional(86, "Máscara de gás", 0, "Cobre o rosto inteiro e tem filtro.",
                 sempre(soma("fortitude", 10, situacao="contra efeitos que dependem de respiração")), modo="vestido"),
    _operacional(87, "Mochila militar", 1, "Mochila leve e bem-feita, que não ocupa espaço.", sempre(soma("carga", 2)), espacos=0,
                 modo="vestido"),
    _operacional(88, "Óculos de visão térmica", 1, "Mostram o calor dos corpos.",
                 sempre(regra("anula a penalidade por camuflagem")), modo="vestido"),
    _operacional(89, "Pé de cabra", 0, "Barra de ferro. Em combate, vale como um bastão.",
                 sempre(soma("testes_for", 5, situacao="para arrombar portas")),
                 arma=arma("simples", "uma mão", "corpo a corpo", "1d6", "impacto", duas_maos="1d8")),
    _operacional(90, "Pistola de dardos", 1, "Dispara dardos com sonífero. Vem com dois.",
                 quando("ao acertar", condicao("inconsciente", se="falhou", situacao="até o fim da cena"),
                        condicao("desprevenido", se="passou", situacao="por 1 rodada"),
                        condicao("lento", se="passou", situacao="por 1 rodada"), gasta="carga", teste="Fortitude", dt="AGI"),
                 arma=arma("simples", "leve", "disparo", None, None, alcance="curto", municao="dardos"),
                 guarda="usos", guarda_ate=2, comeca_cheio=1),
    _operacional(91, "Pistola sinalizadora", 0, "Dispara uma luz que chama ajuda e também queima. Vem com duas cargas.",
                 ao_ativar("padrão", regra("sinal luminoso, visto de longe"), gasta="carga"),
                 arma=arma("simples", "leve", "disparo", "2d6", "fogo", alcance="curto", municao="sinalizadores"),
                 guarda="usos", guarda_ate=2, comeca_cheio=1),
    _operacional(92, "Soqueira", 0, "Peça de metal entre os dedos. Aceita modificações e maldições de arma corpo a corpo.",
                 sempre(soma("dano", 1), regra("o dano desarmado vira letal")), vale_no_desarmado=1),
    _operacional(93, "Spray de pimenta", 1, "Dura dois usos.",
                 ao_ativar("padrão", condicao("cego", ao_resistir="evita", situacao="por 1d4 rodadas"), alcance="adjacente",
                           gasta="carga", teste="Fortitude", dt="AGI"), guarda="usos", guarda_ate=2, comeca_cheio=1),
    _operacional(94, "Taser", 1, "Aparelho de choque. A bateria dura dois usos.",
                 ao_ativar("padrão", dano("1d6", "eletricidade", ao_resistir="evita"), condicao("atordoado", ao_resistir="evita"),
                           alcance="adjacente", gasta="carga", duracao="1 rodada", teste="Fortitude", dt="AGI"),
                 guarda="usos", guarda_ate=2, comeca_cheio=1),
    _operacional(95, "Traje hazmat", 1, "Roupa impermeável de corpo inteiro.",
                 sempre(soma(RESISTENCIAS, 5, situacao="contra efeitos ambientais"), soma("resistencia_quimico", 10)), espacos=2,
                 modo="vestido"),
    _operacional(96, "Alarme de movimento", 0, "Sensor ligado ao celular, com aviso discreto ou barulhento.",
                 ao_ativar("completa", regra("avisa quando algo Pequeno ou maior se move na área"), area="cone de 30m")),
    _operacional(97, "Alimento energético", 2, "Suplemento que recupera as energias mentais.",
                 ao_ativar("padrão", recupera("PE", "1d4"), gasta="o item"), modo="consumido"),
    _operacional(98, "Aplicador de medicamentos", 1, "Bomba injetora presa ao braço ou à perna, com lugar para três doses.",
                 ao_ativar("movimento", regra("aplica uma dose guardada"), gasta="carga", nome="Aplicar"),
                 ao_ativar("padrão", guarda(valor=1, situacao="uma dose de medicamento"), nome="Carregar"), modo="vestido",
                 guarda="doses", guarda_ate=3),
    _operacional(99, "Braçadeira reforçada", 1, "Absorve parte dos golpes aparados com o braço.", sempre(soma("rd_bloqueio", 2)),
                 modo="vestido"),
    _operacional(100, "Cão adestrado", 1, "Um cachorro corajoso, que conta como aliado.",
                 sempre(soma("investigacao+percepcao", 2), exige_treino=("Adestramento", 1)),
                 ao_ativar(None, soma("defesa", 2), custo_pe=1, duracao="1 rodada", nome="Ladrar e morder",
                           exige_treino=("Adestramento", 1)), espacos=0, modo="guardado"),
    _operacional(101, "Coldre saque rápido", 1, "Deixa a arma à mão.",
                 ao_ativar("livre", regra("saca ou guarda uma arma de fogo leve"), uma_vez_por="rodada"), modo="vestido"),
    _operacional(102, "Equipamento de escuta", 1, "Um receptor e três transmissores minúsculos. Quem procurar um deles testa "
                 "contra o resultado de quem instalou.",
                 ao_ativar("alguns minutos", regra("capta sons a 9m e manda para o receptor, a até 90m", se="passou"),
                           regra("o transmissor não funciona", se="falhou"),
                           regra("com gente por perto, é ação completa, pede Furtividade contra Percepção e a DT sobe 5"),
                           gasta="carga", teste="Crime", dt=20, quem="você", nome="Instalar"),
                 guarda="usos", guarda_ate=3, comeca_cheio=1),
    _operacional(103, "Estrepes", 0, "Saco de pontas de metal que sempre caem com uma para cima. Quem resiste a todo o dano "
                 "delas não sofre nada.", *_tapete("quadrado de 1,5m"), modo="consumido"),
    _operacional(104, "Faixa de pregos", 1, "Trilha dobrável de pregos, feita para parar veículos.", *_tapete("linha de 9m"),
                 quando("ao entrar na área", regra("fura os pneus, e o deslocamento cai à metade"), em_quem="veículo com pneus"),
                 espacos=2, modo="consumido"),
    _operacional(105, "Isqueiro", 0, "De metal ou descartável.",
                 ao_ativar("movimento", regra("chama que ilumina 3m e queima o que for inflamável")), espacos=0.5),
    _operacional(106, "Óculos escuros", 0, "Protegem os olhos.", sempre(imune("ofuscado")), modo="vestido"),
    _operacional(107, "Óculos de visão noturna", 1, "Movidos a bateria.",
                 sempre(regra("visão no escuro"), dado(RESISTENCIAS, -1, situacao="contra ofuscado e efeitos de luz")),
                 modo="vestido"),
    _operacional(108, "Pá", 0, "Ferramenta pesada. Em combate, vale como um bastão.",
                 sempre(soma("testes_for", 5, situacao="para cavar e mover detritos")), espacos=2,
                 arma=arma("simples", "uma mão", "corpo a corpo", "1d6", "impacto", duas_maos="1d8")),
    _operacional(109, "Paraquedas", 1, "Quem é veterano em Acrobacia, Pilotagem, Reflexos, Tática ou na Profissão certa não "
                 "precisa do teste, a não ser em quedas curtas.",
                 ao_ativar(None, regra("anula o dano de queda", se="passou"), regra("reduz o dano de queda à metade", se="falhou"),
                           teste="Reflexos", dt=20, quem="você"), espacos=2, modo="vestido"),
    _operacional(110, "Traje de mergulho", 1, "Roupa impermeável com tanque e máscara. Conta como uma vestimenta.",
                 sempre(soma(RESISTENCIAS, 5, situacao="contra efeitos ambientais"), soma("resistencia_quimico", 5),
                        regra("1 hora de oxigênio")), espacos=2, modo="vestido", vestimenta=1),
    _operacional(111, "Traje espacial", 2, "Protege no vácuo do espaço. Conta como uma vestimenta e leva 2 rodadas para vestir.",
                 sempre(soma(RESISTENCIAS, 10, situacao="contra efeitos ambientais"), soma("resistencia_quimico", 20),
                        regra("8 horas de água e oxigênio")), espacos=5, modo="vestido", vestimenta=1),
]


def _medicamento(item_id, nome, descricao, *consequencias, espacos=0.5, **campos):
    return item(item_id, nome, "medicamento", descricao,
                ao_ativar("padrão", *consequencias, alcance="adjacente", gasta="o item", em_quem="você ou outro ser", **campos),
                categoria=1, espacos=espacos, modo="consumido")


def _proximo(contra):
    return soma("fortitude", 5, situacao=f"no próximo teste contra {contra}")


MEDICAMENTOS = [
    _medicamento(112, "Cicatrizante", "Spray que fecha ferimentos.", cura("2d8", mais=2), espacos=1),
    _medicamento(113, "Antibiótico", "Fortalece contra vírus e bactérias.", _proximo("doença"), duracao="1 dia"),
    _medicamento(114, "Antídoto", "Ajuda o corpo contra venenos.", _proximo("veneno"),
                 tira("envenenado", situacao="se for o antídoto daquele veneno"), duracao="1 dia"),
    _medicamento(115, "Antiemético", "Corta náuseas.", tira("enjoado"), soma("fortitude", 5, situacao="para evitar enjoado"),
                 duracao="cena"),
    _medicamento(116, "Antihistamínico", "Reduz reações alérgicas.", _proximo("alergia"), duracao="1 dia"),
    _medicamento(117, "Anti-inflamatório", "Diminui dor e inchaço.", temporarios("PV", "1d8", mais=2)),
    _medicamento(118, "Antitérmico", "Baixa a febre e alivia a cabeça.", regra("novo teste contra uma condição mental"),
                 uma_vez_por="cena"),
    _medicamento(119, "Broncodilatador", "Ajuda a respirar.", soma("fortitude", 5, situacao="para evitar asfixiado ou fatigado"),
                 duracao="1 dia"),
    _medicamento(120, "Coagulante", "Ajuda o sangue a coagular.", soma("fortitude", 5, situacao="para parar de sangrar"),
                 soma("medicina", 5, situacao="para tirar alguém de morrendo"), duracao="1 dia"),
]


def _paranormal(item_id, nome, categoria, descricao, *habilidades, espacos=1, **campos):
    return item(item_id, nome, "paranormal", descricao, *habilidades, categoria=categoria, espacos=espacos, **campos)


def _catalisador(item_id, nome, descricao, efeito):
    return _paranormal(item_id, nome, 1, descricao, quando("ao conjurar", efeito, gasta="o item", uma_vez_por="ritual",
                                                           exige="ritual do elemento do catalisador"), espacos=0.5, escolhe="elemento")


PARANORMAIS = [
    _paranormal(121, "Amarras", 2, "Cordas ou correntes de um elemento, para imobilizar criaturas vulneráveis a ele.",
                ao_ativar("completa", condicao("imóvel", ao_resistir="evita"), regra("a área vira terreno difícil"),
                          nome="Armadilha", custo_pe=2, gasta="o item", area="3m x 3m", duracao="cena", teste="Reflexos", dt="INT"),
                ao_ativar("padrão", condicao("paralisado", ao_resistir="evita"), regra("o alvo repete o teste a cada turno"),
                          nome="Laçar", custo_pe=1, custo_varia="1 PE por rodada para manter", alcance="curto",
                          teste="Vontade", dt="AGI"), escolhe="elemento"),
    _paranormal(122, "Câmera de aura paranormal", 2, "Câmera instantânea que revela auras, na cor do elemento.",
                ao_ativar("padrão", regra("a foto mostra as auras de pessoas e objetos"), custo_pe=1)),
    _paranormal(123, "Componentes ritualísticos", 0, "Os objetos que os rituais de um elemento pedem. Não existem de Medo.",
                sempre(regra("permite conjurar rituais do elemento")), escolhe="elemento"),
    _paranormal(124, "Emissor de pulsos paranormais", 2, "Caixa com sigilos que serve de isca.",
                ao_ativar("completa", regra("atrai criaturas do elemento que você definir e afasta as do oposto", ao_resistir="evita"),
                          custo_pe=1, teste="Vontade", dt="PRE")),
    _paranormal(125, "Escuta de ruídos paranormais", 2, "Microfone que capta o que não deveria fazer som.",
                ao_ativar("completa", regra("grava ruídos por até 24 horas"), custo_pe=2),
                sempre(soma("ocultismo", 5, situacao="para identificar a criatura gravada"))),
    _paranormal(126, "Medidor de estabilidade da Membrana", 2, "Junta vários medidores em um aparelho só.",
                ao_ativar(None, regra("indica o estado da Membrana na área"), exige_treino=("Ocultismo", 1))),
    _paranormal(127, "Scanner de manifestação paranormal", 2, "Ligado a objetos amaldiçoados de um elemento.",
                ao_ativar("padrão", regra("você sabe a direção de toda manifestação do elemento"), custo_varia="1 PE por rodada",
                          alcance="longo"), escolhe="elemento"),
    _catalisador(128, "Catalisador ampliador", "Componente alterado que estica o ritual.",
                 regra("o alcance sobe um passo, ou a área dobra")),
    _catalisador(129, "Catalisador perturbador", "Componente alterado que torna o ritual mais difícil de resistir.",
                 soma("dt_rituais", 2)),
    _catalisador(130, "Catalisador potencializador", "Componente alterado que aumenta o estrago.",
                 muda("dano_rituais", "somar_dado", valor=1)),
    _catalisador(131, "Catalisador prolongador", "Componente alterado que faz o ritual durar. Não serve para rituais "
                 "instantâneos nem sustentados.", regra("a duração dobra")),
    _paranormal(132, "Ligação direta infernal", 2, "Fios com Sangue e Energia que animam um veículo. As falhas ao dirigir pioram.",
                ao_ativar("completa", regra("liga o veículo, que ganha RD 20 e imunidade a Sangue"),
                          soma("pilotagem", 5, situacao="com esse veículo"))),
    _paranormal(133, "Medidor de condição vertebral", 2, "Coluna presa à sua, que muda de cor conforme a sua saúde. Conta como "
                "uma vestimenta.", sempre(soma("fortitude", 2), soma("medicina", 5, situacao="de quem for cuidar de você")),
                ao_ativar("completa", condicao("atordoado"), em_quem="você", duracao="1 rodada", nome="Conectar"),
                modo="vestido", vestimenta=1),
    _paranormal(134, "Pé de morto", 2, "Botas de pele amaldiçoada, que deixam os passos quase mudos.",
                sempre(soma("furtividade", 5),
                       define("visibilidade", 1, situacao="o aumento por uma ação chamativa que seja só se mover")), modo="vestido"),
    _paranormal(135, "Pen drive selado", 2, "Guarda arquivos atrás de sigilos de Conhecimento.",
                sempre(regra("não pode ser invadido nem afetado por rituais, seres e efeitos de Energia")), espacos=0.5,
                modo="guardado"),
    _paranormal(136, "Valete da salvação", 1, "Carta dourada que mostra a saída.",
                ao_ativar("padrão", regra("voa e aponta a melhor rota de fuga"),
                          regra("em perseguição, você passa em cortar caminho"), alcance="médio", gasta="o item"), espacos=0.5,
                modo="consumido"),
]

ITENS = ACESSORIOS + EXPLOSIVOS + OPERACIONAIS + MEDICAMENTOS + PARANORMAIS
