# Domínio: ficha de Ordem Paranormal RPG

Este documento descreve os dados e as interações que o sistema precisa conhecer. Ele não escolhe tecnologia e não é código.

- **Fontes:** Livro Base 1.3 (`LB`) e Sobrevivendo ao Horror 1.1 (`SaH`). Os números de página são os impressos no livro.
- **Notação:** `O` é um dado d20 somado ou retirado do teste, como nos livros. `⌊x⌋` é arredondar para baixo.
- As regras estão resumidas com minhas palavras. Para o texto exato, siga a página citada.

## 1. O que decide o projeto

Se você ler só uma seção, leia esta. São as sete conclusões que mais pesam na modelagem.

1. **A ficha é calculada, não digitada.** Quase todo número sai de atributos, NEX, classe e efeitos. O jogador guarda escolhas e o sistema calcula o resto.
2. **A fonte da verdade é o histórico de escolhas por NEX**, não o total atual. Aumentar Vigor ou Presença muda PV e PE de todos os níveis anteriores (LB 15), e transcender tira a Sanidade só daquele NEX (LB 114). Sem o histórico, não dá para recalcular nem voltar atrás.
3. **Quase tudo é "uma fonte que aplica efeitos".** Origem, poder, trilha, item, modificação, maldição, condição, ritual ativo e regra opcional fazem a mesma coisa: mudam um valor, sob uma condição, por um tempo. Um único motor de efeitos cobre todos (seção 5).
4. **As fórmulas precisam aceitar troca de atributo.** Vários poderes trocam o atributo do PE ou de uma perícia. `PE usa Presença` não pode ser fixo.
5. **NEX, nível e patente são três eixos diferentes.** No jogo padrão andam juntos, mas duas regras do SaH os separam. Os poderes têm que perguntar "qual o nível de experiência?", e não ler o NEX direto.
6. **As regras opcionais são da mesa, não do personagem.** Elas trocam fórmulas e até recursos inteiros: PE e SAN podem virar PD.
7. **Nem tudo deve ser automatizado.** Boa parte dos poderes depende do mestre. O sistema precisa saber mostrar o texto e o custo sem fingir que resolve a regra (seção 9).

## 2. Mapa das entidades

```mermaid
erDiagram
    MESA ||--o{ PERSONAGEM : reune
    MESA ||--|| REGRAS_DA_MESA : configura
    PERSONAGEM ||--|{ ESCOLHA_DE_NEX : registra
    PERSONAGEM ||--|| ESTADO_EM_JOGO : possui
    PERSONAGEM ||--o{ ITEM_DO_PERSONAGEM : carrega
    PERSONAGEM ||--o{ RITUAL_CONHECIDO : conhece
    ESCOLHA_DE_NEX }o--|| CATALOGO : aponta
    ITEM_DO_PERSONAGEM }o--|| CATALOGO : aponta
    RITUAL_CONHECIDO }o--|| CATALOGO : aponta
    ITEM_DO_PERSONAGEM ||--o{ MODIFICACAO : recebe
    ITEM_DO_PERSONAGEM ||--o{ MALDICAO : recebe
    CATALOGO ||--o{ EFEITO : define
    ESTADO_EM_JOGO ||--o{ CONDICAO_ATIVA : tem
    ESTADO_EM_JOGO ||--o{ EFEITO_TEMPORARIO : tem
```

Há três camadas, e vale mantê-las separadas:

| Camada | O que é | Quem muda | Exemplo |
|---|---|---|---|
| **Catálogo** | Conteúdo dos livros | Ninguém em jogo | Katana, Transcender, Cicatrização |
| **Construção** | Escolhas do personagem | Ao criar e ao subir de NEX | "No NEX 15% peguei Golpe Pesado" |
| **Estado** | Como ele está agora | O tempo todo, na sessão | 12 de 35 PV, abalado, 3 PE gastos no turno |

Conteúdo caseiro entra nas mesmas tabelas do catálogo.

## 3. Catálogo

### 3.1 Listas fechadas

