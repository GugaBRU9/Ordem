# Revisão: requisitos, usos e efeitos dos poderes

Gerado a partir de `dados/ordem.db`. A descrição de cada poder está em [revisao-poderes.md](revisao-poderes.md), e as colunas em [tabelas.md](tabelas.md).

- **Sempre:** vale enquanto o personagem tiver o poder.
- **Ao usar:** o botão que o jogador ativa, com custo, ação, duração e limite. O que vem depois de "→" só vale nesse uso.
- **marcar:** depende da situação. O sistema mostra a opção e o jogador marca; nunca soma sozinho.
- **contra / em:** o tipo de ser contra quem o efeito vale, ou que o recebe.

São 313 poderes: 222 com efeitos, 58 só com uso e 33 só com descrição.

## Gerais

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 1 | Acrobático | Agilidade 2 | Perícia: Acrobacia: treinado, ou +2 | — |
| 2 | Artista Marcial | — | Dano base da arma = 1d6 (desarmado)<br>Dano base da arma = 1d8 (a partir do NEX 35%; desarmado)<br>Dano base da arma = 1d10 (a partir do NEX 70%; desarmado) | — |
| 3 | Ás do Volante | Agilidade 2 | Perícia: Pilotagem: treinado, ou +2 | sem custo, 1 vez por rodada |
| 4 | Atlético | Força 2 | Perícia: Atletismo: treinado, ou +2<br>Deslocamento +3 | — |
| 5 | Atraente | Presença 2 | Perícia: Artes +5 (contra pessoa; marcar: contra quem pode se sentir atraído por você)<br>Perícia: Diplomacia +5 (contra pessoa; marcar: contra quem pode se sentir atraído por você)<br>Perícia: Enganação +5 (contra pessoa; marcar: contra quem pode se sentir atraído por você)<br>Perícia: Intimidação +5 (contra pessoa; marcar: contra quem pode se sentir atraído por você) | — |
| 6 | Combater com Duas Armas | Agilidade 3; treinado em Luta ou Pontaria | — | sem custo, até o próximo turno → Testes de ataque –1 dado |
| 7 | Dedos Ágeis | Agilidade 2 | Perícia: Crime: treinado, ou +2 | — |
| 8 | Detector de Mentiras | Presença 2 | Perícia: Intuição: treinado, ou +2<br>alvo: Perícia: Enganação –10 (em ser; marcar: para mentir para você) | — |
| 9 | Especialista em Emergências | Intelecto 2 | Perícia: Medicina: treinado, ou +2 | — |
| 11 | Foco em Perícia | treinado na perícia escolhida | Primeira perícia escolhida +1 dado | — |
| 12 | Informado | Intelecto 2 | Perícia: Atualidades: treinado, ou +2<br>Qualquer teste de perícia: pode usar Atualidades (marcar: testes envolvendo informações, com aprovação do mestre) | — |
| 13 | Interrogador | Força 2 | Perícia: Intimidação: treinado, ou +2 | — |
| 14 | Inventário Organizado | Intelecto 2 | Capacidade de carga +Intelecto | — |
| 15 | Mentiroso Nato | Presença 2 | Perícia: Enganação: treinado, ou +2 | — |
| 16 | Observador | Intelecto 2 | Perícia: Investigação: treinado, ou +2<br>Perícia: Intuição +Intelecto | — |
| 17 | Pai de Pet | Presença 2 | Perícia: Adestramento: treinado, ou +2<br>Primeira perícia escolhida +2<br>Segunda perícia escolhida +2 | — |
| 18 | Palavras de Devoção | Presença 2 | Perícia: Religião: treinado, ou +2 | 3 PE, ação completa, até o fim: cena, 1 vez por cena → você e aliados: Resistência: mental +5 |
| 19 | Parceiro | treinado em Diplomacia; NEX 30% | — | — |
| 20 | Pensamento Tático | Intelecto 2 | Perícia: Tática: treinado, ou +2 | — |
| 21 | Personalidade Esotérica | Intelecto 2 | PE máximos +3<br>Perícia: Ocultismo: treinado, ou +2 | — |
| 22 | Persuasivo | Presença 2 | Perícia: Diplomacia: treinado, ou +2 | — |
| 23 | Pesquisador Científico | Intelecto 2 | Perícia: Ciências: treinado, ou +2<br>Perícia: Ocultismo: pode usar Ciências (marcar: para identificar criaturas)<br>Perícia: Sobrevivência: pode usar Ciências (marcar: para identificar animais) | — |
| 24 | Proativo | Agilidade 2 | Perícia: Iniciativa: treinado, ou +2 | — |
| 25 | Provisões de Emergência | — | — | sem custo, ação de interlúdio, 1 vez por missão |
| 26 | Racionalidade Inflexível | Intelecto 3 | Perícia: Vontade: pode usar Intelecto<br>PE máximos: pode usar Intelecto | — |
| 27 | Rato de Computador | Intelecto 2 | Perícia: Tecnologia: treinado, ou +2 | sem custo, neste teste, 1 vez por cena → Qualquer teste de perícia: pode usar Tecnologia (marcar: procurar pistas com acesso a um computador) |
| 28 | Resposta Rápida | Agilidade 2 | Perícia: Reflexos: treinado, ou +2 | 2 PE, neste teste → Perícia: Percepção: pode usar Reflexos (marcar: para evitar ficar desprevenido) |
| 29 | Saque Rápido | treinado em Iniciativa | — | — |
| 30 | Sentidos Aguçados | Presença 2 | Perícia: Percepção: treinado, ou +2 | — |
| 31 | Sobrevivencialista | Intelecto 2 | Perícia: Sobrevivência: treinado, ou +2<br>Perícia: Fortitude +2 (marcar: contra efeitos de clima)<br>Perícia: Reflexos +2 (marcar: contra efeitos de clima)<br>Perícia: Vontade +2 (marcar: contra efeitos de clima) | — |
| 32 | Sorrateiro | Agilidade 2 | Perícia: Furtividade: treinado, ou +2 | — |
| 33 | Talentoso | Presença 2 | Perícia: Artes: treinado, ou +2 | — |
| 34 | Teimosia Obstinada | Presença 2 | Perícia: Vontade: treinado, ou +2 | 2 PE, neste teste → Perícia: Vontade +5 (marcar: contra condição mental ou mudança de atitude) |
| 35 | Tenacidade | Vigor 2 | Perícia: Fortitude: treinado, ou +2 | — |
| 36 | Tiro Certeiro | treinado em Pontaria | Dano +Agilidade (com arma de disparo) | — |
| 37 | Vitalidade Reforçada | Vigor 2 | PV máximos +1 a cada 5% de NEX<br>Perícia: Fortitude +2 | — |
| 38 | Vontade Inabalável | Presença 2 | PE máximos +1 a cada 10% de NEX<br>Perícia: Vontade +2 | — |

