# Revisão: classes e trilhas

Gerado a partir de `dados/ordem.db`. As colunas estão explicadas em [tabelas.md](tabelas.md).

## Bases

| | PV | PE | SAN | PD | Perícias | Por grau | Pontos de atributo |
|---|---|---|---|---|---|---|---:|
| Combatente | 20 + VIG, depois 4 + VIG | 2 + PRE, depois 2 + PRE | 12, depois 3 | 6 + PRE, depois 3 + PRE | Fortitude ou Reflexos; Luta ou Pontaria; 1 + INT à escolha | 2 + INT | 4 |
| Especialista | 16 + VIG, depois 3 + VIG | 3 + PRE, depois 3 + PRE | 16, depois 4 | 8 + PRE, depois 4 + PRE | 7 + INT à escolha | 5 + INT | 4 |
| Ocultista | 12 + VIG, depois 2 + VIG | 4 + PRE, depois 4 + PRE | 20, depois 5 | 10 + PRE, depois 5 + PRE | Ocultismo; Vontade; 3 + INT à escolha | 3 + INT | 4 |
| Mundano | 8 + VIG | 1 + PRE | 8 | – | 1 + INT à escolha | – | 3 |
| Sobrevivente | 8 + VIG, depois 2 | 2 + PRE, depois 1 | 8, depois 2 | 4 + PRE, depois 2 | 1 + INT à escolha | – | 3 |

## Proficiências

| Classe | Sabe usar |
|---|---|
| Combatente | proteções leves, armas simples, armas táticas de disparo, armas táticas corpo a corpo, armas táticas de fogo |
| Especialista | proteções leves, armas simples |
| Ocultista | armas simples |
| Mundano | armas simples |
| Sobrevivente | armas simples |

## Progressão

| NEX | Nível | Combatente | Especialista | Ocultista |
|---:|---:|---|---|---|
| 5% | 1 | Ataque Especial | Eclético<br>Perito | Escolhido pelo Outro Lado |
| 10% | 2 | poder da trilha | poder da trilha | poder da trilha |
| 15% | 3 | escolher poder | escolher poder | escolher poder |
| 20% | 4 | Aumento de Atributo | Aumento de Atributo | Aumento de Atributo |
| 25% | 5 | Ataque Especial melhora: +10 | Perito melhora: +1d8 | Escolhido pelo Outro Lado melhora: Círculo máximo de ritual 2 |
| 30% | 6 | escolher poder | escolher poder | escolher poder |
| 35% | 7 | Grau de Treinamento | Grau de Treinamento | Grau de Treinamento |
| 40% | 8 | poder da trilha | poder da trilha<br>Engenhosidade | poder da trilha |
| 45% | 9 | escolher poder | escolher poder | escolher poder |
| 50% | 10 | Aumento de Atributo<br>Versatilidade | Aumento de Atributo<br>Versatilidade | Aumento de Atributo<br>Versatilidade |
| 55% | 11 | Ataque Especial melhora: +15 | Perito melhora: +1d10 | Escolhido pelo Outro Lado melhora: Círculo máximo de ritual 3 |
| 60% | 12 | escolher poder | escolher poder | escolher poder |
| 65% | 13 | poder da trilha | poder da trilha | poder da trilha |
| 70% | 14 | Grau de Treinamento | Grau de Treinamento | Grau de Treinamento |
| 75% | 15 | escolher poder | escolher poder<br>Engenhosidade melhora: Expert, além do custo de Eclético | escolher poder |
| 80% | 16 | Aumento de Atributo | Aumento de Atributo | Aumento de Atributo |
| 85% | 17 | Ataque Especial melhora: +20 | Perito melhora: +1d12 | Escolhido pelo Outro Lado melhora: Círculo máximo de ritual 4 |
| 90% | 18 | escolher poder | escolher poder | escolher poder |
| 95% | 19 | Aumento de Atributo | Aumento de Atributo | Aumento de Atributo |
| 99% | 20 | poder da trilha | poder da trilha | poder da trilha |

| Estágio | Sobrevivente |
|---:|---|
| 1 | Empenho |
| 2 | poder da trilha |
| 3 | Aumento de Atributo |
| 4 | poder da trilha |
| 5 | Cicatrizado |

O Mundano só tem Empenho, desde o começo.

## Trilhas

### Combatente

