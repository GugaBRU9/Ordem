"""As classes, com o que cada uma dá, e as trilhas.

pericias: as fixas; uma tupla é "uma ou outra".
ganhos: em que NEX (ou estágio) a classe dá cada coisa. Um número é o ID de uma
habilidade em poderes/habilidades.py; ESCOLHER é um poder de classe à escolha.
Os poderes de trilha não aparecem aqui: cada um guarda a sua trilha e o seu NEX.
"""

ESCOLHER = "escolher poder"

AUMENTO_DE_ATRIBUTO, GRAU_DE_TREINAMENTO, VERSATILIDADE = 162, 163, 164

GANHOS_COMUNS = (
    [(nex, ESCOLHER) for nex in (15, 30, 45, 60, 75, 90)]
    + [(nex, AUMENTO_DE_ATRIBUTO) for nex in (20, 50, 80, 95)]
    + [(nex, GRAU_DE_TREINAMENTO) for nex in (35, 70)]
    + [(50, VERSATILIDADE)]
)

SIMPLES, LEVES = "prof_armas_simples", "prof_protecoes_leves"
TATICAS = ["prof_taticas_fogo", "prof_taticas_corpo", "prof_taticas_disparo"]

CLASSES = [
    dict(id=1, nome="Combatente", progride_por="NEX",
         pv_inicial=20, pv_ao_subir=4, pe_inicial=2, pe_ao_subir=2, san_inicial=12, san_ao_subir=3,
         pd_inicial=6, pd_ao_subir=3, soma_atributo_ao_subir=1,
         pericias_a_escolher=1, pericias_por_grau=2, pontos_de_atributo=4,
         pericias=[("Luta", "Pontaria"), ("Fortitude", "Reflexos")],
         proficiencias=[SIMPLES, *TATICAS, LEVES],
         ganhos=[(5, 157), *GANHOS_COMUNS],  # Ataque Especial
         descricao="Treinado para lutar com todo tipo de arma e encarar o perigo de frente."),
    dict(id=2, nome="Especialista", progride_por="NEX",
         pv_inicial=16, pv_ao_subir=3, pe_inicial=3, pe_ao_subir=3, san_inicial=16, san_ao_subir=4,
         pd_inicial=8, pd_ao_subir=4, soma_atributo_ao_subir=1,
         pericias_a_escolher=7, pericias_por_grau=5, pontos_de_atributo=4,
         pericias=[], proficiencias=[SIMPLES, LEVES],
         ganhos=[(5, 158), (5, 159), (40, 160), *GANHOS_COMUNS],  # Eclético, Perito, Engenhosidade
         descricao="Resolve problemas com conhecimento técnico, raciocínio rápido ou lábia."),
    dict(id=3, nome="Ocultista", progride_por="NEX",
         pv_inicial=12, pv_ao_subir=2, pe_inicial=4, pe_ao_subir=4, san_inicial=20, san_ao_subir=5,
         pd_inicial=10, pd_ao_subir=5, soma_atributo_ao_subir=1,
         pericias_a_escolher=3, pericias_por_grau=3, pontos_de_atributo=4,
         pericias=["Ocultismo", "Vontade"], proficiencias=[SIMPLES],
         ganhos=[(5, 161), *GANHOS_COMUNS],  # Escolhido pelo Outro Lado
         descricao="Estuda o paranormal e usa rituais e poderes do Outro Lado contra ele mesmo."),
    # Uma pessoa em NEX 0%. O livro não dá PD para esta classe.
    dict(id=4, nome="Mundano", progride_por="não progride",
         pv_inicial=8, pe_inicial=1, san_inicial=8,
         pericias_a_escolher=1, pontos_de_atributo=3,
         pericias=[], proficiencias=[SIMPLES],
         ganhos=[(0, 165)],  # Empenho
         descricao="Pessoa comum, sem treinamento da Ordem nem contato com o paranormal."),
    dict(id=5, nome="Sobrevivente", progride_por="estágio",
         pv_inicial=8, pv_ao_subir=2, pe_inicial=2, pe_ao_subir=1, san_inicial=8, san_ao_subir=2,
         pd_inicial=4, pd_ao_subir=2,
         pericias_a_escolher=1, pontos_de_atributo=3,
         pericias=[], proficiencias=[SIMPLES],
         ganhos=[(1, 165), (3, 166), (5, 167)],  # Empenho, Aumento de Atributo, Cicatrizado
         descricao="Pessoa comum em uma história de terror, que melhora por estágios em vez de NEX."),
]