| Tipo | Valores |
|---|---|
| Atributo | AGI, FOR, INT, PRE, VIG |
| Elemento | Conhecimento, Energia, Morte, Sangue, Medo |
| Treino | leigo +0, treinado +5, veterano +10, expert +15 |
| Classe | Combatente, Especialista, Ocultista, Mundano (LB 171), Sobrevivente (SaH 30) |
| Patente | Recruta, Operador, Agente especial, Oficial de operações, Agente de elite |
| Categoria de item | 0, I, II, III, IV (pode passar de IV no cálculo, se algo reduzir de volta) |
| Alcance | pessoal, toque, curto 9 m, médio 18 m, longo 36 m, extremo 90 m, ilimitado |
| Ação | livre, movimento, padrão, completa, reação |
| Tipo de dano | corte, impacto, perfuração, balístico, fogo, frio, eletricidade, químico, veneno, mental, e os elementos |
| Duração | instantânea, cena, sustentada, definida, permanente |
| Família de condição | medo, mental, paralisia, fadiga, sentidos, nenhuma |

**Quem oprime quem:** Sangue → Conhecimento → Energia → Morte → Sangue. Medo é neutro (LB 118).

### 3.2 Tamanho do catálogo

| Conteúdo | LB | SaH | Campos próprios |
|---|---:|---:|---|
| Origens | 26 | 20 | 2 perícias, 1 poder |
| Trilhas | 15 | 12 (3 por classe, incluindo sobrevivente) | classe, pré-requisito, 4 habilidades (sobrevivente: 2) |
| Poderes de combatente | 19 | 11 | pré-requisitos, repetível? |
| Poderes de especialista | 15 | 11 | idem |
| Poderes de ocultista | 16 | 9 | idem |
| Poderes gerais | 0 | 34, e mais 4 de classe que viraram gerais | idem; valem para qualquer classe |
| Poderes paranormais | 22 | 8 | elemento, pré-requisito, texto de Afinidade |
| Rituais | 82 | 16 | ver 3.4 |
| Armas | 35 | 11 | ver 3.3 |
| Perícias | 28 | 0 | atributo, só treinada?, carga?, kit? |
| Itens amaldiçoados únicos | 28 | 19 | elemento, categoria, espaços |

Transcender e Treinamento em Perícia aparecem nas três classes e estão contados em cada uma.

**Pré-requisito** é uma lista de condições que valem juntas, algumas com alternativas ("Luta ou Pontaria"): atributo mínimo, treino mínimo em perícia, NEX ou nível mínimo, outro poder, ou N poderes de um elemento ("Morte 2").

### 3.3 Itens

Todo item tem `nome`, `tipo`, `categoria`, `espaços` (aceita 0,5) e `modo de uso` (empunhado, vestido, guardado, consumido). Cada tipo acrescenta:

| Tipo | Campos extras |
|---|---|
| Arma | proficiência (simples, tática, pesada), empunhadura (leve, uma mão, duas mãos), subtipo (corpo a corpo, arremesso, disparo, fogo), dano, dano com duas mãos, margem, multiplicador, alcance, tipo de dano, marcas (ágil, automática), munição, capacidade |
| Munição | duração em cenas, ou 20 ataques por pacote se a contagem estiver ligada |
| Proteção | Defesa, resistências, penalidade, proficiência (leve, pesada; escudo conta como pesada) |
| Acessório | perícia, bônus (+2 ou +5), é kit? |
| Explosivo | área, dano, atributo da DT, perícia de resistência |
| Operacional, medicamento, paranormal | texto e efeitos |
| Amaldiçoado | elemento e efeitos próprios |

O crítico impresso mistura duas coisas. `19` quer dizer margem 19 e x2, `x3` quer dizer margem 20 e x3, e `19/x3` traz os dois. Guarde **margem** e **multiplicador** em campos separados.

**Modificações e maldições** mudam o item, não o personagem:

- Cada modificação soma I à categoria. Duas iguais não acumulam.
- A primeira maldição soma II e as seguintes somam I. Elementos opostos não convivem no mesmo item (LB 144).
- Várias alteram os campos do próprio item: espaços, margem, dado de dano, alcance.

Exemplo do livro: katana (I) com certeira e perigosa é categoria III (LB 60).

### 3.4 Rituais

Campos: `nome`, `elementos` (um ritual pode existir em vários), `círculo`, `execução`, `alcance`, `alvo | área | efeito`, `duração`, `resistência` (perícia e resultado: anula, parcial, reduz à metade, desacredita), `texto`, e as formas **discente** e **verdadeira**.

Cada forma tem custo extra, o que muda e o requisito (círculo mínimo ou afinidade). O que a forma não menciona continua igual ao básico (LB 121).

| Círculo | 1º | 2º | 3º | 4º |
|---|---:|---:|---:|---:|
| Custo em PE | 1 | 3 | 6 | 10 |
| NEX do ocultista | 5% | 25% | 55% | 85% |