## Origem

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 39 | Saber é Poder | — | — | 2 PE, neste teste → Testes de Intelecto +5 |
| 40 | Técnica Medicinal | — | PV curados por você +Intelecto | — |
| 41 | Vislumbres do Passado | — | — | sem custo, 1 vez por sessão → PE temporários +1d4 |
| 42 | Magnum Opus | — | — | sem custo, até o fim: cena, 1 vez por missão → Testes de Presença +5 (contra pessoa; marcar: contra quem o reconheceu) |
| 43 | 110% | — | — | 2 PE, neste teste → Testes de Força +5 (marcar: perícia, exceto Luta e Pontaria); Testes de Agilidade +5 (marcar: perícia, exceto Luta e Pontaria) |
| 46 | Traços do Outro Lado | — | Recebe: Poder adicional<br>Sanidade inicial ÷2 | — |
| 47 | Calejado | — | PV máximos +1 a cada 5% de NEX | — |
| 48 | Ferramenta Favorita | — | Categoria do item –1 (no item escolhido) | — |
| 49 | Processo Otimizado | — | — | 2 PE, neste teste → Qualquer teste de perícia +5 (marcar: teste estendido ou revisar documentos) |
| 50 | Faro para Pistas | — | — | 1 PE, neste teste, 1 vez por cena → Qualquer teste de perícia +5 (marcar: procurar pistas) |
| 51 | Mão Pesada | — | Dano +2 (com arma corpo a corpo) | — |
| 52 | Patrocinador da Ordem | — | Limite de crédito +1 | — |
| 53 | Posição de Combate | — | — | 2 PE, 1 vez por cena |
| 54 | Para Bellum | — | Dano +2 (com arma de fogo) | — |
| 55 | Ferramenta de Trabalho | — | Testes de ataque +1 (com a arma escolhida)<br>Dano +1 (com a arma escolhida)<br>Margem de ameaça +1 (com a arma escolhida)<br>Recebe: Proficiência com a arma escolhida (com a arma escolhida) | — |
| 56 | Patrulha | — | Defesa +2 | — |
| 57 | Acalentar | — | Perícia: Religião +5 (marcar: para acalmar)<br>alvo: Sanidade atual +1d6 +Presença (em pessoa; marcar: ao acalmar a pessoa) | — |
| 58 | Espírito Cívico | — | — | 1 PE, neste teste → Bônus dado ao ajudar +2 |
| 59 | Eu Já Sabia | — | Resistência: mental +Intelecto | — |
| 60 | Motor de Busca | — | — | 2 PE, neste teste → Qualquer teste de perícia: pode usar Tecnologia (marcar: com acesso à internet e a critério do mestre) |
| 61 | Desbravador | — | — | 2 PE, neste teste → Perícia: Adestramento +5; Perícia: Sobrevivência +5 |
| 62 | Impostor | — | — | 2 PE, neste teste, 1 vez por cena → Qualquer teste de perícia: pode usar Enganação |
| 63 | Dedicação | — | PE máximos +1 a cada NEX ímpar<br>Limite de PE por turno +1 | — |
| 64 | Cicatrizes Psicológicas | — | Sanidade máxima +1 a cada 5% de NEX<br>Perícia: Vontade +1 dado (jogando sem Sanidade; marcar: contra efeitos de medo) | — |
| 65 | Companheiro Animal | — | Perícia: Diplomacia: pode usar Adestramento (marcar: para mudar a atitude de animais)<br>Primeira perícia escolhida +2 | — |
| 66 | Acostumado ao Extremo | — | — | 1 PE +1 PE por uso anterior na cena → Dano recebido –5 (marcar: dano de fogo, de frio ou mental) |
| 68 | Poder da Amizade | — | Qualquer teste de perícia +2 (marcar: em alcance médio do melhor amigo e podendo trocar olhares)<br>PE máximos –1 a cada 5% de NEX (marcar: se o melhor amigo morreu nesta missão) | — |
| 69 | Não É Fantasia, É Cosplay! | — | Perícia: Enganação: pode usar Artes (marcar: para se disfarçar)<br>Qualquer teste de perícia +2 (marcar: usando um cosplay relacionado ao teste) | — |
| 70 | Conexões | — | Perícia: Diplomacia +2 | 2 PE, até o fim: cena → Qualquer teste de perícia: pode usar Diplomacia (marcar: um teste de perícia que o NPC contatado conheça) |
| 71 | Manual do Sobrevivente | — | — | 2 PE, neste teste → Perícia: Fortitude +5 (marcar: armadilhas, clima, doenças, fome, sede, fumaça, sono, sufocamento ou veneno); Perícia: Reflexos +5 (marcar: armadilhas, clima, doenças, fome, sede, fumaça, sono, sufocamento ou veneno); Perícia: Vontade +5 (marcar: armadilhas, clima, doenças, fome, sede, fumaça, sono, sufocamento ou veneno) |
| 72 | Mutação | — | Resistência a todo dano +2<br>Primeira perícia escolhida +2<br>Perícia: Diplomacia –1 dado | — |
| 73 | Conhecimento Oculto | — | Qualquer teste de perícia +2 (contra criatura paranormal; marcar: contra a criatura identificada, até o fim da missão) | — |
| 74 | Através da Lente | — | — | 2 PE, neste teste → Qualquer teste de perícia +5 (marcar: Investigação, Percepção ou adquirir pistas, por câmera ou fotos) |
| 75 | Invenção Paranormal | — | — | sem custo, ação padrão |
| 76 | A Culpa é das Estrelas | — | — | 1 PE, até o fim: cena, 1 vez por cena → Qualquer teste de perícia +2 (marcar: se caiu o número da sorte) |
| 77 | Luto Habitual | — | Dano recebido ÷2 (marcar: dano mental de cenas ligadas à rotina de um legista) | 2 PE, neste teste → Perícia: Medicina +5 (marcar: primeiros socorros ou necropsia) |
| 78 | Mapa Celeste | — | — | 2 PE |
| 79 | Fôlego de Nadador | — | PV máximos +5 | — |
| 80 | Mãos no Volante | — | — | 2 PE, neste teste → Perícia: Pilotagem +5 (marcar: enquanto pilota); Perícia: Fortitude +5 (marcar: enquanto pilota); Perícia: Reflexos +5 (marcar: enquanto pilota); Perícia: Vontade +5 (marcar: enquanto pilota) |
| 81 | O Inteligentão | — | Dados de bônus da ação ler +1 | — |
| 82 | Luta ou Fuga | — | Perícia: Vontade +2<br>PE temporários +2 (marcar: ao surgir uma referência à premonição, até o fim da cena) | — |
| 83 | Terapia (Psicólogo) | — | Perícia: Diplomacia: pode usar Profissão (marcar: com Profissão (psicólogo)) | 2 PE, neste teste, 1 vez por rodada → você e aliados: Perícia: Fortitude: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)); você e aliados: Perícia: Reflexos: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)); você e aliados: Perícia: Vontade: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)) |
| 84 | Encontrar a Verdade | — | Perícia: Diplomacia: pode usar Investigação (marcar: para persuadir ou mudar atitude) | 2 PE, neste teste → Perícia: Investigação +5 |

