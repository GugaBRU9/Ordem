# Tabelas do banco

Banco: `dados/ordem.db`, SQLite. Esta página descreve cada tabela: colunas, valores aceitos, regras e ligações.

**Para ler as tabelas de colunas:**

- **Tipo:** `INTEGER` é número inteiro e `TEXT` é texto. O banco recusa texto em coluna de número e o contrário.
- **Vazio:** "não" quer dizer que a coluna é obrigatória.
- **Padrão:** o valor usado quando a linha entra sem essa coluna.
- **Sim/não** é guardado como 1 ou 0.

**Valem para todas as tabelas:**

- **IDs:** um ID nunca muda nem é reaproveitado, porque as fichas vão apontar para ele.
- **Ligações:** só valem em conexões abertas com `conectar()`, de [banco.py](../banco.py). Sem isso, o SQLite ignora as ligações.
- **Cadastro:** os scripts de cadastro só inserem o que falta. Nada que você editar direto no banco é sobrescrito.
- **Catálogo e fichas:** `personagens` e as tabelas `personagem_…` são as fichas, e o resto é o catálogo dos livros. Veja [ficha.md](ficha.md) para criar e mudar personagens.
- **Listas fixas:** em uma coluna com lista fixa de valores, o banco recusa qualquer outro. Para acrescentar um valor, é preciso recriar a tabela. `alvos` e `tipos_de_ser` são tabelas, e aceitam linhas novas.