Alguns rituais exigem uma escolha **ao aprender**, como o elemento de Amaldiçoar Arma. Ela fica no ritual conhecido, não no catálogo.

## 4. Personagem

### 4.1 O que se guarda

As fichas já estão no banco, com rituais e ainda sem itens e condições. Veja [ficha.md](ficha.md).

```text
Personagem
  nome, jogador, aparência, personalidade, histórico, objetivo
  atributosIniciais        { AGI, FOR, INT, PRE, VIG }
  origem                   + escolhas da origem (perícias, perícia do poder, ritual…)
  classe, trilha
  faixaEtaria, desvantagens       só com a regra de idade
  nex, nivel, prestigio
  escolhas[]               uma entrada por ganho de NEX (4.2)
  rituais[]                ritual, como aprendeu, escolhas próprias
  itens[]                  item base, modificações, maldições, quantidade, onde está, requisitado em
  ajustesManuais[]         efeito livre com motivo, para decisão do mestre
  estado                   (seção 6)
```

`ajustesManuais` é obrigatório. O livro manda o mestre decidir em dezenas de pontos, e sem uma saída manual a ficha trava o jogo.

### 4.2 Escolhas por NEX

São 20 degraus: 5%, 10%, … 95%, 99%. Aqui, `degrau` é um número de 1 a 20, com 99% = 20.

| NEX | Ganho comum às três classes |
|---|---|
| 5% | classe, perícias, habilidade inicial |
| 10, 40, 65, 99% | habilidade de trilha (a trilha é escolhida no 10%) |
| 15, 30, 45, 60, 75, 90% | poder de classe |
| 20, 50, 80, 95% | +1 em um atributo, até 5 |
| 35, 70% | grau de treinamento |
| 50% | versatilidade e escolha do elemento de afinidade |

| Só da classe | 5% | 25% | 40% | 55% | 75% | 85% |
|---|---|---|---|---|---|---|
| Combatente: Ataque Especial | 2 PE, +5 | 3 PE, +10 | | 4 PE, +15 | | 5 PE, +20 |
| Especialista: Perito | 2 PE, 1d6 | 3 PE, 1d8 | | 4 PE, 1d10 | | 5 PE, 1d12 |
| Especialista: Engenhosidade | | | veterano | | expert | |
| Ocultista: círculo | 1º | 2º | | 3º | | 4º |

O ocultista começa com 3 rituais de 1º círculo e aprende mais 1 a cada degrau, fora do limite de rituais.

Cada entrada guarda o que foi escolhido e as escolhas internas. Exemplo: `NEX 30%: Transcender → Resistir a Elemento (Morte)`. É isso que permite aplicar "sem Sanidade neste NEX" no lugar certo.

### 4.3 Bases por classe

Estas bases, a progressão e as trilhas já estão no banco. Veja [revisao-classes.md](revisao-classes.md).

| | PV início | PV por degrau | PE início | PE por degrau | SAN início | SAN por degrau |
|---|---|---|---|---|---|---|
| Combatente | 20 + VIG | 4 + VIG | 2 + PRE | 2 + PRE | 12 | 3 |
| Especialista | 16 + VIG | 3 + VIG | 3 + PRE | 3 + PRE | 16 | 4 |
| Ocultista | 12 + VIG | 2 + VIG | 4 + PRE | 4 + PRE | 20 | 5 |
| Mundano (NEX 0%) | 8 + VIG | – | 1 + PRE | – | 8 | – |
| Sobrevivente (estágios 1 a 5) | 8 + VIG | 2 | 2 + PRE | 1 | 8 | 2 |

| | Perícias ao criar | Grau de treinamento | Proficiências |
|---|---|---|---|
| Combatente | (Luta ou Pontaria) + (Fortitude ou Reflexos) + 1 + INT | 2 + INT | simples, táticas, proteção leve |
| Especialista | 7 + INT | 5 + INT | simples, proteção leve |
| Ocultista | Ocultismo + Vontade + 3 + INT | 3 + INT | simples |
| Mundano, Sobrevivente | 1 + INT | – | simples |

**Criação:** todos os atributos começam em 1, com 4 pontos para distribuir e máximo 3. Baixar um atributo para 0 rende mais 1 ponto. Mundano e Sobrevivente têm 3 pontos.

### 4.4 O que se calcula