## Classe

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 85 | Transcender | — | Recebe: Poder adicional<br>Sanidade ganha neste aumento de NEX = 0 | — |
| 86 | Treinamento em Perícia | — | Primeira perícia escolhida: sobe um grau<br>Segunda perícia escolhida: sobe um grau | — |
| 87 | Armamento Pesado | Força 2 | Recebe: Proficiência com armas pesadas | — |
| 88 | Ataque de Oportunidade | — | — | 1 PE, reação |
| 89 | Combate Defensivo | Intelecto 2 | — | sem custo, até o próximo turno → Testes de ataque –1 dado; Defesa +5 |
| 90 | Golpe Demolidor | Força 2; treinado em Luta | — | 1 PE, neste teste → Dados de dano da arma +2 (marcar: manobra quebrar ou ataque a objeto) |
| 91 | Golpe Pesado | — | Dados de dano da arma +1 (com arma corpo a corpo) | — |
| 92 | Incansável | — | — | 2 PE, 1 vez por cena → Qualquer teste de perícia: pode usar Força (marcar: na ação de investigação adicional); Qualquer teste de perícia: pode usar Agilidade (marcar: na ação de investigação adicional) |
| 93 | Presteza Atlética | — | — | 1 PE, neste teste → Qualquer teste de perícia: pode usar Força (marcar: para facilitar a investigação); Qualquer teste de perícia: pode usar Agilidade (marcar: para facilitar a investigação); aliados: Qualquer teste de perícia +1 dado (marcar: próximo aliado que usar o seu bônus) |
| 94 | Proteção Pesada | NEX 30% | Recebe: Proficiência com proteções pesadas | — |
| 95 | Reflexos Defensivos | Agilidade 2 | Defesa +2<br>Perícia: Fortitude +2<br>Perícia: Reflexos +2<br>Perícia: Vontade +2 | — |
| 96 | Segurar o Gatilho | NEX 60% | — | 2 PE +2 PE por ataque anterior no turno |
| 97 | Sentido Tático | Intelecto 2; treinado em Percepção; treinado em Tática | — | 2 PE, ação movimento, até o fim: cena → Defesa +Intelecto; Perícia: Fortitude +Intelecto; Perícia: Reflexos +Intelecto; Perícia: Vontade +Intelecto |
| 98 | Tanque de Guerra | Proteção Pesada | Defesa +2 (com proteção pesada)<br>Resistência a todo dano +2 (com proteção pesada) | — |
| 99 | Tiro de Cobertura | — | — | 1 PE, ação padrão, até o próximo turno → alvo: Testes de ataque –5 (em ser) |
| 101 | Caminho para Forca | — | — | **Sacrifício:** 1 PE → aliados: Qualquer teste de perícia +1 dado (marcar: na perseguição)<br>**Chamar atenção:** 1 PE → aliados: Visibilidade –1 |
| 102 | Ciente das Cicatrizes | treinado em Luta ou Pontaria | Qualquer teste de perícia: pode usar Luta (marcar: pistas sobre armas ou ferimentos)<br>Qualquer teste de perícia: pode usar Pontaria (marcar: pistas sobre armas ou ferimentos) | — |
| 103 | Correria Desesperada | — | Deslocamento +3<br>Qualquer teste de perícia +1 dado (marcar: para fugir em uma perseguição) | — |
| 105 | Instinto de Fuga | treinado em Intuição | Qualquer teste de perícia +2 (marcar: em cenas de perseguição ou semelhantes) | — |
| 106 | Mochileiro | Vigor 2 | Capacidade de carga +5<br>Limite de vestimentas +1 | — |
| 107 | Paranoia Defensiva | — | — | 3 PE, uma rodada, até o fim: cena, 1 vez por cena → você e aliados: Defesa +5 (marcar: se escolheu Defesa, contra o próximo ataque); você e aliados: Qualquer teste de perícia +5 (marcar: se escolheu perícia, em um único teste) |
| 108 | Sacrificar os Joelhos | treinado em Atletismo | — | 2 PE, 1 vez por cena |
| 109 | Sem Tempo, Irmão | — | — | sem custo, 1 vez por cena |
| 110 | Valentão | — | Perícia: Intimidação: pode usar Força | 1 PE, ação livre, 1 vez por cena |
| 111 | Balística Avançada | — | Recebe: Proficiência com armas táticas de fogo<br>Dano +2 (com arma de fogo) | — |
| 112 | Conhecimento Aplicado | Intelecto 2 | — | 2 PE, neste teste → Qualquer teste de perícia: pode usar Intelecto (marcar: exceto Luta e Pontaria) |
| 113 | Hacker | treinado em Tecnologia | Perícia: Tecnologia +5 (marcar: para invadir sistemas) | — |
| 114 | Mãos Rápidas | Agilidade 3; treinado em Crime | — | 1 PE, ação livre |
| 115 | Mochila de Utilidades | — | Categoria do item –1 (no item escolhido)<br>Espaço do item –1 (no item escolhido) | — |
| 116 | Movimento Tático | treinado em Atletismo | — | 1 PE, até o fim: turno |
| 117 | Na Trilha Certa | — | — | 1 PE +1 PE por sucesso acumulado, neste teste → Qualquer teste de perícia +1 dado (marcar: próximo teste para procurar pistas, por sucesso acumulado) |
| 118 | Nerd | — | — | 2 PE, 1 vez por cena |
| 119 | Ninja Urbano | — | Recebe: Proficiência com armas táticas corpo a corpo<br>Recebe: Proficiência com armas táticas de disparo<br>Dano +2 (com arma corpo a corpo)<br>Dano +2 (com arma de disparo) | — |
| 120 | Pensamento Ágil | — | — | 2 PE, 1 vez por rodada |
| 121 | Perito em Explosivos | — | DT dos explosivos +Intelecto | — |
| 122 | Primeira Impressão | — | Perícia: Diplomacia +2 dados (marcar: primeiro teste dessas perícias na cena)<br>Perícia: Enganação +2 dados (marcar: primeiro teste dessas perícias na cena)<br>Perícia: Intimidação +2 dados (marcar: primeiro teste dessas perícias na cena)<br>Perícia: Intuição +2 dados (marcar: primeiro teste dessas perícias na cena) | — |
| 123 | Acolher o Terror | — | Vezes por sessão que pode se entregar ao medo +1 | — |
| 124 | Contatos Oportunos | treinado em Crime | — | sem custo, ação de interlúdio, até o fim: missão |
| 125 | Disfarce Sutil | Presença 2; treinado em Enganação | — | 1 PE, ação completa, neste teste → Perícia: Enganação +5 (marcar: disfarçar-se usando um kit) |
| 126 | Esconderijo Desesperado | — | Visibilidade –1 (marcar: ao passar em um teste para se esconder) | — |
| 127 | Especialista Diletante | NEX 30% | Recebe: Poder adicional | — |
| 128 | Flashback | — | Recebe: Poder adicional | — |
| 129 | Leitura Fria | treinado em Intuição | — | sem custo, até o fim: missão, 1 vez por interlúdio → PE temporários +2 (marcar: por pergunta sem resposta) |
| 130 | Mãos Firmes | treinado em Furtividade | — | 2 PE, neste teste → Perícia: Furtividade +1 dado (marcar: esconder-se ou manipular objeto discretamente) |
| 131 | Plano de Fuga | — | Testes de Força: pode usar Intelecto (marcar: para criar obstáculos em uma perseguição) | 2 PE, 1 vez por cena |
| 132 | Remoer Memórias | Intelecto 1 | — | 2 PE, neste teste, 1 vez por cena |
| 133 | Resistir à Pressão | treinado em Investigação | — | 5 PE, 1 vez por cena → Rodadas de urgência +1; você e aliados: Qualquer teste de perícia +2 (marcar: na rodada adicional) |
| 134 | Camuflar Ocultismo | — | — | **Ocultar símbolos:** sem custo, ação livre<br>**Dispensar componentes e gestos:** 2 PE |
| 135 | Criar Selo | — | — | PE variável, ação de interlúdio |
| 136 | Envolto em Mistério | — | Perícia: Enganação +5 (contra pessoa; marcar: contra leigos em Ocultismo, a critério do mestre)<br>Perícia: Intimidação +5 (contra pessoa; marcar: contra leigos em Ocultismo, a critério do mestre) | — |
| 137 | Especialista em Elemento | — | DT dos rituais +2 (em rituais do elemento escolhido) | — |
| 138 | Ferramentas Paranormais | — | Categoria do item –1 (no item escolhido) | — |
| 139 | Fluxo de Poder | NEX 60% | — | — |
| 140 | Guiado pelo Paranormal | — | — | 2 PE, 1 vez por cena |
| 141 | Identificação Paranormal | — | Perícia: Ocultismo +10 (marcar: para identificar criaturas, objetos ou rituais) | — |
| 142 | Improvisar Componentes | — | — | sem custo, ação completa, 1 vez por cena |
| 143 | Intuição Paranormal | — | — | **Facilitar com Intelecto:** sem custo, neste teste → Qualquer teste de perícia +Intelecto<br>**Facilitar com Presença:** sem custo, neste teste → Qualquer teste de perícia +Presença |
| 144 | Mestre em Elemento | Especialista em Elemento com a mesma escolha; NEX 45% | Custo dos rituais em PE –1 (em rituais do elemento escolhido; não acumula) | — |
| 145 | Ritual Potente | Intelecto 2 | Dano e cura dos rituais +Intelecto | — |
| 146 | Ritual Predileto | — | Custo dos rituais em PE –1 (no ritual escolhido) | — |
| 147 | Tatuagem Ritualística | — | Custo dos rituais em PE –1 (em rituais de alcance pessoal em você; não acumula) | — |
| 148 | Deixe os Sussurros Guiarem | — | — | 2 PE, uma rodada, até o fim: cena, 1 vez por cena → Qualquer teste de perícia +2 (marcar: para investigação) |
| 149 | Domínio Esotérico | Intelecto 3 | — | — |
| 150 | Estalos Macabros | — | — | 1 PE, neste teste → Qualquer teste de perícia: pode usar Ocultismo (marcar: para atrapalhar a atenção de outro ser); Perícia: Ocultismo +5 (contra pessoa ou animal) |
| 151 | Minha Dor me Impulsiona | Vigor 2 | — | 1 PE, neste teste → Perícia: Acrobacia +1d6 (marcar: com pelo menos 5 pontos de dano); Perícia: Atletismo +1d6 (marcar: com pelo menos 5 pontos de dano); Perícia: Furtividade +1d6 (marcar: com pelo menos 5 pontos de dano) |
| 152 | Nos Olhos do Monstro | — | — | 3 PE, uma rodada, até o fim: cena → Qualquer teste de perícia +5 (contra criatura paranormal; marcar: contra a criatura encarada, exceto ataques) |
| 153 | Olhar Sinistro | Presença 1 | Perícia: Ocultismo: pode usar Presença<br>Perícia: Intimidação: pode usar Ocultismo (marcar: para coagir) | — |
| 154 | Sentido Premonitório | — | — | 3 PE, 1 PE por rodada para manter, sustentada |
| 155 | Sincronia Paranormal | Presença 2 | — | 2 PE, 1 PE por rodada para manter, ação padrão, sustentada → aliados: Qualquer teste de perícia +Presença dados (marcar: total a dividir por rodada, em perícias de Intelecto ou Presença) |
| 156 | Traçado Conjuratório | — | — | 1 PE, ação completa, até o fim: cena → Perícia: Ocultismo +2 (marcar: dentro do símbolo); Perícia: Fortitude +2 (marcar: dentro do símbolo); Perícia: Reflexos +2 (marcar: dentro do símbolo); Perícia: Vontade +2 (marcar: dentro do símbolo); DT dos rituais +2 (marcar: dentro do símbolo) |