| ID | Trilha | Poderes | Exige | Descrição |
|---:|---|---|---|---|
| 1 | Aniquilador | NEX 10%: A Favorita<br>NEX 40%: Técnica Secreta<br>NEX 65%: Técnica Sublime<br>NEX 99%: Máquina de Matar | – | Abate alvos com rapidez e tem uma arma favorita, que melhora cada vez mais. |
| 2 | Comandante de Campo | NEX 10%: Inspirar Confiança<br>NEX 40%: Estrategista<br>NEX 65%: Brecha na Guarda<br>NEX 99%: Oficial Comandante | – | Coordena e auxilia os aliados em combate. |
| 3 | Guerreiro | NEX 10%: Técnica Letal<br>NEX 40%: Revidar<br>NEX 65%: Força Opressora<br>NEX 99%: Potência Máxima | – | Transforma o próprio corpo em arma, com golpes corpo a corpo poderosos. |
| 4 | Operações Especiais | NEX 10%: Iniciativa Aprimorada<br>NEX 40%: Ataque Extra<br>NEX 65%: Surto de Adrenalina<br>NEX 99%: Sempre Alerta | – | Age de forma calculada, antecipando o inimigo e ganhando ações extras. |
| 5 | Tropa de Choque | NEX 10%: Casca Grossa<br>NEX 40%: Cai Dentro<br>NEX 65%: Duro de Matar<br>NEX 99%: Inquebrável | – | Resistente, fica entre os aliados e o perigo. |
| 6 | Agente Secreto | NEX 10%: Carteirada<br>NEX 40%: O Sorriso<br>NEX 65%: Método Investigativo<br>NEX 99%: Multifacetado | – | Trabalha com discrição, usando documentos especiais, carisma e recursos próprios. |
| 7 | Caçador | NEX 10%: Rastrear o Paranormal<br>NEX 40%: Estudar Fraquezas<br>NEX 65%: Atacar das Sombras<br>NEX 99%: Estudar a Presa | – | Rastreia, estuda e caça criaturas paranormais. |
| 8 | Monstruoso | NEX 10%: Ser Amaldiçoado<br>NEX 40%: Ser Macabro<br>NEX 65%: Ser Assustador<br>NEX 99%: Ser Aterrorizante | – | Altera o próprio corpo para que o paranormal o invada, perdendo a humanidade aos poucos. **Com nível e NEX separados, recebe o dobro de NEX sempre que se expõe ao paranormal.** |

### Especialista

| ID | Trilha | Poderes | Exige | Descrição |
|---:|---|---|---|---|
| 9 | Atirador de Elite | NEX 10%: Mira de Elite<br>NEX 40%: Disparo Letal<br>NEX 65%: Disparo Impactante<br>NEX 99%: Atirar para Matar | – | Neutraliza ameaças de longe, com tiros precisos. |
| 10 | Infiltrador | NEX 10%: Ataque Furtivo<br>NEX 40%: Gatuno<br>NEX 65%: Assassinar<br>NEX 99%: Sombra Fugaz | – | Entra sem ser notado e ataca alvos desprevenidos. |
| 11 | Médico de Campo | NEX 10%: Paramédico<br>NEX 40%: Equipe de Trauma<br>NEX 65%: Resgate<br>NEX 99%: Reanimação | treinado em Medicina | Cura e resgata aliados no meio do combate. **É preciso possuir um kit de medicina para usar as habilidades desta trilha.** |
| 12 | Negociador | NEX 10%: Eloquência<br>NEX 40%: Discurso Motivador<br>NEX 65%: Eu Conheço um Cara<br>NEX 99%: Truque de Mestre | – | Influencia pessoas com lábia ou intimidação e tem contatos em toda parte. |
| 13 | Técnico | NEX 10%: Inventário Otimizado<br>NEX 40%: Remendão<br>NEX 65%: Improvisar<br>NEX 99%: Preparado para Tudo | – | Mantém, conserta e improvisa equipamentos, e sabota os dos inimigos. |
| 14 | Bibliotecário | NEX 10%: Conhecimento Prático<br>NEX 40%: Leitor Contumaz<br>NEX 65%: Rato de Biblioteca<br>NEX 99%: A Força do Saber | – | Usa o que leu para resolver qualquer situação. |
| 15 | Perseverante | NEX 10%: Soluções Improvisadas<br>NEX 40%: Fuga Obstinada<br>NEX 65%: Determinação Inquestionável<br>NEX 99%: Só Mais um Passo... | – | Sobrevive quando todos os outros caem. |
| 16 | Muambeiro | NEX 10%: Mascate<br>NEX 40%: Fabricação Própria<br>NEX 65%: Laboratório de Campo<br>NEX 99%: Achado Conveniente | – | Fabrica ou encontra o item certo para cada ocasião. |

### Ocultista