| Valor | Fórmula padrão | O que costuma mudar |
|---|---|---|
| PV máx. | início + VIG + (degrau − 1) × (por degrau + VIG) | Calejado, Sangue de Ferro, Vitalidade Reforçada, perdas permanentes |
| PE máx. | início + atrib + (degrau − 1) × (por degrau + atrib) | Potencial Aprimorado, Dedicação, **troca de atributo** |
| SAN máx. | início + por degrau × (degraus ganhos **sem** Transcender) | Cicatrizes Psicológicas, Cultista Arrependido (metade no início), perdas permanentes |
| Limite de PE por turno | degrau | Dedicação, Encarar a Morte, Presença Poderosa |
| DT de habilidade | 10 + degrau + atributo | bônus no limite de PE **não** entram na DT |
| DT de ritual | a mesma, com PRE | Especialista em Elemento |
| Bônus de perícia | treino + outros | efeitos |
| Dados de perícia | atributo da perícia ± O | efeitos, condições |
| Defesa | 10 + AGI + equipamento + outros | condições, reações |
| Bloqueio | RD = bônus de Fortitude (exige treino) | braçadeira reforçada, faca tática |
| Esquiva | Defesa + bônus de Reflexos (exige treino) | bastão policial, Campo Protetor |
| Carga | 5 × FOR (2 se FOR 0); teto absoluto é o dobro | mochila militar, Inventário Organizado |
| Deslocamento | 9 m | sobrecarga −3 m, lento, poderes |
| Limite de rituais por poder | INT | – |
| Limite de itens e crédito | tabela de patente | Magnata |

| Patente | Prestígio | Crédito | I | II | III | IV |
|---|---:|---|---:|---:|---:|---:|
| Recruta | 0 | baixo | 2 | – | – | – |
| Operador | 20 | médio | 3 | 1 | – | – |
| Agente especial | 50 | médio | 3 | 2 | 1 | – |
| Oficial de operações | 100 | alto | 3 | 3 | 2 | 1 |
| Agente de elite | 200 | ilimitado | 3 | 3 | 3 | 2 |

Itens de categoria 0 não têm limite, só o de carga.

**A ordem do cálculo importa:**
`atributos → atributos com efeito → máximos → perícias → defesa e ataques → validações`.

Um efeito nunca deve ler um valor que vem depois dele nessa ordem, senão o cálculo entra em ciclo.

## 5. Motor de efeitos

### 5.1 Formato

```text
Efeito
  alvo         o que muda        pv.max, defesa, pericia.Furtividade, arma.margem…
  operacao     como muda         somar | somarDados | definir | trocarAtributo | multiplicar
                                 | conceder | remover | proibir
  valor        número ou fórmula 2, "INT", "1 por degrau", "1d6"
  condicao     quando vale       sempre | machucado | empunhando | cena = furtividade | alvo é criatura…
  duracao      até quando        permanente | ação | turno | rodada | cena | dia | interlúdio | missão
  ativacao     passivo, ou custo { pe, san, pv, ação, usos por cena/dia/missão }
  acumulo      grupo de acúmulo (5.3)
  fonte        de onde veio
```

No banco, para os poderes, isso virou estas tabelas, todas descritas em [tabelas.md](tabelas.md):

| Tabela | Guarda |
|---|---|
| `requisito_atributos`, `requisito_pericias`, `requisito_poderes` | os pré-requisitos, que valem todos juntos |
| `poder_usos` | o que o jogador ativa: custo, ação, duração e limite |
| `poder_efeitos` | o que muda na ficha; sem uso, vale sempre |
| `alvos` | os valores da ficha que um efeito pode mudar, com a etapa do cálculo (4.4) |
| `tipos_de_ser` | contra quem ou sobre quem o efeito vale: ser, pessoa, animal, criatura paranormal, objeto |

O custo fica no uso, e não no efeito, porque um uso pode ter vários efeitos e um poder pode ter vários usos.
`condicao` é verificada pelo sistema sozinho. `situacao` é marcada pelo jogador, e nunca é somada sem isso.

### 5.2 Prova com regras reais

Escolhi de propósito os casos que costumam quebrar modelos simples.