## Habilidades de classe

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 157 | Ataque Especial | — | — | **+5:** 2 PE, neste teste → Ataque ou dano, dividido de 5 em 5 +5<br>**+10:** a partir do NEX 25%, 3 PE, neste teste → Ataque ou dano, dividido de 5 em 5 +10<br>**+15:** a partir do NEX 55%, 4 PE, neste teste → Ataque ou dano, dividido de 5 em 5 +15<br>**+20:** a partir do NEX 85%, 5 PE, neste teste → Ataque ou dano, dividido de 5 em 5 +20 |
| 158 | Eclético | — | — | 2 PE, neste teste → Qualquer teste de perícia: pelo menos treinado |
| 159 | Perito | — | — | **+1d6:** 2 PE, neste teste → Primeira perícia escolhida +1d6; Segunda perícia escolhida +1d6<br>**+1d8:** a partir do NEX 25%, 3 PE, neste teste → Primeira perícia escolhida +1d8; Segunda perícia escolhida +1d8<br>**+1d10:** a partir do NEX 55%, 4 PE, neste teste → Primeira perícia escolhida +1d10; Segunda perícia escolhida +1d10<br>**+1d12:** a partir do NEX 85%, 5 PE, neste teste → Primeira perícia escolhida +1d12; Segunda perícia escolhida +1d12 |
| 160 | Engenhosidade | — | — | **Veterano, além do custo de Eclético:** 2 PE, neste teste → Qualquer teste de perícia: pelo menos veterano<br>**Expert, além do custo de Eclético:** a partir do NEX 75%, 4 PE, neste teste → Qualquer teste de perícia: pelo menos expert |
| 161 | Escolhido pelo Outro Lado | — | Círculo máximo de ritual = 1<br>Círculo máximo de ritual = 2 (a partir do NEX 25%)<br>Círculo máximo de ritual = 3 (a partir do NEX 55%)<br>Círculo máximo de ritual = 4 (a partir do NEX 85%) | — |
| 162 | Aumento de Atributo (agentes) | — | Atributo escolhido +1 | — |
| 164 | Versatilidade | — | Recebe: Poder adicional | — |
| 165 | Empenho | — | — | 1 PE, neste teste → Qualquer teste de perícia +2 |
| 166 | Aumento de Atributo (Sobrevivente) | — | Atributo escolhido +1 | — |
| 167 | Cicatrizado | — | Perícia: Fortitude –1 dado (marcar: contra o perigo escolhido)<br>Perícia: Reflexos –1 dado (marcar: contra o perigo escolhido)<br>Perícia: Vontade –1 dado (marcar: contra o perigo escolhido) | sem custo, reação, permanente, 1 vez por sessão → PV máximos –1 (marcar: para ignorar dano mental ou gasto de PE); PE máximos –1 (marcar: para reduzir dano físico à metade) |