| ID | Trilha | Poderes | Exige | Descrição |
|---:|---|---|---|---|
| 17 | Conduíte | NEX 10%: Ampliar Ritual<br>NEX 40%: Acelerar Ritual<br>NEX 65%: Anular Ritual<br>NEX 99%: Canalizar o Medo | – | Amplia e acelera os próprios rituais e interfere nos dos outros. |
| 18 | Flagelador | NEX 10%: Poder do Flagelo<br>NEX 40%: Abraçar a Dor<br>NEX 65%: Absorver Agonia<br>NEX 99%: Medo Tangível | – | Transforma dor, a própria e a dos inimigos, em poder para rituais. |
| 19 | Graduado | NEX 10%: Saber Ampliado<br>NEX 40%: Grimório Ritualístico<br>NEX 65%: Rituais Eficientes<br>NEX 99%: Conhecendo o Medo | – | Conhece mais rituais que os outros e os torna mais difíceis de resistir. |
| 20 | Intuitivo | NEX 10%: Mente Sã<br>NEX 40%: Presença Poderosa<br>NEX 65%: Inabalável<br>NEX 99%: Presença do Medo | – | Prepara a mente para resistir aos efeitos do Outro Lado. |
| 21 | Lâmina Paranormal | NEX 10%: Lâmina Maldita<br>NEX 40%: Gladiador Paranormal<br>NEX 65%: Conjuração Marcial<br>NEX 99%: Lâmina do Medo | – | Mistura rituais com técnicas de luta. |
| 22 | Exorcista | NEX 10%: Revelação do Mal<br>NEX 40%: Poder da Fé<br>NEX 65%: Parareligiosidade<br>NEX 99%: Chagas da Resistência | – | Enfrenta o paranormal com a fé, qualquer que seja ela. |
| 23 | Possuído | NEX 10%: Poder Não Desejado<br>NEX 40%: As Sombras Dentro de Mim<br>NEX 65%: Ele Me Ensina<br>NEX 99%: Tornamo-nos Um | – | Carrega uma presença paranormal que lhe dá poder e cobra por isso. |
| 24 | Parapsicólogo | NEX 10%: Terapia<br>NEX 40%: Palavras-chave<br>NEX 65%: Reprogramação Mental<br>NEX 99%: A Sanidade Está Lá Fora | treinado em Profissão (psicólogo) | Estuda os efeitos do paranormal na mente e os usa para tratar pessoas. |

### Sobrevivente

| ID | Trilha | Poderes | Exige | Descrição |
|---:|---|---|---|---|
| 25 | Durão | Estágio 2: Durão<br>Estágio 4: Pancada Forte | – | Pessoa resistente, que defende a si mesma e aos outros. |
| 26 | Esperto | Estágio 2: Esperto<br>Estágio 4: Entendido | – | Pessoa com conhecimento, inteligência e persuasão. |
| 27 | Esotérico | Estágio 2: Esotérico<br>Estágio 4: Iniciado | – | Pessoa ligada ao lado espiritual do mundo, com um sexto sentido. |

## O que vem do NEX

| NEX | Ganho | Quando vale |
|---:|---|---|
| 25% | Alteração: NEX 25% | com nível e NEX separados, ou no Monstruoso |
| 35% | Alteração: NEX 35% | com nível e NEX separados, ou no Monstruoso |
| 50% | Escolher o elemento de afinidade | sempre |
| 60% | Alteração de Sangue: NEX 60% | com nível e NEX separados, ou no Monstruoso |
| 60% | Alteração de Morte: NEX 60% | com nível e NEX separados, ou no Monstruoso |
| 60% | Alteração de Conhecimento: NEX 60% | com nível e NEX separados, ou no Monstruoso |
| 60% | Alteração de Energia: NEX 60% | com nível e NEX separados, ou no Monstruoso |
| 75% | Alteração de Sangue: NEX 75% | com nível e NEX separados, ou no Monstruoso |
| 75% | Alteração de Morte: NEX 75% | com nível e NEX separados, ou no Monstruoso |
| 75% | Alteração de Conhecimento: NEX 75% | com nível e NEX separados, ou no Monstruoso |
| 75% | Alteração de Energia: NEX 75% | com nível e NEX separados, ou no Monstruoso |
| 90% | Alteração de Sangue: NEX 90% | com nível e NEX separados, ou no Monstruoso |
| 90% | Alteração de Morte: NEX 90% | com nível e NEX separados, ou no Monstruoso |
| 90% | Alteração de Conhecimento: NEX 90% | com nível e NEX separados, ou no Monstruoso |
| 90% | Alteração de Energia: NEX 90% | com nível e NEX separados, ou no Monstruoso |