| Regra | Como fica |
|---|---|
| Calejado: +1 PV por 5% de NEX | `somar pv.max "1 por degrau"` |
| Racionalidade Inflexível: INT no PE e em Vontade | `trocarAtributo pe → INT` e `trocarAtributo pericia.Vontade → INT` |
| Abalado: −O em testes | `somarDados teste.todos −1`, dura a cena |
| Perigosa: +2 na margem | `somar arma.margem 2`, só naquela arma |
| Sangue Fervente: +1 AGI ou FOR se machucado | `somar atributo +1`, condição `machucado`, com escolha na ativação |
| Carisma (maldição): +1 PRE, sem PE extra | `somar atributo.PRE 1` com a marca `não gera recurso` |
| Vitalidade (maldição): +15 PV | `somar pv.max 15`, só depois de um dia de uso |
| Encarar a Morte: limite de PE +1 | `somar limitePE 1`, condição `cena de ação`, sem afetar DT |
| Mochileiro: +5 espaços e mais uma vestimenta | `somar carga 5` e `somar limite.vestimentas 1` |
| Morte, trilha Monstruoso 10%: soma FOR no PV | `somar pv.max "FOR"`, condição `ritual do dia feito` |
| Flashback: poder de outra origem | `conceder poder`, e o poder traz seus próprios efeitos |

Esse último caso exige que efeitos possam conceder outros efeitos. O mesmo vale para Versatilidade, Expansão de Conhecimento, Especialista Diletante e Multifacetado.

### 5.3 O que acumula

| Grupo | Regra | Página |
|---|---|---|
| Bônus de itens | não acumulam entre si: vale o maior | LB 63 |
| Escudo e proteção | exceção: acumulam | LB 62 |
| Bônus de itens amaldiçoados | não acumulam entre si, mas somam com modificações | LB 145 |
| Modificações iguais no mesmo item | não acumulam | LB 60 |
| Reduções de custo em PE | não acumulam, e o mínimo é 1 PE | LB 78 |
| Ritual Predileto | exceção: acumula com outras reduções | LB, poderes de ocultista |
| Vestimentas com bônus | no máximo 2 ativas | LB 63 |
| Condição igual de novo | vira a versão pior, quando existe (6.3) | LB 310 |
| Envenenado com dano por rodada | sempre acumula | LB 311 |
| O resto | soma | – |

A ficha deve mostrar **a conta**: "Furtividade 3O + 12 = treinado 5, Pé de Morto 5, Sorrateiro 2", e também o bônus que ficou de fora e por quê. Sem isso, ninguém confia no número.

## 6. Estado em jogo

### 6.1 Recursos

| Recurso | Ao chegar a 0 | Detalhes |
|---|---|---|
| PV | inconsciente e morrendo | não fica negativo; `perda de vida` ignora RD |
| Dano não letal | derruba, mas não deixa morrendo | é contado à parte e curado primeiro |
| PE | não usa habilidade | há também um contador **por turno** contra o limite |
| SAN | enlouquecendo | tem perda temporária e perda permanente |
| PD | conforme a regra opcional | substitui PE e SAN |
| Pontos temporários | – | gastos primeiro, somem no fim da cena |

Mesmo com limite 1, o personagem sempre pode usar uma habilidade no custo mínimo por turno (LB 23).

**Cuidado com o nome:** `PP` é ponto de prestígio no jogo todo, mas também é ponto de possessão na trilha Possuído (SaH 28). No código, use nomes por extenso.

Outros contadores: usos por cena, dia, missão e sessão; munição; bônus guardados de interlúdio (exercitar-se até VIG, ler até INT); cargas de item; turnos morrendo e enlouquecendo; vezes que foi estabilizado ou acalmado na cena.

### 6.2 Limiares de vida e mente

```text
PV  > metade          normal
    ≤ metade          machucado
    = 0               inconsciente + morrendo → inicia 3 turnos assim na cena → morre
SAN ≥ metade          normal
    < metade          perturbado (na 1ª vez na cena: efeito de insanidade)
    = 0               enlouquecendo → inicia 3 turnos assim na cena → vira NPC
```

- Machucado é "metade **ou menos**" e perturbado é "**menos** da metade". A diferença é do livro (LB 88).
- **Curar 1 PV acorda, mas não tira morrendo.** Para isso é preciso Medicina ou um efeito específico.
- Curar 1 SAN tira enlouquecendo.
- **Dano massivo:** perder de uma vez metade do PV total ou mais, sem cair a 0, pede Fortitude DT 15 + 2 por 10 de dano.

### 6.3 Condições

Uma condição é um pacote de efeitos que pode **incluir** outras e **piorar** quando repetida.