| Tabela | Linhas | Guarda |
|---|---:|---|
| [pericias](#pericias) | 28 | as perícias do Livro Base |
| [niveis](#niveis) | 21 | a conversão entre nível e NEX |
| [classes](#classes) | 5 | PV, PE, SAN, PD e escolhas de cada classe |
| [classe_pericias](#classe_pericias) | 4 | as perícias fixas da classe |
| [classe_proficiencias](#classe_proficiencias) | 10 | os equipamentos que a classe sabe usar |
| [classe_poderes](#classe_poderes) | 76 | os poderes que cada classe pode escolher |
| [classe_ganhos](#classe_ganhos) | 48 | o que a classe dá, e quando |
| [exposicao_ganhos](#exposicao_ganhos) | 15 | o que vem do NEX, e não da classe |
| [trilhas](#trilhas) | 27 | as trilhas de cada classe |
| [poderes](#poderes) | 313 | todos os poderes, de todos os tipos |
| [poder_escolhas](#poder_escolhas) | 35 | o que cada poder pergunta ao jogador |
| [origens](#origens) | 46 | as origens, cada uma com o seu poder |
| [origem_pericias](#origem_pericias) | 89 | as perícias treinadas que cada origem dá |
| [requisito_atributos](#requisito_atributos) | 46 | "Agilidade 3": atributo mínimo para pegar o poder |
| [requisito_pericias](#requisito_pericias) | 19 | "treinado em Luta": grau mínimo em uma perícia |
| [requisito_poderes](#requisito_poderes) | 2 | "Proteção Pesada": outro poder que é preciso ter |
| [poder_usos](#poder_usos) | 177 | o que o jogador ativa: custo, ação, duração e limite |
| [poder_efeitos](#poder_efeitos) | 492 | o que muda na ficha |
| [alvos](#alvos) | 111 | os valores da ficha que um efeito pode mudar |
| [tipos_de_ser](#tipos_de_ser) | 7 | ser, pessoa, animal, criatura paranormal e objeto |
| [rituais](#rituais) | 98 | os rituais dos dois livros |
| [ritual_formas](#ritual_formas) | 252 | as formas básica, discente e verdadeira, completas |
| [ritual_rolagens](#ritual_rolagens) | 100 | os dados de dano, cura e PV temporários |
| [ritual_efeitos](#ritual_efeitos) | 166 | o que o ritual muda na ficha |
| [poder_rituais](#poder_rituais) | 18 | os rituais que um poder dá sozinho |
| [classe_progressao](#classe_progressao) | 72 | visão: a tabela de progressão de cada classe |
| [poder_requisitos_texto](#poder_requisitos_texto) | 77 | visão: o pré-requisito em texto, montado das tabelas |

**Fichas** (começam vazias):

| Tabela | Linhas | Guarda |
|---|---:|---|
| [personagens](#personagens) | 0 | quem é, em que ponto está e os valores atuais |
| [personagem_pericias](#personagem_pericias) | 0 | com que atributo ele rola cada perícia |
| [personagem_treinos](#personagem_treinos) | 0 | cada treino, e de onde veio |
| [personagem_poderes](#personagem_poderes) | 0 | todos os poderes que ele tem |
| [personagem_poder_escolhas](#personagem_poder_escolhas) | 0 | o que foi escolhido em cada poder |
| [personagem_ajustes](#personagem_ajustes) | 0 | buffs do mestre, homebrew e perdas permanentes |
| [personagem_rituais](#personagem_rituais) | 0 | os rituais que ele escolheu ou ganhou |
| [personagem_rituais_ativos](#personagem_rituais_ativos) | 0 | os rituais agindo sobre ele agora |

**Homebrew** (começa vazia): [homebrew_formularios](#homebrew_formularios) guarda o que foi preenchido na tela, para editar depois. O conteúdo em si fica nas tabelas do catálogo, com ID a partir de 10000.

Ligações do catálogo:

```mermaid
erDiagram
    classes ||--o{ trilhas : "tem"
    trilhas ||--o{ poderes : "dá"
    classes ||--o{ classe_pericias : "treina"
    classes ||--o{ classe_proficiencias : "sabe usar"
    classes ||--o{ classe_poderes : "pode escolher"
    classes ||--o{ classe_ganhos : "recebe"
    pericias ||--o{ classe_pericias : "é treinada em"
    alvos ||--o{ classe_proficiencias : "é dada em"
    poderes ||--o{ classe_poderes : "é opção em"
    poderes ||--o{ classe_ganhos : "é dado em"
    poderes ||--o| exposicao_ganhos : "é dado em"
    niveis ||--o{ classe_ganhos : "marca"
    niveis ||--o{ exposicao_ganhos : "marca"
    poderes ||--o| origens : "é dado por"
    origens ||--o{ origem_pericias : "treina"
    pericias ||--o{ origem_pericias : "é treinada em"
    poderes ||--o{ poder_escolhas : "pergunta"
    poderes ||--o{ requisito_atributos : "exige"
    poderes ||--o{ requisito_pericias : "exige"
    poderes ||--o{ requisito_poderes : "exige"
    poderes ||--o{ poder_usos : "tem"
    poderes ||--o{ poder_efeitos : "aplica"
    poder_usos ||--o{ poder_efeitos : "ativa"
    alvos ||--o{ poder_efeitos : "é mudado por"
    tipos_de_ser ||--o{ poder_efeitos : "limita"
    pericias ||--o{ requisito_pericias : "é pedida em"
    pericias ||--o| alvos : "tem um alvo"
    rituais ||--o{ ritual_formas : "tem"
    pericias ||--o{ ritual_formas : "resiste a"
    ritual_formas ||--o{ ritual_rolagens : "rola"
    ritual_formas ||--o{ ritual_efeitos : "aplica"
    alvos ||--o{ ritual_efeitos : "é mudado por"
    poderes ||--o{ poder_rituais : "dá"
    rituais ||--o{ poder_rituais : "é dado por"
```

Ligações das fichas:

```mermaid
erDiagram
    origens ||--o{ personagens : "é de"
    classes ||--o{ personagens : "é de"
    trilhas ||--o{ personagens : "é de"
    personagens ||--o{ personagem_pericias : "rola"
    pericias ||--o{ personagem_pericias : "é rolada em"
    personagem_pericias ||--o{ personagem_treinos : "é treinada em"
    personagens ||--o{ personagem_poderes : "tem"
    poderes ||--o{ personagem_poderes : "é tido em"
    personagem_poderes ||--o| personagem_poderes : "deu"
    personagem_poderes ||--o{ personagem_poder_escolhas : "respondeu"
    poder_escolhas ||--o{ personagem_poder_escolhas : "é respondida em"
    personagens ||--o{ personagem_ajustes : "recebeu"
    alvos ||--o{ personagem_ajustes : "é mudado por"
    personagens ||--o{ personagem_rituais : "conhece"
    rituais ||--o{ personagem_rituais : "é conhecido em"
    personagem_poderes ||--o{ personagem_rituais : "ensinou"
    rituais ||--o{ personagem_poder_escolhas : "é escolhido em"
    personagens ||--o{ personagem_rituais_ativos : "está sob"
    ritual_formas ||--o{ personagem_rituais_ativos : "age em"
```

## pericias

As perícias do Livro Base.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica a perícia; 1 a 28 em ordem alfabética |
| nome | TEXT | não | – | texto único | nome da perícia |
| descricao | TEXT | não | – | texto | resumo do que a perícia faz |
| atributo_padrao | TEXT | não | – | AGI, FOR, INT, PRE, VIG | atributo que a ficha nova recebe; quem manda na rolagem é a ficha |
| somente_treinada | INTEGER | não | – | 0, 1 | só pode ser usada por quem é treinado |
| sofre_carga | INTEGER | não | – | 0, 1 | sofre penalidade por carga |
| usa_kit | INTEGER | não | – | 0, 1 | algum uso exige kit |

**Ligações:** classes, trilhas, origens, requisitos, efeitos e alvos apontam para cá. O banco recusa apagar uma perícia em uso.

## niveis

A conversão entre nível e NEX, para a regra opcional de nível e NEX separados. O nível 0 é quem ainda não tem treinamento, o 1 é NEX 5% e o 20 é NEX 99%.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| nivel | INTEGER | não | – | 0 a 20, único | o nível de experiência |
| nex | INTEGER | não | – | 0 a 99, único | o NEX que vale o mesmo |

**Com a regra ligada**, a ficha guarda os dois números, e cada coisa olha para um deles. Sem a regra, os dois andam juntos.

| Usa o nível | Usa o NEX |
|---|---|
| PV, PE, SAN ou PD | afinidade |
| ganhos da classe e da trilha | poderes paranormais |
| pré-requisitos e efeitos de origem e classe | alterações |

**Ligações:** todo NEX de ganho ou de requisito precisa existir aqui, então NEX 12% é recusado neles. O NEX do personagem é outra coisa: com a regra de nível ele sobe de 1 em 1 e pode ser 12% ou 18%, e vale o último degrau alcançado.

## classes

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica a classe |
| nome | TEXT | não | – | texto único | nome da classe |
| descricao | TEXT | não | – | texto | resumo da classe |
| progride_por | TEXT | não | – | NEX, estágio, não progride | como a classe sobe |
| pv_inicial | INTEGER | não | – | 1 ou mais | PV no começo, + VIG |
| pv_ao_subir | INTEGER | sim | – | 0 ou mais | PV a cada nível ou estágio |
| pe_inicial | INTEGER | não | – | 0 ou mais | PE no começo, + PRE |
| pe_ao_subir | INTEGER | sim | – | 0 ou mais | PE a cada nível ou estágio |
| san_inicial | INTEGER | não | – | 0 ou mais | Sanidade no começo |
| san_ao_subir | INTEGER | sim | – | 0 ou mais | Sanidade a cada nível ou estágio |
| pd_inicial | INTEGER | sim | – | 0 ou mais | PD no começo, + PRE |
| pd_ao_subir | INTEGER | sim | – | 0 ou mais | PD a cada nível ou estágio |
| soma_atributo_ao_subir | INTEGER | não | 0 | 0, 1 | ao subir, soma também VIG nos PV e PRE nos PE ou PD |
| pericias_a_escolher | INTEGER | não | – | 0 ou mais | perícias à escolha no começo, + INT |
| pericias_por_grau | INTEGER | sim | – | 0 ou mais | perícias que sobem de grau em cada Grau de Treinamento, + INT |
| pontos_de_atributo | INTEGER | não | – | 0 ou mais | pontos para distribuir na criação |

**Exemplo:** Combatente em NEX 99% (nível 20) com Vigor 3 tem 20 + 3 + 19 × (4 + 3) = 156 PV.

**PD:** Pontos de Determinação, da regra opcional sem Sanidade. Com ela, a ficha usa PD no lugar de PE **e** de SAN, e os custos em PE são pagos em PD. O livro não dá PD para o Mundano.

**Regras:** quem não progride tem PV, PE e SAN ao subir vazios, e quem progride precisa ter os três.

**Ligações:** apagar uma classe apaga as perícias, proficiências, poderes à escolha e ganhos dela. O banco recusa apagar uma classe que tem trilhas.

## classe_pericias

As perícias fixas da classe. Só Combatente e Ocultista têm.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| classe_id | INTEGER | não | – | ID de `classes` | a classe |
| pericia_id | INTEGER | não | – | ID de `pericias` | a perícia treinada |
| ou_pericia_id | INTEGER | sim | – | ID de `pericias`, diferente da primeira | a outra opção: Luta **ou** Pontaria |

**Regras:** uma classe não pode ter a mesma `pericia_id` duas vezes.

## classe_proficiencias

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| classe_id | INTEGER | não | – | ID de `classes` | a classe |
| alvo_id | INTEGER | não | – | ID de `alvos` | a proficiência, como "Proficiência com armas simples" |

**Armas táticas:** são três linhas (fogo, corpo a corpo e disparo), porque há poderes que dão só uma delas.

**Regras:** não repete a proficiência na mesma classe.

## classe_poderes

Os poderes que aparecem na lista quando a classe pode escolher um. Transcender e Treinamento em Perícia têm três linhas, uma por classe. Os poderes gerais não entram, porque valem para todas.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| classe_id | INTEGER | não | – | ID de `classes` | a classe |
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que ela pode escolher |

**Regras:** não repete o poder na mesma classe.

## classe_ganhos

O que a classe dá, e quando. O que se repete tem uma linha para cada vez: Aumento de Atributo tem quatro, em NEX 20, 50, 80 e 95.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o ganho |
| classe_id | INTEGER | não | – | ID de `classes` | a classe |
| nex | INTEGER | sim | – | um NEX de `niveis` | quando recebe |
| estagio | INTEGER | sim | – | 1 a 5 | o mesmo, para o Sobrevivente |
| ganho | TEXT | não | – | habilidade, escolher poder | recebe uma habilidade, ou escolhe um poder da classe ou geral |
| poder_id | INTEGER | sim | – | ID de `poderes` | a habilidade recebida |

**O que não está aqui:** os poderes de trilha, que guardam o próprio NEX em `poderes`, e a melhora de uma habilidade, que fica nos usos e efeitos dela. A visão [classe_progressao](#classe_progressao) junta tudo.

**Regras:** o banco recusa a linha se:

- `nex` e `estagio` estiverem os dois preenchidos, ou os dois vazios;
- `poder_id` faltar em uma habilidade, ou aparecer em "escolher poder";
- a classe já receber a mesma habilidade, ou já tiver uma escolha de poder, no mesmo momento.

## exposicao_ganhos

O que vem do NEX, seja qual for a classe.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o ganho |
| nex | INTEGER | não | – | um NEX de `niveis` | quando acontece |
| ganho | TEXT | não | – | escolher elemento, alteração | o que acontece |
| poder_id | INTEGER | sim | – | ID de `poderes`, sem repetir | a alteração recebida |

- **Escolher elemento:** uma linha só, em NEX 50. Vale sempre. A afinidade começa no próximo Transcender depois da escolha.
- **Alteração:** 14 linhas. Só valem com nível e NEX separados, ou para uma trilha com `sofre_alteracoes`. As que têm `elemento` valem só para a afinidade correspondente.

**Regras:** `poder_id` é obrigatório em alteração e proibido em escolher elemento.

## trilhas

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica a trilha |
| nome | TEXT | não | – | texto único | nome da trilha |
| descricao | TEXT | não | – | texto | resumo da trilha |
| classe_id | INTEGER | sim | – | ID de `classes` | a classe que pode escolher a trilha; vazia, qualquer uma que avance por NEX (só homebrew) |
| pericia_exigida_id | INTEGER | sim | – | ID de `pericias` | a perícia em que é preciso ser treinado para escolher |
| profissao_exigida | TEXT | sim | – | texto, só na perícia Profissão | qual profissão |
| sofre_alteracoes | INTEGER | não | 0 | 0, 1 | sofre as alterações por NEX mesmo sem a regra de nível |
| regra_especial | TEXT | sim | – | texto | regra que o sistema só mostra |

**Quem usa:** Médico de Campo exige Medicina, e Parapsicólogo exige Profissão (psicólogo). Só o Monstruoso tem `sofre_alteracoes`.

**Poderes da trilha:** são os que têm o `trilha_id` dela. A trilha é escolhida quando se ganha o primeiro: NEX 10% ou estágio 2.

**Ligações:** o banco recusa apagar uma trilha que tem poderes.

## poderes

Todos os poderes: gerais, de origem, de classe, habilidades de classe, paranormais, de trilha e alterações.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o poder |
| nome | TEXT | não | – | texto | nome do poder |
| descricao | TEXT | não | – | texto | resumo de todas as regras do poder |
| tipo | TEXT | não | – | geral, origem, classe, habilidade, paranormal, trilha, alteração, extra | de onde o poder vem |
| trilha_id | INTEGER | sim | – | ID de `trilhas` | a trilha que dá o poder |
| elemento | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | o elemento de um poder paranormal ou alteração; vazio se varia ou não tem |
| ganho_no_nex | INTEGER | sim | – | um NEX de `niveis` | NEX em que a trilha dá o poder |
| ganho_no_estagio | INTEGER | sim | – | 1 a 5 | o mesmo, para o sobrevivente |
| nex_minimo | INTEGER | sim | – | um NEX de `niveis` | requisito: NEX mínimo para escolher o poder |
| poderes_do_elemento_minimo | INTEGER | sim | – | 1 ou mais | requisito: quantos outros poderes do mesmo elemento é preciso ter |
| repetivel | INTEGER | não | 0 | 0, 1 | pode ser escolhido mais de uma vez |
| afinidade | TEXT | sim | – | texto | o que muda ao pegar o poder paranormal pela segunda vez |

**Ganho e mínimo:** `ganho_no_nex` diz quando o personagem **recebe** o poder automaticamente: Técnica Letal vem no NEX 10% do Guerreiro. Já `nex_minimo` diz a partir de quando ele **pode escolher** o poder: Proteção Pesada, só a partir de NEX 30%.

**Regras:** o banco recusa a linha se:

- houver outro poder com o mesmo nome no mesmo tipo ou, nos de trilha, na mesma trilha. Habilidades podem repetir, porque Aumento de Atributo é um para os agentes e outro para o Sobrevivente;
- um poder de trilha não tiver `trilha_id` e o momento do ganho, ou um poder de outro tipo tiver algum deles;
- `elemento` estiver preenchido em um poder que não é paranormal nem alteração;
- `ganho_no_nex` e `ganho_no_estagio` estiverem preenchidos juntos;
- `poderes_do_elemento_minimo` estiver preenchido em um poder que não é paranormal ou não tem `elemento`. O elemento é o do próprio poder: em Surto Temporal (Morte), 2 quer dizer dois outros poderes de Morte.

**De onde vem cada poder:** origem em [origens](#origens), classe em [classe_poderes](#classe_poderes), habilidade em [classe_ganhos](#classe_ganhos), trilha em `trilha_id` e alteração em [exposicao_ganhos](#exposicao_ganhos). Geral e paranormal não são ligados a ninguém: qualquer classe pode pegar.

**Ligações:** origens, ganhos, requisitos, usos e efeitos apontam para cá. Apagar um poder apaga junto os requisitos, usos e efeitos dele. O banco recusa apagar um poder que outro exige, ou que uma origem, classe ou exposição dá.

## origens

O que o personagem fazia antes da Ordem. Cada origem dá um poder e duas perícias treinadas.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica a origem |
| nome | TEXT | não | – | texto único | nome da origem |
| descricao | TEXT | não | – | texto | resumo de quem o personagem era |
| poder_id | INTEGER | não | – | ID de `poderes`, um por origem | o poder que a origem dá |
| pericias_a_escolher | INTEGER | não | 0 | 0 a 2 | quantas perícias são escolhidas na criação, além das fixas |
| regra_da_escolha | TEXT | sim | – | texto | quem escolhe e com que limite |

**Escolha:** só duas origens usam. O Amnésico tem 2 perícias "à escolha do mestre". O Profetizado tem Vontade fixa e mais 1 "à sua escolha, relacionada à premonição".

**Regras:** duas origens não podem dar o mesmo poder. `regra_da_escolha` precisa estar preenchida quando há perícia a escolher, e vazia quando não há.

**Ligações:** apagar uma origem apaga as linhas dela em `origem_pericias`. O poder continua no banco.

## origem_pericias

As perícias fixas de cada origem, uma por linha.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| origem_id | INTEGER | não | – | ID de `origens` | a origem |
| pericia_id | INTEGER | não | – | ID de `pericias` | a perícia treinada |
| profissao | TEXT | sim | – | texto, só na perícia Profissão | qual profissão; vazio é a que o jogador definir |

**Profissão:** Chef e Chef do Outro Lado dão "cozinheiro", Inventor Paranormal dá "engenheiro" e Psicólogo dá "psicólogo". Engenheiro, Executivo e Operário deixam em aberto.

**Regras:** uma origem não pode dar a mesma perícia duas vezes.

## poder_escolhas

O que cada poder pede para o jogador escolher ao recebê-lo. Com isso a ficha sabe o que perguntar, e o que ainda falta responder.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que pergunta |
| escolha | TEXT | não | – | perícia 1, perícia 2, atributo, elemento, arma, item, ritual, outra | o que ele pergunta |
| regra | TEXT | sim | – | texto | o limite da escolha, como "exceto Luta e Pontaria" |

**Regras:** um poder não faz a mesma pergunta duas vezes.

**Não entram aqui:** o que se escolhe a cada uso (o atributo de Sangue Fervente), o poder que outro poder dá (vira uma linha em [personagem_poderes](#personagem_poderes)), os rituais que um poder ensina (viram linhas em [personagem_rituais](#personagem_rituais)) e o elemento de Ser Amaldiçoado, que é o mesmo da afinidade e fica em [personagens](#personagens).

| ID | Poder | Pergunta |
|---:|---|---|
| 11 | Foco em Perícia | perícia 1: exceto Luta e Pontaria |
| 17 | Pai de Pet | perícia 1: exceto Luta e Pontaria, com aprovação do mestre<br>perícia 2: exceto Luta e Pontaria, com aprovação do mestre |
| 19 | Parceiro | outra: o tipo do aliado |
| 48 | Ferramenta Favorita | item: exceto armas |
| 55 | Ferramenta de Trabalho | arma: simples ou tática que sirva de ferramenta na sua profissão, a critério do mestre |
| 65 | Companheiro Animal | outra: o tipo do aliado, a partir de NEX 35%<br>perícia 1: com aprovação do mestre |
| 68 | Poder da Amizade | outra: o personagem que é seu melhor amigo |
| 72 | Mutação | perícia 1: originalmente de Força, Agilidade ou Vigor |
| 75 | Invenção Paranormal | ritual: de 1º círculo; pode trocar no início de cada missão |
| 76 | A Culpa é das Estrelas | outra: seu número da sorte, de 1 a 6 |
| 86 | Treinamento em Perícia | perícia 1: veterano só a partir de NEX 35%, e expert a partir de NEX 70%<br>perícia 2: veterano só a partir de NEX 35%, e expert a partir de NEX 70% |
| 115 | Mochila de Utilidades | item: exceto armas |
| 137 | Especialista em Elemento | elemento |
| 138 | Ferramentas Paranormais | item: paranormal |
| 144 | Mestre em Elemento | elemento: o mesmo de Especialista em Elemento |
| 146 | Ritual Predileto | ritual: que você conhece |
| 159 | Perito | perícia 1: em que você é treinado, exceto Luta e Pontaria<br>perícia 2: em que você é treinado, exceto Luta e Pontaria |
| 162 | Aumento de Atributo | atributo: até o máximo de 5 |
| 166 | Aumento de Atributo | atributo: até o máximo de 3 |
| 167 | Cicatrizado | outra: o perigo paranormal que já enfrentou, com o elemento |
| 169 | Resistir a Elemento | elemento |
| 198 | A Favorita | arma |
| 218 | Carteirada | perícia 1: Diplomacia ou Enganação |
| 253 | A Força do Saber | perícia 1: que passa a usar Intelecto |
| 278 | Lâmina Maldita | elemento: de Amaldiçoar Arma |
| 296 | Esperto | perícia 1: em que você ainda não é treinado |
| 297 | Entendido | perícia 1: em que você é treinado, exceto Luta e Pontaria<br>perícia 2: em que você é treinado, exceto Luta e Pontaria |
| 300 | Alteração: NEX 25% | perícia 1: Diplomacia, Enganação ou Intimidação |
| 301 | Alteração: NEX 35% | atributo: exceto Presença<br>perícia 1: Atletismo, Fortitude ou Reflexos |

## Requisitos

Um poder pode ter requisitos em várias tabelas, e **todos precisam valer ao mesmo tempo**. Combater com Duas Armas, por exemplo:

| Tabela | Linha | Quer dizer |
|---|---|---|
| requisito_atributos | poder 6, AGI, valor_minimo 3 | Agilidade 3 ou mais |
| requisito_pericias | poder 6, Luta, ou Pontaria, grau_minimo 1 | treinado em Luta ou em Pontaria |

### requisito_atributos

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que tem o requisito |
| atributo | TEXT | não | – | AGI, FOR, INT, PRE, VIG | qual atributo |
| valor_minimo | INTEGER | não | – | 1 a 5 | o atributo precisa ser **esse valor ou mais** |

**Regras:** um poder não pode pedir o mesmo atributo duas vezes.

### requisito_pericias

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que tem o requisito |
| pericia_id | INTEGER | sim | – | ID de `pericias` | qual perícia; vazio é a perícia que o jogador escolher ao pegar o poder |
| ou_pericia_id | INTEGER | sim | – | ID de `pericias` | outra perícia que também serve |
| grau_minimo | INTEGER | não | – | 1, 2, 3 | 1 treinado, 2 veterano, 3 expert; **esse grau ou mais** |

**Regras:** o banco recusa a linha se:

- o poder pedir a mesma perícia duas vezes, ou tiver mais de uma linha de "perícia escolhida";
- `ou_pericia_id` for igual a `pericia_id`, ou estiver preenchido sem `pericia_id`.

**Perícia escolhida:** só Foco em Perícia usa. Ele exige ser treinado na perícia que vai receber o bônus.

### requisito_poderes

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que tem o requisito |
| poder_exigido_id | INTEGER | não | – | ID de `poderes`, diferente do próprio | o poder que é preciso ter antes |
| mesma_escolha | INTEGER | não | 0 | 0, 1 | o poder exigido precisa ter sido pego com a mesma escolha |

**Mesma escolha:** só Mestre em Elemento usa. Ele exige Especialista em Elemento escolhido com o mesmo elemento.

**Regras:** um poder não pode exigir a si mesmo, nem o mesmo poder duas vezes.

**Ligações das três tabelas:** apagar o poder apaga os requisitos dele. O banco recusa apagar a perícia ou o poder exigido.

## poder_usos

O que o jogador ativa. Cada uso vira um botão na ficha, com custo, ação, duração e limite.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o uso; os efeitos apontam para ele |
| poder_id | INTEGER | não | – | ID de `poderes` | o poder do uso |
| nome | TEXT | não | – | texto | nome do botão; é o nome do poder quando ele tem um uso só |
| custo_pe | INTEGER | sim | – | 0 ou mais | custo em PE; vazio se varia de um jeito que só a descrição explica |
| custo_pe_adicional | INTEGER | sim | – | 1 ou mais | PE a mais, cobrados conforme `custo_adicional_por` |
| custo_adicional_por | TEXT | sim | – | lista abaixo | o que faz o custo subir |
| custo_pe_para_manter | INTEGER | sim | – | 1 ou mais | PE por rodada para manter um uso sustentado |
| custo_pv | INTEGER | não | 0 | 0 ou mais | custo em PV |
| custo_san | INTEGER | não | 0 | 0 ou mais | custo em Sanidade |
| acao | TEXT | sim | – | lista abaixo | ação gasta; vazio se faz parte de outra ação ou teste |
| duracao | TEXT | sim | – | lista abaixo | até quando os efeitos do uso valem |
| uma_vez_por | TEXT | sim | – | turno, rodada, cena, interlúdio, dia, missão, sessão | limite de usos |
| a_partir_do_nex | INTEGER | sim | – | 5 a 99 | o uso só existe a partir desse NEX |
| elemento_da_afinidade | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | o uso só existe se esse for o elemento de afinidade do personagem |

**Valores das listas:**

| Coluna | Valor | Quer dizer |
|---|---|---|
| custo_adicional_por | alvo adicional | cada alvo além do primeiro |
| | categoria do item | cada categoria do item |
| | repetir o efeito | cada vez que o efeito se repete |
| | sucesso acumulado | cada sucesso seguido (Na Trilha Certa) |
| | ataque anterior no turno | cada ataque já feito no turno |
| | uso anterior na cena | cada uso anterior na mesma cena |
| acao | livre, reação, movimento, padrão, completa | as ações do livro |
| | rodada | gasta uma rodada inteira |
| | interlúdio | gasta uma ação de interlúdio |
| duracao | teste | só no teste ou ataque em que foi usado |
| | turno | até o fim do seu turno |
| | rodada | até o início do seu próximo turno |
| | cena, interlúdio, missão | até o fim deles |
| | sustentada | enquanto pagar `custo_pe_para_manter` |
| | permanente | não acaba (Cicatrizado) |

**Exemplo, Estrategista:** `custo_pe` 1, `custo_pe_adicional` 1 e `custo_adicional_por` "alvo adicional": 1 PE para um aliado, 3 PE para três.

**Usos em degraus:** quando o custo sobe com o NEX, cada degrau é um uso. Ataque Especial tem quatro botões: "+5" (2 PE), "+10" (3 PE, a partir do NEX 25%), "+15" (4 PE, a partir do 55%) e "+20" (5 PE, a partir do 85%).

**Regras:** o banco recusa a linha se:

- o poder já tiver um uso com o mesmo nome;
- só um entre `custo_pe_adicional` e `custo_adicional_por` estiver preenchido;
- a duração for sustentada sem `custo_pe_para_manter`, ou tiver esse custo sem ser sustentada.

**Ligações:** apagar o poder apaga os usos, e apagar um uso apaga os efeitos dele.

## poder_efeitos

O que muda um valor da ficha. Cada linha muda um alvo.

**O valor do efeito** é `valor_fixo` (repetido conforme `a_cada`) + `mais_atributo` + `mais_dados`. Cada parte pode ficar vazia.

**Exemplo, Sentido Tático:** quatro linhas, todas com `uso_id` do botão "Sentido Tático" (2 PE), operação somar e `mais_atributo` INT. Os alvos são "Defesa", "Perícia: Fortitude", "Perícia: Reflexos" e "Perícia: Vontade". Os quatro só valem depois de pagar o uso, e o custo é cobrado uma vez.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o efeito |
| poder_id | INTEGER | não | – | ID de `poderes` | o poder do efeito |
| uso_id | INTEGER | sim | – | ID de um uso do mesmo poder | o uso que ativa o efeito; vazio vale sempre |
| alvo_id | INTEGER | não | – | ID de `alvos` | o valor da ficha que muda |
| operacao | TEXT | não | – | lista abaixo | como o valor muda |
| valor_fixo | INTEGER | sim | – | número, pode ser negativo | parte fixa do valor |
| a_cada | TEXT | sim | – | 5% de NEX, 10% de NEX, NEX ímpar | repete o valor fixo a cada… |
| mais_atributo | TEXT | sim | – | AGI, FOR, INT, PRE, VIG, escolhido | soma esse atributo; "escolhido" é o que o jogador escolher ao receber o poder |
| mais_dados | TEXT | sim | – | formato 1d6, 2d10… | soma essa rolagem |
| atributo_no_lugar | TEXT | sim | – | AGI, FOR, INT, PRE, VIG | atributo que pode ser usado no lugar do normal |
| pericia_no_lugar_id | INTEGER | sim | – | ID de `pericias` | perícia que pode ser usada no lugar do alvo |
| afeta | TEXT | não | você | você, aliados, você e aliados, alvo | quem recebe o efeito |
| tipo_de_ser_id | INTEGER | sim | – | ID de `tipos_de_ser` | só vale contra, ou sobre, esse tipo de ser |
| condicao | TEXT | sim | – | lista abaixo | só vale nessa condição, que o sistema verifica sozinho |
| situacao | TEXT | sim | – | texto | só vale nessa situação, que o jogador marca; o sistema nunca soma sozinho |
| a_partir_do_nex | INTEGER | sim | – | 5 a 99 | só vale a partir desse NEX |
| a_partir_do_estagio | INTEGER | sim | – | 1 a 5 | o mesmo, para o sobrevivente |
| elemento_da_afinidade | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | só vale se esse for o elemento de afinidade |
| so_com_afinidade | INTEGER | não | 0 | 0, 1 | só vale depois de pegar o poder pela segunda vez |
| acumula | INTEGER | não | 1 | 0, 1 | 0: entre os efeitos assim no mesmo alvo, só vale o maior |

**operacao:**

| Valor | Faz | Exemplo |
|---|---|---|
| somar | soma o valor ao alvo | Patrulha: Defesa +2 |
| dados_no_teste | d20 a mais (ou a menos) no teste | Foco em Perícia: +1 dado |
| definir | troca o valor; havendo mais de um, fica o de maior NEX | Artista Marcial: dano desarmado 1d6, depois 1d8 |
| multiplicar, dividir | multiplica ou divide o alvo | Duro de Matar: dano recebido ÷ 2 |
| treinar | fica treinado ou, se já for, soma o valor fixo | Acrobático: treinado em Acrobacia, ou +2 |
| grau_minimo | conta como esse grau (1 a 3), se ainda não tiver | Eclético: conta como treinado |
| subir_grau | sobe a perícia um grau | Treinamento em Perícia |
| usar_atributo | o jogador pode usar `atributo_no_lugar` | Valentão: Força em Intimidação |
| usar_pericia | o jogador pode usar `pericia_no_lugar_id` | Revelação do Mal: Religião no lugar de Ocultismo |
| conceder | dá uma proficiência ou outro poder | Armamento Pesado |

**a_cada:** o degrau do NEX vai de 1 (NEX 5%) a 20 (NEX 99%).

| Valor | O valor fixo é multiplicado por | Exemplo |
|---|---|---|
| 5% de NEX | o degrau | Calejado: +1 PV × 20 em NEX 99% |
| 10% de NEX | o degrau ÷ 2, arredondado para baixo | Vontade Inabalável |
| NEX ímpar | o degrau ÷ 2, arredondado para cima | Dedicação |

**afeta e tipo_de_ser:**

- Com `afeta` "alvo", o tipo de ser é quem recebe o efeito. Em Palavras-chave, o alvo é uma pessoa e recupera Sanidade.
- Com `afeta` "você", o tipo de ser é contra quem o seu bônus vale. Em Nos Olhos do Monstro, você recebe +5 contra criatura paranormal.

**condicao:**

| Valor | Vale quando |
|---|---|
| machucado | o personagem está machucado |
| cena_de_acao | é uma cena de ação |
| etapa_ritualistica | a etapa ritualística do Monstruoso foi feita hoje |
| protecao_pesada | está usando proteção pesada |
| desarmado | ataque desarmado |
| arma_corpo_a_corpo, arma_de_fogo, arma_de_disparo, arma_de_balas_longas | ataque com esse tipo de arma |
| arma_escolhida, item_escolhido | é a arma ou o item escolhido ao pegar o poder |
| arma_favorita | é a arma escolhida em A Favorita |
| equipamento_geral | o item é um equipamento geral |
| elemento_escolhido | ritual do elemento escolhido ao pegar o poder |
| ritual_escolhido | o ritual escolhido ao pegar o poder |
| ritual_pessoal | ritual de alcance pessoal que tem você como alvo |
| treinado_na_pericia | o personagem é treinado na perícia do alvo |
| sem_sanidade | a mesa usa PD no lugar de PE e SAN |

**Regras:** o banco recusa a linha se:

- `uso_id` apontar para um uso de outro poder;
- usar atributo sem `atributo_no_lugar`, ou usar perícia sem `pericia_no_lugar_id` (e só essas operações podem ter essas colunas);
- **somar** não tiver nenhum entre valor fixo, atributo e dados;
- **definir** não tiver valor fixo nem dados, ou tiver atributo;
- **dados no teste** não tiver valor fixo nem atributo, ou tiver dados;
- **multiplicar, dividir, treinar e grau mínimo** não tiverem valor fixo de 1 ou mais, ou tiverem atributo ou dados;
- **subir grau, usar atributo, usar perícia e conceder** tiverem valor;
- o grau mínimo passar de 3;
- `a_cada` estiver preenchido sem valor fixo ou fora de somar;
- `a_partir_do_nex` e `a_partir_do_estagio` estiverem preenchidos juntos.

**Ligações:** apagar o poder apaga os efeitos, e apagar um uso apaga os efeitos dele. O banco recusa apagar o alvo, a perícia ou o tipo de ser apontado.

## alvos

Os valores da ficha que um efeito pode mudar. Cada perícia, atributo e resistência tem o seu, então o efeito nunca precisa de um detalhe a mais para dizer qual é. É uma tabela, e não uma lista fixa, para itens, condições e rituais usarem os mesmos IDs.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o alvo |
| codigo | TEXT | não | – | texto único | nome curto para o programa usar |
| nome | TEXT | não | – | texto único | nome para exibir |
| etapa | INTEGER | não | – | 1 a 6 | ordem do cálculo |
| pericia_id | INTEGER | sim | – | ID de `pericias`, um alvo por perícia | a perícia, nos alvos "Perícia: …" |

**Etapa:** a ficha calcula na ordem 1 atributos, 2 máximos e limites, 3 perícias, 4 defesa e resistências, 5 ataque, itens e rituais, 6 valores atuais e cenas. Um efeito nunca deve ler um valor de uma etapa depois da sua, senão o cálculo entra em ciclo.

**Escolhidos:** "Primeira perícia escolhida", "Segunda perícia escolhida", "Atributo escolhido" e "Resistência ao elemento escolhido" são a perícia, o atributo ou o elemento que o jogador escolhe ao pegar o poder. Pai de Pet dá +2 em duas perícias diferentes, por isso há a primeira e a segunda.

| ID | Código | Nome | Etapa | Perícia |
|---:|---|---|---:|---:|
| 1 | atributo_agi | Atributo: Agilidade | 1 | – |
| 2 | atributo_for | Atributo: Força | 1 | – |
| 3 | atributo_int | Atributo: Intelecto | 1 | – |
| 4 | atributo_pre | Atributo: Presença | 1 | – |
| 5 | atributo_vig | Atributo: Vigor | 1 | – |
| 6 | atributo_escolhido | Atributo escolhido | 1 | – |
| 7 | pericia_acrobacia | Perícia: Acrobacia | 3 | 1 |
| 8 | pericia_adestramento | Perícia: Adestramento | 3 | 2 |
| 9 | pericia_artes | Perícia: Artes | 3 | 3 |
| 10 | pericia_atletismo | Perícia: Atletismo | 3 | 4 |
| 11 | pericia_atualidades | Perícia: Atualidades | 3 | 5 |
| 12 | pericia_ciencias | Perícia: Ciências | 3 | 6 |
| 13 | pericia_crime | Perícia: Crime | 3 | 7 |
| 14 | pericia_diplomacia | Perícia: Diplomacia | 3 | 8 |
| 15 | pericia_enganacao | Perícia: Enganação | 3 | 9 |
| 16 | pericia_fortitude | Perícia: Fortitude | 3 | 10 |
| 17 | pericia_furtividade | Perícia: Furtividade | 3 | 11 |
| 18 | pericia_iniciativa | Perícia: Iniciativa | 3 | 12 |
| 19 | pericia_intimidacao | Perícia: Intimidação | 3 | 13 |
| 20 | pericia_intuicao | Perícia: Intuição | 3 | 14 |
| 21 | pericia_investigacao | Perícia: Investigação | 3 | 15 |
| 22 | pericia_luta | Perícia: Luta | 3 | 16 |
| 23 | pericia_medicina | Perícia: Medicina | 3 | 17 |
| 24 | pericia_ocultismo | Perícia: Ocultismo | 3 | 18 |
| 25 | pericia_percepcao | Perícia: Percepção | 3 | 19 |
| 26 | pericia_pilotagem | Perícia: Pilotagem | 3 | 20 |
| 27 | pericia_pontaria | Perícia: Pontaria | 3 | 21 |
| 28 | pericia_profissao | Perícia: Profissão | 3 | 22 |
| 29 | pericia_reflexos | Perícia: Reflexos | 3 | 23 |
| 30 | pericia_religiao | Perícia: Religião | 3 | 24 |
| 31 | pericia_sobrevivencia | Perícia: Sobrevivência | 3 | 25 |
| 32 | pericia_tatica | Perícia: Tática | 3 | 26 |
| 33 | pericia_tecnologia | Perícia: Tecnologia | 3 | 27 |
| 34 | pericia_vontade | Perícia: Vontade | 3 | 28 |
| 35 | pericia_escolhida_1 | Primeira perícia escolhida | 3 | – |
| 36 | pericia_escolhida_2 | Segunda perícia escolhida | 3 | – |
| 37 | pericias_todas | Qualquer teste de perícia | 3 | – |
| 38 | testes_agi | Testes de Agilidade | 3 | – |
| 39 | testes_for | Testes de Força | 3 | – |
| 40 | testes_int | Testes de Intelecto | 3 | – |
| 41 | testes_pre | Testes de Presença | 3 | – |
| 42 | testes_vig | Testes de Vigor | 3 | – |
| 43 | resistencia_todos | Resistência a todo dano | 4 | – |
| 44 | resistencia_paranormal | Resistência: paranormal | 4 | – |
| 45 | resistencia_mental | Resistência: mental | 4 | – |
| 46 | resistencia_corte | Resistência: corte | 4 | – |
| 47 | resistencia_impacto | Resistência: impacto | 4 | – |
| 48 | resistencia_perfuracao | Resistência: perfuração | 4 | – |
| 49 | resistencia_balistico | Resistência: balístico | 4 | – |
| 50 | resistencia_fogo | Resistência: fogo | 4 | – |
| 51 | resistencia_frio | Resistência: frio | 4 | – |
| 52 | resistencia_eletricidade | Resistência: eletricidade | 4 | – |
| 53 | resistencia_quimico | Resistência: químico | 4 | – |
| 54 | resistencia_veneno | Resistência: veneno | 4 | – |
| 55 | resistencia_conhecimento | Resistência: Conhecimento | 4 | – |
| 56 | resistencia_energia | Resistência: Energia | 4 | – |
| 57 | resistencia_morte | Resistência: Morte | 4 | – |
| 58 | resistencia_sangue | Resistência: Sangue | 4 | – |
| 59 | resistencia_escolhida | Resistência ao elemento escolhido | 4 | – |
| 60 | pv_max | PV máximos | 2 | – |
| 61 | pe_max | PE máximos | 2 | – |
| 62 | san_max | Sanidade máxima | 2 | – |
| 63 | san_inicial | Sanidade inicial | 2 | – |
| 64 | san_degrau | Sanidade ganha neste aumento de NEX | 2 | – |
| 65 | limite_pe | Limite de PE por turno | 2 | – |
| 66 | limite_pe_rituais | Limite de PE por turno para rituais | 2 | – |
| 67 | forca_carga | Força usada no cálculo da carga | 2 | – |
| 68 | carga | Capacidade de carga | 2 | – |
| 69 | vestimentas | Limite de vestimentas | 2 | – |
| 70 | credito | Limite de crédito | 2 | – |
| 71 | limite_medo | Vezes por sessão que pode se entregar ao medo | 2 | – |
| 72 | defesa | Defesa | 4 | – |
| 73 | deslocamento | Deslocamento | 4 | – |
| 74 | rd_bloqueio | Resistência a dano do bloqueio | 4 | – |
| 75 | dano_recebido | Dano recebido | 4 | – |
| 76 | cura_acelerada | Cura acelerada | 4 | – |
| 77 | ataque | Testes de ataque | 5 | – |
| 78 | dano | Dano | 5 | – |
| 79 | ataque_ou_dano | Ataque ou dano, dividido de 5 em 5 | 5 | – |
| 80 | dano_base | Dano base da arma | 5 | – |
| 81 | dados_arma | Dados de dano da arma | 5 | – |
| 82 | margem | Margem de ameaça | 5 | – |
| 83 | multiplicador | Multiplicador de crítico | 5 | – |
| 84 | ignora_rd | Resistência a dano ignorada | 5 | – |
| 85 | dt_explosivos | DT dos explosivos | 5 | – |
| 86 | circulo_max | Círculo máximo de ritual | 5 | – |
| 87 | dt_rituais | DT dos rituais | 5 | – |
| 88 | custo_rituais | Custo dos rituais em PE | 5 | – |
| 89 | dano_rituais | Dano e cura dos rituais | 5 | – |
| 90 | categoria_item | Categoria do item | 5 | – |
| 91 | espaco_item | Espaço do item | 5 | – |
| 92 | prof_armas_pesadas | Proficiência com armas pesadas | 5 | – |
| 93 | prof_protecoes_pesadas | Proficiência com proteções pesadas | 5 | – |
| 94 | prof_taticas_fogo | Proficiência com armas táticas de fogo | 5 | – |
| 95 | prof_taticas_corpo | Proficiência com armas táticas corpo a corpo | 5 | – |
| 96 | prof_taticas_disparo | Proficiência com armas táticas de disparo | 5 | – |
| 97 | prof_balas_longas | Proficiência com armas de fogo de balas longas | 5 | – |
| 98 | prof_arma_escolhida | Proficiência com a arma escolhida | 5 | – |
| 99 | pv | PV atuais | 6 | – |
| 100 | pe | PE atuais | 6 | – |
| 101 | pe_temporarios | PE temporários | 6 | – |
| 102 | san | Sanidade atual | 6 | – |
| 103 | cura | PV curados por você | 6 | – |
| 104 | urgencia | Rodadas de urgência | 6 | – |
| 105 | dt_pistas | DT para procurar pistas | 6 | – |
| 106 | visibilidade | Visibilidade | 6 | – |
| 107 | dados_ler | Dados de bônus da ação ler | 6 | – |
| 108 | bonus_ajudar | Bônus dado ao ajudar | 6 | – |
| 109 | poder | Poder adicional | 1 | – |
| 110 | prof_armas_simples | Proficiência com armas simples | 5 | – |
| 111 | prof_protecoes_leves | Proficiência com proteções leves | 5 | – |

## tipos_de_ser

Contra quem, ou sobre quem, um efeito vale. Os livros separam "1 ser", "1 pessoa", "1 pessoa ou animal" e "1 ser ou objeto". Ser é qualquer criatura, incluindo pessoas e animais.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o tipo |
| nome | TEXT | não | – | texto único | nome do tipo |
| inclui_pessoa | INTEGER | não | – | 0, 1 | vale para pessoas |
| inclui_animal | INTEGER | não | – | 0, 1 | vale para animais |
| inclui_criatura_paranormal | INTEGER | não | – | 0, 1 | vale para criaturas paranormais |
| inclui_objeto | INTEGER | não | – | 0, 1 | vale para objetos |

**Regras:** todo tipo precisa incluir pelo menos uma coisa.

| ID | Nome | Pessoa | Animal | Criatura paranormal | Objeto |
|---:|---|:-:|:-:|:-:|:-:|
| 1 | ser | 1 | 1 | 1 | 0 |
| 2 | pessoa | 1 | 0 | 0 | 0 |
| 3 | animal | 0 | 1 | 0 | 0 |
| 4 | pessoa ou animal | 1 | 1 | 0 | 0 |
| 5 | criatura paranormal | 0 | 0 | 1 | 0 |
| 6 | objeto | 0 | 0 | 0 | 1 |
| 7 | ser ou objeto | 1 | 1 | 1 | 1 |

## rituais

Os 98 rituais: 82 do Livro Base e 16 do Sobrevivendo ao Horror. O que muda de uma forma para outra está em [ritual_formas](#ritual_formas). A lista para revisar está em [revisao-rituais.md](revisao-rituais.md).

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único | identifica o ritual |
| nome | TEXT | não | – | texto único | nome do ritual |
| descricao | TEXT | não | – | texto | resumo em uma linha |
| circulo | INTEGER | não | – | 1 a 4 | define o custo da forma básica: 1, 3, 6 ou 10 PE |
| elemento | TEXT | não | – | Conhecimento, Energia, Morte, Sangue, Medo, à escolha | o elemento; "à escolha" é só Amaldiçoar Arma, e a resposta fica na ficha |

**Ligações:** apagar um ritual apaga as formas, rolagens e efeitos dele. O banco recusa apagar um ritual que alguma ficha ou algum poder usa.

## ritual_formas

Cada forma do ritual, completa: a discente e a verdadeira repetem o que não muda em relação à básica. Assim, para conjurar basta ler uma linha.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| ritual_id | INTEGER | não | – | ID de `rituais` | de qual ritual |
| forma | TEXT | não | – | básica, discente, verdadeira | qual forma |
| pe_a_mais | INTEGER | não | – | 0 ou mais | PE somados ao custo do círculo; 0 só na básica |
| descricao | TEXT | não | – | texto | o que a forma faz |
| exige_circulo | INTEGER | sim | – | 2 a 4 | círculo que o personagem precisa conjurar |
| exige_afinidade | INTEGER | não | 0 | 0, 1 | exige afinidade com o elemento do ritual |
| execucao | TEXT | não | – | livre, reação, movimento, padrão, completa, 1 minuto, 10 minutos, 1 dia, especial | a ação gasta; em especial, a descrição diz |
| alcance | TEXT | não | – | pessoal, toque, 1,5m, curto, médio, longo, extremo, ilimitado, especial | até onde vai; em especial, a descrição diz |
| onde | TEXT | não | – | alvo, área, efeito | que tipo de coisa ele atinge |
| em_que | TEXT | não | – | texto | o alvo, a área ou o efeito: "1 ser", "esfera com 6m de raio" |
| duracao | TEXT | não | – | instantânea, cena, sustentada, rodadas, 1 hora, 1 dia, permanente, especial | quanto dura; "especial" está explicado na descrição |
| rodadas | INTEGER | sim | – | 1 ou mais | quantas, se a duração for em rodadas |
| resistencia_id | INTEGER | sim | – | 10, 23, 28: Fortitude, Reflexos, Vontade | o teste do alvo |
| se_resistir | TEXT | sim | – | anula, parcial, reduz à metade, desacredita | o que acontece se ele passar |

**Exemplo, Arma Atroz:** 1º círculo, com `pe_a_mais` 0, 2 e 5. O custo é 1, 3 e 6 PE.

**Regras:** o banco recusa a linha se:

- o ritual já tiver essa forma;
- a básica tiver custo a mais ou requisito, ou uma avançada não tiver custo a mais;
- `rodadas` estiver preenchido em outra duração, ou vazio nesta;
- só um entre `resistencia_id` e `se_resistir` estiver preenchido.

**Ligações:** apagar a forma apaga as rolagens e os efeitos dela. O banco recusa se a forma estiver ativa em alguma ficha.

## ritual_rolagens

Os dados que o ritual rola: dano, cura e PV temporários.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica a rolagem |
| ritual_id | INTEGER | não | – | ID de `rituais` | de qual ritual |
| forma | TEXT | não | – | uma forma desse ritual | em qual forma |
| opcao | TEXT | sim | – | texto | só nesse efeito, se o ritual manda escolher um |
| o_que | TEXT | não | – | dano, cura, PV temporários | o que se rola |
| dados | TEXT | sim | – | como 3d8 | os dados; vazio se for um valor fixo |
| mais | INTEGER | não | 0 | 0 ou mais | valor somado aos dados |
| vezes | INTEGER | não | 1 | 1 ou mais | multiplica o total: 10 em Deflagração de Energia |
| tipo_de_dano | TEXT | sim | – | balístico, corte, impacto, perfuração, eletricidade, fogo, frio, químico, veneno, mental, Conhecimento, Energia, Morte, Sangue, Medo, o do ritual | o tipo do dano |
| outra_metade | TEXT | sim | – | a mesma lista | o tipo da outra metade, se o dano se divide em dois |
| resultado | TEXT | sim | – | falhou, passou | só se o alvo falhou, ou passou, no teste |
| quando | TEXT | sim | – | texto | o momento: "cada ataque com a arma" |

**Regras:** o banco recusa rolagem sem dados e sem valor fixo, dano sem tipo e tipo em cura ou PV temporários.

## ritual_efeitos

O que o ritual muda na ficha de quem está sob o efeito dele. Usa os mesmos [alvos](#alvos) dos poderes.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica o efeito |
| ritual_id | INTEGER | não | – | ID de `rituais` | de qual ritual |
| forma | TEXT | não | – | uma forma desse ritual | em qual forma |
| opcao | TEXT | sim | – | texto | só nessa escolha, como "Força" em Aprimorar Físico |
| alvo_id | INTEGER | não | – | ID de `alvos` | o que muda |
| operacao | TEXT | não | – | somar, dados_no_teste, definir, conceder | como muda |
| valor | INTEGER | sim | – | número; vazio só em conceder | quanto |
| situacao | TEXT | sim | – | texto | quando vale; preenchido, vira lembrete e não entra no total |

## poder_rituais

Os rituais que um poder dá sozinho. Quando é o jogador quem escolhe, como em Escolhido pelo Outro Lado, a escolha fica em [personagem_rituais](#personagem_rituais).

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| poder_id | INTEGER | não | – | ID de `poderes` | o poder que dá |
| ritual_id | INTEGER | não | – | ID de `rituais` | qual ritual |
| o_que_da | TEXT | não | – | aprende, pode conjurar, efeito permanente | conhece o ritual, só o conjura, ou vive sob a forma básica dele |
| elemento_da_afinidade | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | só para quem tem esse elemento de afinidade |
| so_em_voce | INTEGER | não | 0 | 0, 1 | só pode conjurar em si mesmo |
| pe_a_menos_se_ja_conhece | INTEGER | não | 0 | 0 ou mais | desconto para quem conhece o ritual por outro caminho |

| Poder | Ritual | O que dá |
|---|---|---|
| Ser Aterrorizante (229) | Deflagração de Energia | aprende, com afinidade com Energia |
| Ser Aterrorizante (229) | Fim Inevitável | aprende, com afinidade com Morte |
| Ser Aterrorizante (229) | Forma Monstruosa | aprende, com afinidade com Sangue |
| Canalizar o Medo (265) | Canalizar o Medo | aprende |
| Medo Tangível (269) | Medo Tangível | aprende |
| Conhecendo o Medo (273) | Conhecendo o Medo | aprende |
| Presença do Medo (277) | Presença do Medo | aprende |
| Lâmina Maldita (278) | Amaldiçoar Arma | aprende |
| Lâmina do Medo (281) | Lâmina do Medo | aprende |
| Alteração de Sangue: NEX 75% (303) | Aprimorar Físico | pode conjurar, só em si mesmo; –1 PE se já conhece |
| Alteração de Sangue: NEX 90% (304) | Forma Monstruosa | pode conjurar; –1 PE se já conhece |
| Alteração de Morte: NEX 75% (306) | Velocidade Mortal | pode conjurar; –1 PE se já conhece |
| Alteração de Conhecimento: NEX 60% (308) | Terceiro Olho | efeito permanente; –1 PE se já conhece |
| Alteração de Conhecimento: NEX 75% (309) | Detecção de Ameaças | efeito permanente; –1 PE se já conhece |
| Alteração de Conhecimento: NEX 90% (310) | Vidência | pode conjurar; –1 PE se já conhece |
| Alteração de Energia: NEX 60% (311) | Coincidência Forçada | pode conjurar; –1 PE se já conhece |
| Alteração de Energia: NEX 75% (312) | Tela de Ruído | pode conjurar; –1 PE se já conhece |
| Alteração de Energia: NEX 90% (313) | Salto Fantasma | pode conjurar; –1 PE se já conhece |

## classe_progressao

Uma visão, não uma tabela: monta a tabela de progressão de cada classe, igual à do livro, juntando `classe_ganhos`, os poderes de trilha e as melhoras das habilidades.

| Coluna | Para quê |
|---|---|
| classe_id, classe | a classe |
| nex, nivel | quando recebe; vazios para o Sobrevivente |
| estagio | quando recebe, para o Sobrevivente |
| ganho | por exemplo, "poder da trilha" ou "Ataque Especial melhora: +10" |
| poder_id | a habilidade, quando é uma |

## poder_requisitos_texto

Uma visão, não uma tabela: não guarda nada, e monta o pré-requisito em texto a partir das três tabelas de requisito e das duas colunas de `poderes` toda vez que é lida. Por isso o texto nunca discorda dos dados.

| Coluna | Para quê |
|---|---|
| poder_id | o poder |
| texto | por exemplo, "Agilidade 3; treinado em Luta ou Pontaria" |

## personagens

Uma linha por personagem. Os máximos de PV, PE, Sanidade e PD não ficam aqui: [ficha.py](../ficha.py) calcula sempre.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica o personagem |
| nome | TEXT | não | – | texto | nome do personagem |
| jogador | TEXT | sim | – | texto | quem joga com ele |
| origem_id | INTEGER | não | – | ID de `origens` | a origem |
| classe_id | INTEGER | não | – | ID de `classes` | a classe |
| trilha_id | INTEGER | sim | – | ID de `trilhas`, da mesma classe | a trilha |
| nex | INTEGER | não | – | 0 a 99; sem `nivel`, só de 5 em 5 ou 99 | o NEX; 0 para Mundano e Sobrevivente |
| nivel | INTEGER | sim | – | um nível de `niveis` | só com a regra de nível; vazio, o NEX vale para tudo |
| estagio | INTEGER | sim | – | 1 a 5 | o estágio do Sobrevivente; fica guardado se ele vira agente |
| agi_inicial | INTEGER | não | – | 0 a 5 | Agilidade na criação |
| for_inicial | INTEGER | não | – | 0 a 5 | Força na criação |
| int_inicial | INTEGER | não | – | 0 a 5 | Intelecto na criação |
| pre_inicial | INTEGER | não | – | 0 a 5 | Presença na criação |
| vig_inicial | INTEGER | não | – | 0 a 5 | Vigor na criação |
| elemento_de_afinidade | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | escolhido em NEX 50%; o Monstruoso escolhe em 10% |
| afinidade | INTEGER | não | 0 | 0, 1 | se já desenvolveu a afinidade, ao transcender depois de NEX 50% |
| sem_sanidade | INTEGER | não | 0 | 0, 1 | se joga com PD no lugar de PE e Sanidade |
| pv_atuais | INTEGER | não | – | 0 ou mais | PV do momento |
| pe_atuais | INTEGER | sim | – | 0 ou mais | PE do momento |
| san_atual | INTEGER | sim | – | 0 ou mais | Sanidade do momento |
| pd_atuais | INTEGER | sim | – | 0 ou mais | PD do momento |

**Regras:** o banco recusa a linha se:

- a trilha for de outra classe;
- `afinidade` for 1 sem `elemento_de_afinidade`;
- `sem_sanidade` for 0 e faltarem PE ou Sanidade, ou houver PD; ou for 1 e for o contrário.

**Atributos:** o que vem depois da criação não muda estas colunas. Aumento de Atributo é um poder com a escolha feita, e bênção do mestre é um ajuste.

**Ligações:** apagar um personagem apaga tudo o que é dele. O banco recusa apagar uma origem, classe ou trilha em uso.

## personagem_pericias

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| personagem_id | INTEGER | não | – | ID de `personagens` | de quem |
| pericia_id | INTEGER | não | – | ID de `pericias` | qual perícia |
| atributo_de_rolagem | TEXT | não | – | AGI, FOR, INT, PRE, VIG | o atributo usado; começa igual a `atributo_padrao` |
| profissao | TEXT | sim | – | texto, só na perícia Profissão | qual profissão |

**Regras:** uma linha por perícia, então cada personagem tem só uma Profissão. O grau não fica aqui: sai de `personagem_treinos` e dos poderes.

## personagem_treinos

Cada treino que não veio de um poder.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica o treino |
| personagem_id | INTEGER | não | – | ID de `personagens` | de quem |
| pericia_id | INTEGER | não | – | ID de `pericias` | qual perícia |
| motivo | TEXT | não | – | origem, classe, grau de treinamento, aumento de Intelecto, mestre | de onde veio |
| no_nex | INTEGER | não | – | um NEX de `niveis` | quando recebeu |

**O que cada motivo faz:** grau de treinamento e mestre **sobem um grau**. Os outros deixam **treinado**, e não somam entre si.

**Por que guardar quando:** a ordem muda o resultado. Carteirada treina ou, se já for treinado, dá +2. Com ela em 10% e o grau em 35%, a perícia fica veterana (+10). Já treinada pela classe em 5%, fica treinada com +2 (+7).

**Regras:** não repete a mesma perícia com o mesmo motivo no mesmo NEX.

## personagem_poderes

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica esta linha |
| personagem_id | INTEGER | não | – | ID de `personagens` | de quem |
| poder_id | INTEGER | não | – | ID de `poderes` | qual poder |
| como_recebeu | TEXT | não | – | origem, classe, escolha, trilha, exposição, outro poder, mestre | de onde veio |
| no_nex | INTEGER | sim | – | um NEX de `niveis` | quando recebeu |
| no_estagio | INTEGER | sim | – | 1 a 5 | o mesmo, para o Sobrevivente |
| vem_de_id | INTEGER | sim | – | ID de outra linha desta tabela | o poder que deu este |
| pela_afinidade | INTEGER | não | 0 | 0, 1 | se é a segunda vez que pega o poder, pela afinidade |

| como_recebeu | Quando | Entra sozinho |
|---|---|---|
| origem | o poder da origem | sim |
| classe | uma habilidade de classe | sim |
| trilha | um poder da trilha | sim |
| exposição | uma alteração ou, com a regra de nível, Transcender | só as alterações |
| escolha | uma vaga de "escolher poder" da classe | não |
| outro poder | veio de Transcender, Versatilidade, Flashback… | não |
| mestre | presente do mestre; os requisitos não são conferidos | não |

**Regras:** o banco recusa a linha se:

- `no_nex` e `no_estagio` estiverem os dois vazios ou os dois preenchidos;
- `vem_de_id` estiver preenchido sem que seja "outro poder", ou o contrário;
- `vem_de_id` for de outro personagem, ou de um poder que já deu outro;
- já houver uma segunda vez, pela afinidade, do mesmo poder.

**Ligações:** apagar uma linha apaga as escolhas dela e o poder que ela deu. Tirar um Transcender tira junto o poder paranormal.

## personagem_poder_escolhas

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| personagem_poder_id | INTEGER | não | – | ID de `personagem_poderes` | em qual poder dele |
| poder_id | INTEGER | não | – | o mesmo poder dessa linha | permite conferir se o poder faz esta pergunta |
| escolha | TEXT | não | – | uma escolha de `poder_escolhas` para este poder | qual pergunta |
| pericia_id | INTEGER | sim | – | ID de `pericias` | resposta de perícia 1 e perícia 2 |
| atributo | TEXT | sim | – | AGI, FOR, INT, PRE, VIG | resposta de atributo |
| elemento | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | resposta de elemento |
| ritual_id | INTEGER | sim | – | ID de `rituais` | resposta de ritual |
| texto | TEXT | sim | – | texto | resposta de arma, item e outra |

**Regras:** uma resposta por pergunta, e só na coluna que combina com ela. O banco recusa responder o que o poder não pergunta.

## personagem_ajustes

Tudo o que não está no livro: buff do mestre, homebrew, bênção, maldição e perda permanente.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica o ajuste |
| personagem_id | INTEGER | não | – | ID de `personagens` | de quem |
| alvo_id | INTEGER | não | – | ID de `alvos` | o que muda, como "PV máximos" |
| operacao | TEXT | não | – | somar, dados_no_teste, definir, conceder | como muda |
| valor | INTEGER | sim | – | número, negativo para tirar | quanto |
| a_cada | TEXT | sim | – | 5% de NEX, 10% de NEX, NEX ímpar | multiplica o valor, como nos poderes |
| motivo | TEXT | não | – | texto | por quê; aparece na conta da ficha |
| ativo | INTEGER | não | 1 | 0, 1 | desliga sem apagar |

**Operações:** `definir` troca o valor calculado, e os `somar` entram por cima dele. `conceder` dá uma proficiência e não tem valor.

**Regras:** o banco recusa:

- `conceder` com valor, ou as outras operações sem valor;
- `a_cada` em operação que não seja somar;
- ajuste nos alvos "escolhido", que não dizem o que mudar, em `poder`, que entra em `personagem_poderes`, e nos valores atuais, que mudam direto em `personagens`.

**Com a regra de nível**, `a_cada` segue o nível. **Sem Sanidade**, ajuste em PE máximos vale para os PD.

## personagem_rituais

Os rituais que o jogador escolheu ou que o mestre deu. Os que um poder dá sozinho vêm de [poder_rituais](#poder_rituais) e aparecem na ficha sem serem copiados para cá.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica esta linha |
| personagem_id | INTEGER | não | – | ID de `personagens` | de quem |
| ritual_id | INTEGER | não | – | ID de `rituais` | qual ritual |
| elemento | TEXT | sim | – | Conhecimento, Energia, Morte, Sangue | o elemento de Amaldiçoar Arma; vazio nos outros |
| personagem_poder_id | INTEGER | sim | – | ID de `personagem_poderes`, do mesmo personagem | o poder que ensinou; vazio se veio do mestre |
| no_nex | INTEGER | não | – | um NEX de `niveis` | quando aprendeu |
| conta_no_limite | INTEGER | não | 0 | 0, 1 | se ocupa uma vaga do limite de rituais, que é o Intelecto |

**O limite:** Aprender Ritual e Iniciado contam. Escolhido pelo Outro Lado, os poderes de trilha e os presentes do mestre não. O programa preenche, e o mestre pode mudar.

**Regras:** o mesmo ritual não entra duas vezes, a não ser Amaldiçoar Arma com outro elemento.

**Ligações:** apagar a linha do poder apaga os rituais que ele ensinou.

## personagem_rituais_ativos

Os rituais que estão agindo sobre o personagem agora, conjurados por ele ou por outra pessoa. A linha é apagada quando o ritual acaba.

| Coluna | Tipo | Vazio | Padrão | Aceita | Para quê |
|---|---|---|---|---|---|
| id | INTEGER | não | – | número único, automático | identifica esta linha |
| personagem_id | INTEGER | não | – | ID de `personagens` | quem está sob o efeito |
| ritual_id | INTEGER | não | – | ID de `rituais` | qual ritual |
| forma | TEXT | não | – | uma forma desse ritual | em qual forma |
| opcao | TEXT | sim | – | texto | o que foi escolhido, como "Força" |

**Regras:** o mesmo ritual com a mesma opção só fica ativo uma vez, porque não se soma a si mesmo.

## O que o banco ainda não garante

- **Tipo do poder da origem:** o banco não impede ligar uma origem a um poder que não seja de origem. O script de cadastro só procura entre os poderes de origem.
- **Total de perícias da origem:** o banco não confere que as fixas mais as escolhidas dão 2. O script de cadastro confere.
- **Operação de perícia em outro alvo:** treinar, grau mínimo, subir grau e usar perícia só fazem sentido em alvos de perícia, mas o banco não confere isso, porque o tipo do alvo está em outra tabela. O teste do cadastro confere, e hoje está tudo certo.
- **Tipo do poder ligado:** o banco não impede pôr um poder de trilha em `classe_poderes`, ou um poder geral como habilidade em `classe_ganhos`. O teste do cadastro confere, e hoje está tudo certo.
- **Limite de cada escolha:** "Diplomacia, Enganação ou Intimidação" está como texto em `poder_escolhas.regra`. A ficha mostra a regra ao pedir a escolha, mas não confere a resposta.
- **Regras da ficha:** requisitos, vagas de poder, número de perícias e limite de atributos não são bloqueados pelo banco, porque o mestre pode liberar. [conferencia.py](../conferencia.py) avisa o que foge do livro.
- **Valor atual acima do máximo:** o máximo não está guardado, então o banco não tem com o que comparar. As funções de [personagens.py](../personagens.py) cuidam disso, e a conferência avisa.
- **Elemento do ritual:** o banco não confere que só Amaldiçoar Arma tem elemento na ficha, nem que a opção de um ritual ativo existe. As funções de `personagens.py` conferem.
- **Classe e estágio:** o banco não confere que só o Sobrevivente tem estágio, nem que o poder de trilha é da trilha dele. As funções de `personagens.py` conferem.

## homebrew_formularios

O que foi preenchido em cada formulário da tela de homebrew ([tela.py](../tela.py)).

| Coluna | Tipo | Vazio | Regra |
|---|---|---|---|
| tipo | TEXT | não | `poder`, `origem`, `trilha`, `item`, `modificacao`, `ritual`, `condicao` ou `pericia` |
| registro_id | INTEGER | não | o ID na tabela do tipo, a partir de 10000 |
| respostas | TEXT | não | as respostas, em JSON |

A chave é `tipo` com `registro_id`. Serve só para abrir de novo ao editar: a ficha nunca lê esta tabela.