## Paranormais

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 169 | Resistir a Elemento | — | Resistência ao elemento escolhido +10<br>Resistência ao elemento escolhido +10 (só com Afinidade) | — |
| 170 | Expansão de Conhecimento | Conhecimento 1 | Recebe: Poder adicional<br>Recebe: Poder adicional (só com Afinidade) | — |
| 172 | Precognição | Conhecimento 1 | Defesa +2<br>Perícia: Fortitude +2<br>Perícia: Reflexos +2<br>Perícia: Vontade +2 | — |
| 173 | Sensitivo | — | Perícia: Diplomacia +5<br>Perícia: Intimidação +5<br>Perícia: Intuição +5<br>alvo: Qualquer teste de perícia –1 dado (em ser; só com Afinidade; marcar: teste oposto à sua Diplomacia, Intimidação ou Intuição) | — |
| 174 | Visão do Oculto | — | Perícia: Percepção +5 | — |
| 175 | Absorver Conhecimento | — | Custo dos rituais em PE –1 (só com Afinidade; marcar: ritual de Conhecimento com alvo 1 pessoa que você possa tocar; não acumula) | 1 PE, ação completa |
| 176 | Apatia Herege | Conhecimento 1 | — | 2 PE |
| 178 | Campo Protetor | Energia 1 | — | 1 PE, até o próximo turno → Defesa +5; Perícia: Reflexos +5 (só com Afinidade) |
| 179 | Causalidade Fortuita | — | DT para procurar pistas –5 (marcar: até encontrar uma pista; com Afinidade, sempre) | — |
| 180 | Golpe de Sorte | Energia 1 | Margem de ameaça +1<br>Multiplicador de crítico +1 (só com Afinidade) | — |
| 181 | Manipular Entropia | Energia 1 | — | 2 PE |
| 182 | Conexão Empática | Energia 1 | — | 2 PE, ação completa, até o fim: cena → Testes de Intelecto +5 (contra objeto; só com Afinidade); Testes de Presença +5 (contra objeto; só com Afinidade) |
| 183 | Valer-se do Caos | — | — | sem custo, neste teste → Qualquer teste de perícia +1 dado |
| 184 | Encarar a Morte | — | Limite de PE por turno +1 (em cena de ação)<br>Limite de PE por turno +2 (só com Afinidade; em cena de ação) | — |
| 185 | Escapar da Morte | Morte 1 | — | sem custo, 1 vez por cena |
| 186 | Potencial Aprimorado | — | PE máximos +1 a cada 5% de NEX<br>PE máximos +1 a cada 5% de NEX (só com Afinidade) | — |
| 187 | Potencial Reaproveitado | — | — | sem custo, até o fim: cena, 1 vez por rodada → PE temporários +2; PE temporários +1 (só com Afinidade) |
| 188 | Surto Temporal | Morte 2 | — | 3 PE, 1 vez por cena |
| 189 | Antecipar Vitalidade | — | — | sem custo, neste teste → Qualquer teste de perícia +1 dado |
| 190 | Aura de Pavor | — | — | 2 PE, ação movimento, até o fim: cena |
| 191 | Anatomia Insana | Sangue 2 | — | — |
| 192 | Arma de Sangue | — | — | **Criar a arma:** 2 PE, ação movimento, até o fim: cena<br>**Ataque adicional:** 1 PE, 1 vez por turno |
| 193 | Sangue de Ferro | — | PV máximos +2 a cada 5% de NEX<br>Perícia: Fortitude +5 (só com Afinidade) | — |
| 194 | Sangue Fervente | Sangue 2 | — | **Agilidade:** sem custo → Atributo: Agilidade +1 (machucado); Atributo: Agilidade +1 (só com Afinidade; machucado)<br>**Força:** sem custo → Atributo: Força +1 (machucado); Atributo: Força +1 (só com Afinidade; machucado) |
| 195 | Sangue Vivo | Sangue 1 | — | sem custo, até o fim: cena, 1 vez por cena → Cura acelerada +2 (machucado); Cura acelerada +3 (só com Afinidade; machucado) |
| 196 | Espreitar da Besta | — | Perícia: Furtividade +5<br>Perícia: Furtividade +5 (só com Afinidade)<br>Perícia: Atletismo: pode usar Furtividade (marcar: em perseguições, se for o caçador) | — |
| 197 | Instintos Sanguinários | — | Perícia: Fortitude +5 (só com Afinidade; marcar: contra armadilhas)<br>Perícia: Reflexos +5 (só com Afinidade; marcar: contra armadilhas)<br>Perícia: Vontade +5 (só com Afinidade; marcar: contra armadilhas) | — |