| Condição | Inclui | Se repetir, vira |
|---|---|---|
| fraco | – | debilitado |
| debilitado | – | inconsciente |
| fatigado | fraco, vulnerável | exausto |
| exausto | debilitado, lento, vulnerável | inconsciente |
| abalado | – | apavorado |
| frustrado | – | esmorecido |
| agarrado | desprevenido, imóvel | – |
| atordoado | desprevenido | – |
| cego | desprevenido, lento | – |
| enredado | lento, vulnerável | – |
| surpreendido | desprevenido | – |
| paralisado | imóvel, indefeso | – |
| inconsciente | indefeso | – |
| petrificado | inconsciente (e RD 10) | – |
| indefeso | desprevenido (mas −10 de Defesa, no lugar de −5) | – |

Por isso, cada condição ativa guarda **de onde veio**. Se "vulnerável" veio de "fatigado" e de um ritual, tirar o cansaço não pode tirar o efeito do ritual. Por padrão, condições acabam no fim da cena (LB 311).

### 6.4 Relógio do jogo

`ação → turno → rodada → cena → interlúdio → dia → missão → folga`, e **sessão** corre por fora, no tempo real.

| Ao encerrar | O sistema faz |
|---|---|
| Turno | zera o PE gasto no turno |
| Início do turno | cobra sustentação (1 PE), sangrando, em chamas; conta morrendo e enlouquecendo |
| Rodada | devolve a reação defensiva e os usos por rodada |
| Cena | encerra condições, pontos temporários e efeitos de cena; zera usos por cena; gasta munição |
| Interlúdio | oferece 2 ações por personagem e aplica a recuperação |
| Missão | devolve itens, aplica prestígio, NEX e patente nova |

Esse é o melhor ponto para automatizar: **um botão "encerrar cena" evita quase toda a contabilidade esquecida.**

## 7. Interações

### 7.1 Teste

1. Dados = atributo ± O. Bônus = treino + outros.
2. Exige treino? Falta kit (−5)? Sofre penalidade de carga?
3. O jogador decide os gastos **antes** de rolar: bônus e dados extras (LB 78).
4. Rola e fica com o maior d20. Com 0 dados ou menos, veja a ambiguidade nº 1.
5. Rerrolagens acontecem antes de o mestre declarar o resultado.
6. 20 natural no dado escolhido é sucesso automático.

### 7.2 Ataque e dano

1. Teste de Luta ou Pontaria contra a Defesa do alvo. Arma ágil pode usar AGI. Sem proficiência, −OO.
2. Somam-se modificações, poderes, condições e situação (flanco, cobertura, alcance, rajada).
3. O alvo escolhe bloqueio ou esquiva **antes** da rolagem; contra-ataque vem depois de um erro. É uma reação dessas por rodada.
4. É crítico quando o dado natural atinge a margem. **Só os dados da arma multiplicam**, e os bônus fixos e dados extras não (LB 54).
5. FOR soma ao dano corpo a corpo e de arremesso, e em casos especiais (arco composto, estilingue).
6. No alvo: metade por resistência → RD → temporários → PV → limiares → dano massivo.

### 7.3 Conjurar ritual

1. Escolhe a forma e confere requisito, limite de PE, mão livre e componente. Afinidade dispensa componente.
2. Custo = círculo + forma + adicionais − redução, com mínimo de 1.
3. Situação ruim pede Vontade DT 15 + custo, e terrível pede DT 20 + custo. Proteção leve já conta como ruim, e pesada como terrível. Se falhar, perde os PE.
4. **Custo do paranormal:** Ocultismo DT 20 + custo. Falhar custa SAN igual ao custo. Falhar por 5 ou mais também tira 1 SAN permanente.
5. Ritual de Medo não faz esse teste: sempre perde SAN igual ao custo, e mais 1, 2 ou 3 permanentes (básico, discente, verdadeiro).
6. Se for sustentado, entra na lista de ativos, com limite de um.

### 7.4 Interlúdio

Duas ações por personagem. Dormir recupera PV e PE, e relaxar recupera SAN. A base é o limite de PE, multiplicada pelo descanso: precário ½, normal 1, confortável 2, luxuoso 3. As demais são alimentar-se, exercitar-se, ler, manutenção e revisar caso. O SaH acrescenta fabricar item, estudar ritual, estudar fraquezas e cuidar de interesses.

### 7.5 Missão