TRILHAS = [
    # Combatente
    dict(id=1, nome="Aniquilador", classe="Combatente",
         descricao="Abate alvos com rapidez e tem uma arma favorita, que melhora cada vez mais."),
    dict(id=2, nome="Comandante de Campo", classe="Combatente",
         descricao="Coordena e auxilia os aliados em combate."),
    dict(id=3, nome="Guerreiro", classe="Combatente",
         descricao="Transforma o próprio corpo em arma, com golpes corpo a corpo poderosos."),
    dict(id=4, nome="Operações Especiais", classe="Combatente",
         descricao="Age de forma calculada, antecipando o inimigo e ganhando ações extras."),
    dict(id=5, nome="Tropa de Choque", classe="Combatente",
         descricao="Resistente, fica entre os aliados e o perigo."),
    dict(id=6, nome="Agente Secreto", classe="Combatente",
         descricao="Trabalha com discrição, usando documentos especiais, carisma e recursos próprios."),
    dict(id=7, nome="Caçador", classe="Combatente",
         descricao="Rastreia, estuda e caça criaturas paranormais."),
    dict(id=8, nome="Monstruoso", classe="Combatente", sofre_alteracoes=1,
         regra_especial="Com nível e NEX separados, recebe o dobro de NEX sempre que se expõe ao paranormal.",
         descricao="Altera o próprio corpo para que o paranormal o invada, perdendo a humanidade aos poucos."),
    # Especialista
    dict(id=9, nome="Atirador de Elite", classe="Especialista",
         descricao="Neutraliza ameaças de longe, com tiros precisos."),
    dict(id=10, nome="Infiltrador", classe="Especialista",
         descricao="Entra sem ser notado e ataca alvos desprevenidos."),
    dict(id=11, nome="Médico de Campo", classe="Especialista", pericia_exigida="Medicina",
         regra_especial="É preciso possuir um kit de medicina para usar as habilidades desta trilha.",
         descricao="Cura e resgata aliados no meio do combate."),
    dict(id=12, nome="Negociador", classe="Especialista",
         descricao="Influencia pessoas com lábia ou intimidação e tem contatos em toda parte."),
    dict(id=13, nome="Técnico", classe="Especialista",
         descricao="Mantém, conserta e improvisa equipamentos, e sabota os dos inimigos."),
    dict(id=14, nome="Bibliotecário", classe="Especialista",
         descricao="Usa o que leu para resolver qualquer situação."),
    dict(id=15, nome="Perseverante", classe="Especialista",
         descricao="Sobrevive quando todos os outros caem."),
    dict(id=16, nome="Muambeiro", classe="Especialista",
         descricao="Fabrica ou encontra o item certo para cada ocasião."),
    # Ocultista
    dict(id=17, nome="Conduíte", classe="Ocultista",
         descricao="Amplia e acelera os próprios rituais e interfere nos dos outros."),
    dict(id=18, nome="Flagelador", classe="Ocultista",
         descricao="Transforma dor, a própria e a dos inimigos, em poder para rituais."),
    dict(id=19, nome="Graduado", classe="Ocultista",
         descricao="Conhece mais rituais que os outros e os torna mais difíceis de resistir."),
    dict(id=20, nome="Intuitivo", classe="Ocultista",
         descricao="Prepara a mente para resistir aos efeitos do Outro Lado."),
    dict(id=21, nome="Lâmina Paranormal", classe="Ocultista",
         descricao="Mistura rituais com técnicas de luta."),
    dict(id=22, nome="Exorcista", classe="Ocultista",
         descricao="Enfrenta o paranormal com a fé, qualquer que seja ela."),
    dict(id=23, nome="Possuído", classe="Ocultista",
         descricao="Carrega uma presença paranormal que lhe dá poder e cobra por isso."),
    dict(id=24, nome="Parapsicólogo", classe="Ocultista",
         pericia_exigida="Profissão", profissao_exigida="psicólogo",
         descricao="Estuda os efeitos do paranormal na mente e os usa para tratar pessoas."),
    # Sobrevivente
    dict(id=25, nome="Durão", classe="Sobrevivente",
         descricao="Pessoa resistente, que defende a si mesma e aos outros."),
    dict(id=26, nome="Esperto", classe="Sobrevivente",
         descricao="Pessoa com conhecimento, inteligência e persuasão."),
    dict(id=27, nome="Esotérico", classe="Sobrevivente",
         descricao="Pessoa ligada ao lado espiritual do mundo, com um sexto sentido."),
]