## Trilha

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 198 | A Favorita | — | Categoria do item –1 (com a arma favorita) | — |
| 199 | Técnica Secreta | — | Categoria do item –1 (com a arma favorita) | **Amplo:** 2 PE, neste teste<br>**Destruidor:** 2 PE, neste teste → Multiplicador de crítico +1 (com a arma favorita) |
| 200 | Técnica Sublime | — | — | **Letal:** 2 PE, neste teste → Margem de ameaça +2 (com a arma favorita)<br>**Letal, duas vezes:** 4 PE, neste teste → Margem de ameaça +5 (com a arma favorita)<br>**Perfurante:** 2 PE, neste teste → Resistência a dano ignorada +5 (com a arma favorita) |
| 201 | Máquina de Matar | — | Categoria do item –1 (com a arma favorita)<br>Margem de ameaça +2 (com a arma favorita)<br>Dados de dano da arma +1 (com a arma favorita) | — |
| 202 | Inspirar Confiança | — | — | 2 PE, reação |
| 203 | Estrategista | — | — | 1 PE +1 PE por alvo adicional, ação padrão |
| 204 | Brecha na Guarda | — | — | 2 PE, reação, 1 vez por rodada |
| 205 | Oficial Comandante | — | — | 5 PE, ação padrão |
| 206 | Técnica Letal | — | Margem de ameaça +2 (com arma corpo a corpo) | — |
| 207 | Revidar | — | — | 2 PE, reação |
| 208 | Força Opressora | — | — | **Derrubar ou empurrar:** 1 PE, ação livre<br>**Atacar o alvo caído:** 1 PE |
| 209 | Potência Máxima | — | Ataque ou dano, dividido de 5 em 5 ×2 (com arma corpo a corpo) | — |
| 210 | Iniciativa Aprimorada | — | Perícia: Iniciativa +5 | — |
| 211 | Ataque Extra | — | — | 2 PE, 1 vez por rodada |
| 212 | Surto de Adrenalina | — | — | 5 PE, 1 vez por rodada |
| 214 | Casca Grossa | — | PV máximos +1 a cada 5% de NEX<br>Resistência a dano do bloqueio +Vigor | — |
| 215 | Cai Dentro | — | — | 1 PE, reação |
| 216 | Duro de Matar | — | — | **Dano comum:** 2 PE, reação → Dano recebido ÷2 (marcar: dano não paranormal)<br>**Dano paranormal:** a partir do NEX 85%, 2 PE, reação → Dano recebido ÷2 (marcar: dano paranormal) |
| 217 | Inquebrável | — | Defesa +5 (machucado)<br>Resistência a todo dano +5 (machucado) | — |
| 218 | Carteirada | — | Primeira perícia escolhida: treinado, ou +2 | — |
| 219 | O Sorriso | — | Perícia: Diplomacia +2<br>Perícia: Enganação +2 | **Rolar de novo:** 2 PE<br>**Acalmar a si mesmo:** sem custo, 1 vez por cena |
| 220 | Método Investigativo | — | Rodadas de urgência +1 | 2 PE +2 PE por uso anterior na cena |
| 221 | Multifacetado | — | — | 5 SAN, até o fim: cena, 1 vez por cena |
| 222 | Rastrear o Paranormal | — | Perícia: Sobrevivência: treinado, ou +2<br>Perícia: Ocultismo: pode usar Sobrevivência (marcar: para identificar criaturas)<br>Perícia: Investigação: pode usar Sobrevivência (marcar: para encontrar rastros, pistas e criaturas paranormais)<br>Perícia: Percepção: pode usar Sobrevivência (marcar: para encontrar rastros, pistas e criaturas paranormais) | — |
| 223 | Estudar Fraquezas | — | — | sem custo, ação de interlúdio, até o fim: missão → Qualquer teste de perícia +1 (marcar: contra a criatura estudada, por pista) |
| 224 | Atacar das Sombras | — | Visibilidade –1 (marcar: no início de cenas de furtividade) | — |
| 225 | Estudar a Presa | — | Qualquer teste de perícia +1 dado (marcar: contra a presa)<br>Margem de ameaça +1 (marcar: contra a presa)<br>Multiplicador de crítico +1 (marcar: contra a presa)<br>Resistência a todo dano +5 (marcar: contra a presa) | — |
| 226 | Ser Amaldiçoado | — | Perícia: Ocultismo: treinado, ou +2<br>Resistência: balístico +5 (Sangue; com a etapa ritualística feita)<br>Resistência: Sangue +5 (Sangue; com a etapa ritualística feita)<br>Resistência: perfuração +5 (Morte; com a etapa ritualística feita)<br>Resistência: Morte +5 (Morte; com a etapa ritualística feita)<br>Resistência: balístico +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: Conhecimento +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: corte +5 (Energia; com a etapa ritualística feita)<br>Resistência: eletricidade +5 (Energia; com a etapa ritualística feita)<br>Resistência: fogo +5 (Energia; com a etapa ritualística feita)<br>Resistência: Energia +5 (Energia; com a etapa ritualística feita)<br>Perícia: Ciências –1 dado (Sangue; com a etapa ritualística feita)<br>Perícia: Intuição –1 dado (Sangue; com a etapa ritualística feita)<br>Perícia: Diplomacia –1 dado (Morte; com a etapa ritualística feita)<br>Perícia: Enganação –1 dado (Morte; com a etapa ritualística feita)<br>Perícia: Atletismo –1 dado (Conhecimento; com a etapa ritualística feita)<br>Perícia: Acrobacia –1 dado (Conhecimento; com a etapa ritualística feita)<br>Perícia: Investigação –1 dado (Energia; com a etapa ritualística feita)<br>Perícia: Percepção –1 dado (Energia; com a etapa ritualística feita)<br>Dano +Vigor (Sangue; com a etapa ritualística feita; marcar: em contra-ataques)<br>PV máximos +Força (Morte; com a etapa ritualística feita)<br>Defesa +Intelecto (Conhecimento; com a etapa ritualística feita)<br>Resistência a dano do bloqueio +Agilidade (Energia; com a etapa ritualística feita) | — |
| 227 | Ser Macabro | — | Resistência: balístico +5 (Sangue; com a etapa ritualística feita)<br>Resistência: Sangue +5 (Sangue; com a etapa ritualística feita)<br>Resistência: perfuração +5 (Morte; com a etapa ritualística feita)<br>Resistência: Morte +5 (Morte; com a etapa ritualística feita)<br>Resistência: balístico +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: Conhecimento +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: corte +5 (Energia; com a etapa ritualística feita)<br>Resistência: eletricidade +5 (Energia; com a etapa ritualística feita)<br>Resistência: fogo +5 (Energia; com a etapa ritualística feita)<br>Resistência: Energia +5 (Energia; com a etapa ritualística feita)<br>Perícia: Ciências –1 dado (Sangue; com a etapa ritualística feita)<br>Perícia: Intuição –1 dado (Sangue; com a etapa ritualística feita)<br>Perícia: Diplomacia –1 dado (Morte; com a etapa ritualística feita)<br>Perícia: Enganação –1 dado (Morte; com a etapa ritualística feita)<br>Perícia: Atletismo –1 dado (Conhecimento; com a etapa ritualística feita)<br>Perícia: Acrobacia –1 dado (Conhecimento; com a etapa ritualística feita)<br>Perícia: Investigação –1 dado (Energia; com a etapa ritualística feita)<br>Perícia: Percepção –1 dado (Energia; com a etapa ritualística feita)<br>PE máximos: pode usar Força (Sangue; com a etapa ritualística feita)<br>PE máximos: pode usar Vigor (Morte; com a etapa ritualística feita)<br>Perícia: Intimidação +1 dado (Morte; com a etapa ritualística feita)<br>Atributo: Intelecto +1 (Conhecimento; com a etapa ritualística feita)<br>Perícia: Enganação: pode usar Intelecto (Conhecimento; com a etapa ritualística feita)<br>PE máximos: pode usar Intelecto (Conhecimento; com a etapa ritualística feita)<br>PE máximos: pode usar Agilidade (Energia; com a etapa ritualística feita) | **Recuperar PV:** Sangue, 1 PE +1 PE por repetir o efeito, ação movimento → PV atuais +1d8 (com a etapa ritualística feita)<br>**Dano de Energia:** Energia, 1 PE +1 PE por repetir o efeito → Dano +1d6 (com a etapa ritualística feita) |
| 228 | Ser Assustador | — | Resistência: balístico +5 (Sangue; com a etapa ritualística feita)<br>Resistência: Sangue +5 (Sangue; com a etapa ritualística feita)<br>Resistência: perfuração +5 (Morte; com a etapa ritualística feita)<br>Resistência: Morte +5 (Morte; com a etapa ritualística feita)<br>Resistência: balístico +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: Conhecimento +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: corte +5 (Energia; com a etapa ritualística feita)<br>Resistência: eletricidade +5 (Energia; com a etapa ritualística feita)<br>Resistência: fogo +5 (Energia; com a etapa ritualística feita)<br>Resistência: Energia +5 (Energia; com a etapa ritualística feita)<br>Atributo: Presença –1<br>PE atuais +2 (Morte; com a etapa ritualística feita; marcar: ao fazer um crítico ou reduzir um inimigo a 0 PV)<br>Resistência: químico +15 (Energia; com a etapa ritualística feita) | **Atacar com a mordida:** Sangue, 1 PE, 1 vez por rodada<br>**Esquecer uma perícia:** Conhecimento, sem custo, até o fim: cena<br>**Drenar fonte portátil:** Energia, sem custo, ação movimento → PE atuais +1d4<br>**Drenar fonte grande:** Energia, sem custo, ação movimento → PE atuais +2d4<br>**Drenar fonte do tamanho de uma casa:** Energia, sem custo, ação movimento → PE atuais +4d4 |
| 229 | Ser Aterrorizante | — | Resistência: balístico +5 (Sangue; com a etapa ritualística feita)<br>Resistência: Sangue +5 (Sangue; com a etapa ritualística feita)<br>Resistência: perfuração +5 (Morte; com a etapa ritualística feita)<br>Resistência: Morte +5 (Morte; com a etapa ritualística feita)<br>Resistência: balístico +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: Conhecimento +5 (Conhecimento; com a etapa ritualística feita)<br>Resistência: corte +5 (Energia; com a etapa ritualística feita)<br>Resistência: eletricidade +5 (Energia; com a etapa ritualística feita)<br>Resistência: fogo +5 (Energia; com a etapa ritualística feita)<br>Resistência: Energia +5 (Energia; com a etapa ritualística feita)<br>Resistência: químico +5 (Energia; com a etapa ritualística feita)<br>Atributo: Intelecto –1 (Sangue)<br>Atributo: Força +1 (Sangue)<br>Atributo: Presença –1 (Morte)<br>Atributo: Vigor +1 (Morte)<br>Atributo: Força –1 (Conhecimento)<br>Atributo: Intelecto +1 (Conhecimento)<br>Atributo: Força –1 (Energia)<br>Atributo: Agilidade +1 (Energia)<br>PV atuais +5 (Sangue; marcar: ao causar dano com a mordida)<br>Deslocamento = 12 (Energia) | — |
| 230 | Mira de Elite | — | Recebe: Proficiência com armas de fogo de balas longas<br>Dano +Intelecto (com arma de balas longas) | — |
| 231 | Disparo Letal | — | — | 1 PE, até o próximo turno → Margem de ameaça +2 (marcar: no próximo ataque) |
| 232 | Disparo Impactante | — | — | 2 PE |
| 234 | Ataque Furtivo | — | — | 1 PE, neste teste, 1 vez por rodada → Dano +1d6; Dano +1d6 (a partir do NEX 40%); Dano +1d6 (a partir do NEX 65%); Dano +1d6 (a partir do NEX 99%) |
| 235 | Gatuno | — | Perícia: Atletismo +5<br>Perícia: Crime +5 | — |
| 236 | Assassinar | — | — | 3 PE, ação movimento, até o próximo turno |
| 237 | Sombra Fugaz | — | — | 3 PE |
| 238 | Paramédico | — | — | **Curar 2d10:** 2 PE, ação padrão → alvo: PV atuais +2d10<br>**Curar 3d10:** a partir do NEX 40%, 3 PE, ação padrão → alvo: PV atuais +3d10<br>**Curar 4d10:** a partir do NEX 65%, 4 PE, ação padrão → alvo: PV atuais +4d10<br>**Curar 5d10:** a partir do NEX 99%, 5 PE, ação padrão → alvo: PV atuais +5d10 |
| 239 | Equipe de Trauma | — | — | 2 PE, ação padrão |
| 240 | Resgate | — | você e aliados: Defesa +5 (marcar: você e o aliado, ao curar ou remover condição dele) | sem custo, ação livre, 1 vez por rodada |
| 241 | Reanimação | — | — | 10 PE, ação completa, 1 vez por cena |
| 242 | Eloquência | — | — | 1 PE +1 PE por alvo adicional, ação completa |
| 243 | Discurso Motivador | — | — | **+1 dado:** 4 PE, ação padrão, até o fim: cena → você e aliados: Qualquer teste de perícia +1 dado<br>**+2 dados:** a partir do NEX 65%, 8 PE, ação padrão, até o fim: cena → você e aliados: Qualquer teste de perícia +2 dados |
| 244 | Eu Conheço um Cara | — | — | sem custo, 1 vez por missão |
| 245 | Truque de Mestre | — | — | 5 PE |
| 246 | Inventário Otimizado | — | Força usada no cálculo da carga +Intelecto | — |
| 247 | Remendão | — | Categoria do item –1 (em equipamento geral) | 1 PE, ação completa, até o fim: cena |
| 248 | Improvisar | — | — | 2 PE +2 PE por categoria do item, ação completa, até o fim: cena |
| 249 | Preparado para Tudo | — | — | +3 PE por categoria do item, ação movimento |
| 250 | Conhecimento Prático | — | — | 2 PE, neste teste → Qualquer teste de perícia: pode usar Intelecto (marcar: exceto Luta e Pontaria) |
| 251 | Leitor Contumaz | — | — | 2 PE, neste teste → Dados de bônus da ação ler +1 |
| 252 | Rato de Biblioteca | — | — | sem custo, 1 vez por cena |
| 253 | A Força do Saber | — | Atributo: Intelecto +1<br>PE máximos +Intelecto<br>Primeira perícia escolhida: pode usar Intelecto | — |
| 254 | Soluções Improvisadas | — | — | 2 PE |
| 255 | Fuga Obstinada | — | Qualquer teste de perícia +1 dado (marcar: para fugir de um inimigo) | — |
| 256 | Determinação Inquestionável | — | — | 5 PE, ação padrão, 1 vez por cena |
| 257 | Só Mais um Passo... | — | — | 5 PE, 1 vez por rodada |
| 258 | Mascate | — | Perícia: Profissão: pelo menos treinado<br>Capacidade de carga +5 | — |
| 260 | Laboratório de Campo | — | Perícia: Profissão: treinado, ou +5 | — |
| 261 | Achado Conveniente | — | — | 5 PE, ação completa, até o fim: cena |
| 262 | Ampliar Ritual | — | — | 2 PE |
| 263 | Acelerar Ritual | — | — | 4 PE, ação livre, 1 vez por rodada |
| 264 | Anular Ritual | — | — | PE variável |
| 267 | Abraçar a Dor | — | — | 2 PE, reação → Dano recebido ÷2 (marcar: dano não paranormal) |
| 272 | Rituais Eficientes | — | DT dos rituais +5 | — |
| 274 | Mente Sã | — | Perícia: Fortitude +5 (marcar: contra efeitos paranormais)<br>Perícia: Reflexos +5 (marcar: contra efeitos paranormais)<br>Perícia: Vontade +5 (marcar: contra efeitos paranormais) | — |
| 275 | Presença Poderosa | — | Limite de PE por turno para rituais +Presença | — |
| 276 | Inabalável | — | Resistência: mental +10<br>Resistência: paranormal +10 | — |
| 278 | Lâmina Maldita | — | Perícia: Luta: pode usar Ocultismo (marcar: com a arma amaldiçoada pelo ritual)<br>Perícia: Pontaria: pode usar Ocultismo (marcar: com a arma amaldiçoada pelo ritual) | 1 PE, ação movimento |
| 279 | Gladiador Paranormal | — | PE temporários +2 (marcar: ao acertar um ataque corpo a corpo em um inimigo) | — |
| 280 | Conjuração Marcial | — | — | 2 PE, ação livre, 1 vez por rodada |
| 282 | Revelação do Mal | — | Perícia: Religião: treinado, ou +2<br>Perícia: Ocultismo: pode usar Religião<br>Perícia: Investigação: pode usar Religião (marcar: para encontrar seres, rastros ou pistas paranormais)<br>Perícia: Percepção: pode usar Religião (marcar: para encontrar seres, rastros ou pistas paranormais) | — |
| 283 | Poder da Fé | — | Perícia: Religião: pelo menos veterano<br>Perícia: Religião +1 dado (marcar: se já era veterano ao receber este poder) | 2 PE, neste teste → Perícia: Fortitude: pode usar Religião (marcar: ao repetir um teste que falhou); Perícia: Reflexos: pode usar Religião (marcar: ao repetir um teste que falhou); Perícia: Vontade: pode usar Religião (marcar: ao repetir um teste que falhou) |
| 284 | Parareligiosidade | — | — | 2 PE |
| 285 | Chagas da Resistência | — | — | 10 PV → Sanidade atual = 1 |
| 287 | As Sombras Dentro de Mim | — | — | 2 PE, até o próximo turno → Perícia: Acrobacia +1 dado; Perícia: Atletismo +1 dado; Perícia: Furtividade +1 dado; Visibilidade –1 (marcar: se ela aumentar nessa rodada) |
| 288 | Ele Me Ensina | — | Recebe: Poder adicional | — |
| 289 | Tornamo-nos Um | — | — | **Presente da Obsessão:** Sangue, 6 PE, até o próximo turno, 1 vez por rodada → PV atuais +50<br>**Presente do Tempo:** Morte, 6 PE, 1 vez por rodada<br>**Presente do Saber:** Conhecimento, 6 PE, até o fim: cena, 1 vez por cena<br>**Presente do Espaço:** Energia, 6 PE, 1 vez por rodada |
| 290 | Terapia (Parapsicólogo) | — | Perícia: Diplomacia: pode usar Profissão (marcar: com Profissão (psicólogo)) | 2 PE, neste teste, 1 vez por rodada → você e aliados: Perícia: Fortitude: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)); você e aliados: Perícia: Reflexos: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)); você e aliados: Perícia: Vontade: pode usar Profissão (marcar: contra dano mental, com Profissão (psicólogo)) |
| 291 | Palavras-chave | — | — | 1 PE +1 PE por repetir o efeito → alvo: Sanidade atual +1 (em pessoa) |
| 292 | Reprogramação Mental | — | — | 5 PE, ação de interlúdio, até o fim: interlúdio |
| 293 | A Sanidade Está Lá Fora | — | — | 5 PE, ação movimento |
| 294 | Durão | — | PV máximos +4<br>PV máximos +2 (a partir do estágio 3) | — |
| 295 | Pancada Forte | — | — | 1 PE, neste teste → Testes de ataque +1 dado |
| 296 | Esperto | — | Primeira perícia escolhida: pelo menos treinado | — |
| 297 | Entendido | — | — | 1 PE, neste teste → Primeira perícia escolhida +1d4; Segunda perícia escolhida +1d4 |
| 298 | Esotérico | — | — | 1 PE, ação padrão |