1. Antes: requisita itens até o limite da patente e da carga.
2. Durante: cenas e interlúdios.
3. Depois: prestígio (caso +10, pista +2, inocente −2, colega −5), NEX +5% se teve sucesso, e patente nova **a partir da próxima missão** (pode subir ou descer).
4. Entre missões (SaH 94): uma folga para cuidar de um interesse, que pode render bônus ou problema na missão seguinte.

### 7.6 Subir de NEX

O assistente mostra só o que aquele degrau dá, filtra por pré-requisito, recalcula e apresenta antes/depois. Efeitos retroativos (VIG, PRE) saem sozinhos, porque o cálculo parte do histórico.

### 7.7 Cenas novas do SaH

| Cena | Estado que precisa de controle |
|---|---|
| Investigação | urgência em rodadas, eventos 2d6, buscas repetidas |
| Perseguição | sucessos e falhas por personagem (3 antes de 3), usos de esforço extra |
| Furtividade | visibilidade por personagem; 3 ou mais expõe |
| Medo | efeitos 2d10, com +1 por repetição; "se entregar" uma vez por sessão |

São úteis, mas ficam fora da ficha em si. Cabem em uma tela do mestre, mais tarde.

## 8. Regras opcionais da mesa

| Regra | Onde | O que muda no sistema |
|---|---|---|
| NEX 0% | LB 171 | classe Mundano antes do 5% |
| Idade variada | LB 172 | limites de atributo, NEX inicial, desvantagens |
| Contagem de munição | LB 174 | 20 ataques por pacote, capacidade, rajada gasta 10 e dá +2 dados |
| Lesões | LB 174 | perda permanente de atributo |
| Inspiração resoluta | LB 174 | bônus da morte para um aliado |
| Loucura não letal | LB 175 | quem fica insano continua com o jogador, mas com um efeito severo e permanente |
| **NEX & Experiência** | SaH 98 | nível assume o papel do NEX; o NEX começa em 0% e cresce por exposição; Transcender deixa de ser poder de classe e não afeta SAN; alterações em 25, 35, 50, 60, 75 e 90% |
| **Sem Sanidade** | SaH 104 | PE e SAN viram PD, e muda o que gasta, o que recupera e o dano mental |
| Ferimentos debilitantes | SaH 105 | substitui cair a 0 PV por dano massivo |
| Sem mapa | SaH 106 | só exibição de distâncias |
| **Evolução por patentes** | SaH 108 | 5 degraus no lugar de 20; tabelas próprias; atributo até 4; limite de PD 1, 3, 6, 10, 15 |
| Limites da compreensão | SaH 113 | menos rituais automáticos, ou só por estudo em campo |
| Conjuração complexa | SaH 114 | 3 rodadas, etapas, altera 5 poderes |
| Rituais desconhecidos | SaH 117 | qualquer um tenta, com desastre 1d8 |
| Combate narrativo | SaH 119 | iniciativa e dano fixos, coreografia |
| Limite de vestidos | SaH 43 | 4 itens vestidos no total |
| Duração de bateria | SaH 39 | dado que diminui a cada cena |

As três em negrito são as que mudam a estrutura. Tabelas de PD por degrau:

| | NEX padrão (SaH 104) | Patentes: PV | Patentes: PD |
|---|---|---|---|
| Combatente | 6 + PRE, depois 3 + PRE | 20 + VIG, depois 10 + VIG | 8 + PRE, depois 4 + PRE |
| Especialista | 8 + PRE, depois 4 + PRE | 16 + VIG, depois 8 + VIG | 12 + PRE, depois 6 + PRE |
| Ocultista | 10 + PRE, depois 5 + PRE | 12 + VIG, depois 6 + VIG | 16 + PRE, depois 8 + PRE |
| Sobrevivente | 4 + PRE, depois 2 por estágio | – | – |

A trilha **Monstruoso** usa a progressão de NEX mesmo com a regra desligada (SaH 17). Então essa tabela não pode existir só dentro da opção da mesa.

## 9. Quanto automatizar

| Nível | O sistema faz | Exemplos |
|---|---|---|
| **Automático** | aplica sozinho | PV, Defesa, perícias, carga, categoria, DT, condições, limiares |
| **Assistido** | cobra custo e uso, aplica quando o jogador liga | Ataque Especial, rituais com bônus, Sangue Fervente |
| **Lembrete** | mostra texto, custo e usos | Nerd, Leitura Fria, Contatos Oportunos |

Cada poder do catálogo leva uma dessas marcas. Assim dá para lançar com **todo** o conteúdo em "lembrete" e ir promovendo os mais usados, sem esperar os mais de 400 registros ficarem programados.

## 10. Onde os livros são ambíguos ou se contradizem

São pontos em que o sistema precisa escolher. A última coluna é só a minha sugestão; quem decide é a mesa.

| # | Ponto | Leituras | Sugestão |
|---:|---|---|---|
| 1 | Menos de 1 dado no teste | LB 11 troca a penalidade por bônus: atributo 2 com −OO rola 4 e fica com o pior. SaH 81 soma 1 dado por ponto negativo: total 0 rola 2. Com atributo 1 as duas dão o mesmo | SaH: um caminho só, e vale para atributo negativo |
| 2 | Atirar até o dobro do alcance | −O (LB 55) ou −5 (LB 85) | −O |
| 3 | Morrendo e enlouquecendo | DT 20 fixa (LB 88) ou +5 por vez na cena (LB 310) | +5 por vez |
| 4 | Atacar caído | −OO em qualquer ataque (LB 89) ou só corpo a corpo (LB 310) | só corpo a corpo |
| 5 | Dedicação, "cada NEX ímpar" | 99% é ímpar no número, mas é o 20º degrau | perguntar à mesa |
| 6 | Arredondamento | não encontrei regra geral, só casos isolados | para baixo |
| 7 | Dormir com bônus no limite de PE | a recuperação usa o limite com ou sem os bônus? | sem os bônus |
| 8 | Reações na conjuração complexa | só rituais de reação (SaH 117), mas Conjuração Marcial aceita até ação padrão | tratar como exceção do poder |
| 9 | Perícias do ocultista | Ocultismo **e** Vontade (LB 33), **ou** na variante por patentes (SaH 112) | seguir cada tabela |
| 10 | Milagre Ionizante | impresso como Energia 3; os outros elementos ganharam um ritual de cada círculo, e Energia ficou sem o de 4º | seguir o impresso, com possível errata |
| 11 | Perder prestígio abaixo do mínimo | rebaixa a patente (LB 51) ou não rebaixa, na variante por patentes (SaH 109) | seguir cada regra |
| 12 | Nomes trocados | "Tablet" na tabela e "Tábula" no texto do Saber Custoso | usar o do texto |

Cada decisão dessas deve virar uma opção em "regras da mesa", com a sugestão como padrão.

## 11. Casos de teste que os próprios livros dão

Servem para provar que o cálculo está certo.

| Situação | Resultado | Página |
|---|---|---|
| Combatente NEX 99%, VIG 3 | 156 PV | SaH 108 |
| Combatente agente de elite (patentes), VIG 3 | 75 PV | SaH 108 |
| Ocultista PRE 3, NEX 5% | DT de ritual 14 | LB 121 |
| Ocultista PRE 5, NEX 99% | DT de ritual 35 | LB 121 |
| Combatente VIG 3, NEX 50% | DT de Cai Dentro 23 | LB 78 |
| Potencial Aprimorado no NEX 30% | +6 PE | LB 115 |
| Sangue de Ferro no NEX 50% | +20 PV | LB 116 |
| Dormir, descanso normal, NEX 35% | 7 PV e 7 PE | LB 93 |
| FOR 2 | 10 espaços, até 20 sobrecarregado | LB 53 |
| Katana certeira e perigosa | categoria III | LB 60 |
| Arma Atroz discente | 4 PE, possível no NEX 25% | LB 121 |
| Arma Atroz verdadeira | 6 PE, não cabe no NEX 25% | LB 121 |
| Agente especial (patentes) com Calejado | +6 PV | SaH 109 |
| Iniciativa fixa 3O + 10 | 19 | SaH 119 |
| Dano fixo 2d10 + 25 | 35 | SaH 120 |

## 12. O que ainda falta

- **Catálogo:** os dados ainda não foram extraídos para um formato de máquina. No texto do PDF, várias tabelas saem com as linhas embaralhadas. Armas, patentes, proteções, equipamento geral e progressão das classes foram lidas na imagem da página, e é assim que devem ser digitadas.
- **CRIS:** não analisei o site. O que ele faz mal precisa vir de você.
- **Fora do recorte:** criaturas (LB cap. 7), condução de missão e ambientação. Só importam se houver tela de mestre.
- **Direitos:** os textos dos livros são da Jambô. Para uso próprio não muda nada, mas se o site for público, o catálogo deve trazer resumos, não o texto integral.