## Alterações por NEX

| ID | Nome | Requisitos | Sempre | Ao usar |
|---:|---|---|---|---|
| 300 | Alteração: NEX 25% | — | Perícia: Ocultismo +2 (se treinado nela)<br>Primeira perícia escolhida –5 | — |
| 301 | Alteração: NEX 35% | — | PE máximos +atributo escolhido<br>Primeira perícia escolhida –5 | — |
| 302 | Alteração de Sangue: NEX 60% | — | Perícia: Sobrevivência +1 dado | — |
| 303 | Alteração de Sangue: NEX 75% | — | Perícia: Ciências –1 dado<br>Perícia: Medicina –1 dado<br>Perícia: Tecnologia –1 dado | — |
| 304 | Alteração de Sangue: NEX 90% | — | Perícia: Ciências –1 dado<br>Perícia: Medicina –1 dado<br>Perícia: Tecnologia –1 dado | **Eliminar penalidades de Sangue, ao conjurar Forma Monstruosa:** 2 PE |
| 305 | Alteração de Morte: NEX 60% | — | Perícia: Iniciativa +1 dado<br>Perícia: Reflexos +1 dado<br>Perícia: Diplomacia –1 dado<br>Perícia: Intuição –1 dado | — |
| 306 | Alteração de Morte: NEX 75% | — | Perícia: Diplomacia –1 dado<br>Perícia: Intuição –1 dado<br>Perícia: Enganação –2 dados<br>Perícia: Intimidação –2 dados | — |
| 311 | Alteração de Energia: NEX 60% | — | Testes de Presença –1 dado (marcar: se o 1d6 da cena deu 1, exceto em Vontade) | — |
| 312 | Alteração de Energia: NEX 75% | — | Testes de Presença –1 dado (marcar: se o 1d6 da cena deu 1, exceto em Vontade) | — |
| 313 | Alteração de Energia: NEX 90% | — | Testes de Presença –1 dado (marcar: se o 1d6 da cena deu 1, exceto em Vontade)<br>DT dos rituais +2 (marcar: ao digitar o ritual em um dispositivo eletrônico) | — |

## Só com descrição

Não mudam um valor da ficha, ou dependem de tabelas que ainda não existem, como a de rituais.

- 10 Estigmado
- 19 Parceiro
- 29 Saque Rápido
- 44 Ingrediente Secreto
- 45 O Crime Compensa
- 67 Fome do Outro Lado
- 100 Apego Angustiado
- 104 Engolir o Choro
- 139 Fluxo de Poder
- 149 Domínio Esotérico
- 163 Grau de Treinamento
- 168 Aprender Ritual
- 171 Percepção Paranormal
- 177 Afortunado
- 191 Anatomia Insana
- 213 Sempre Alerta
- 233 Atirar para Matar
- 259 Fabricação Própria
- 265 Canalizar o Medo
- 266 Poder do Flagelo
- 268 Absorver Agonia
- 269 Medo Tangível
- 270 Saber Ampliado
- 271 Grimório Ritualístico
- 273 Conhecendo o Medo
- 277 Presença do Medo
- 281 Lâmina do Medo
- 286 Poder Não Desejado
- 299 Iniciado
- 307 Alteração de Morte: NEX 90%
- 308 Alteração de Conhecimento: NEX 60%
- 309 Alteração de Conhecimento: NEX 75%
- 310 Alteração de Conhecimento: NEX 90%
