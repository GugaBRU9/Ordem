# Fichas

Como criar, mudar e ver personagens. As tabelas estão em [tabelas.md](tabelas.md#personagens).

| Arquivo | Para quê |
|---|---|
| [criar_fichas.py](../criar_fichas.py) | cria as tabelas |
| [personagens.py](../personagens.py) | cria e muda personagens |
| [ficha.py](../ficha.py) | calcula e mostra, sem gravar nada |
| [conferencia.py](../conferencia.py) | avisa o que falta escolher e o que foge do livro |

## Exemplo

```python
from contextlib import closing

from banco import conectar
from personagens import ajustar, criar, dar_poder, escolher, ligar_ajuste, mudar, mudar_atual, treinar

with closing(conectar()) as conexao, conexao:
    # Cria já com o poder da origem, as habilidades da classe e as perícias fixas.
    ana = criar(conexao, "Ana", "Desgarrado", "Combatente", dict(AGI=2, FOR=2, INT=1, PRE=1, VIG=3))
    for pericia in ("Luta", "Reflexos", "Iniciativa", "Percepção"):
        treinar(conexao, ana, pericia, "classe")

    # Sobe de NEX. A trilha entra a partir de 10%.
    mudar(conexao, ana, nex=15, trilha="Guerreiro")
    transcender = dar_poder(conexao, ana, 85)               # 85 é o ID de Transcender
    dar_poder(conexao, ana, 193, vem_de=transcender)        # 193 é Sangue de Ferro
    mudar(conexao, ana, nex=20)

    # Buff do mestre: um fixo, um que cresce com o NEX e um que liga e desliga.
    ajustar(conexao, ana, "pv_max", 15, "Pacto com a entidade")
    ajustar(conexao, ana, "pe_max", 1, "Treino com o mentor", a_cada="5% de NEX")
    bencao = ajustar(conexao, ana, "atributo_vig", 1, "Bênção do Sangue")
    ligar_ajuste(conexao, bencao, False)

    # Em jogo: 12 de dano e 3 PE gastos.
    mudar_atual(conexao, ana, "pv", -12)
    mudar_atual(conexao, ana, "pe", -3)
```

## Rituais

```python
from personagens import aprender_ritual, ativar_ritual, criar, encerrar_ritual, mudar_atual

with closing(conectar()) as conexao, conexao:
    bia = criar(conexao, "Bia", "Acadêmico", "Ocultista", dict(AGI=1, FOR=1, INT=3, PRE=3, VIG=1), nex=10)
    escolhido = 8                                           # a linha de Escolhido pelo Outro Lado, na ficha dela
    aprender_ritual(conexao, bia, "Armadura de Sangue", escolhido, no_nex=5)
    aprender_ritual(conexao, bia, "Amaldiçoar Arma", escolhido, elemento="Morte")
    aprender_ritual(conexao, bia, "Luz")                    # sem o poder: presente do mestre

    # Conjura: paga os PE e liga o efeito. Depois, desliga.
    mudar_atual(conexao, bia, "pe", -1)
    armadura = ativar_ritual(conexao, bia, "Armadura de Sangue")
    encerrar_ritual(conexao, armadura)

    # Em outro personagem, com uma opção.
    ativar_ritual(conexao, bia, "Aprimorar Físico", "discente", opcao="Força")
```

Na ficha, cada ritual aparece com o custo já descontado e o que falta para cada forma:

```text
Rituais: DT 15, até 1º círculo, até 2 PE por turno, 0 de 3 no limite de conhecidos
  [1] Armadura de Sangue, Sangue 1: básica 1 PE; discente 6 PE (falta 3º círculo, limite de 6 PE); …

Sob efeito de:
  [1] Armadura de Sangue (básica), cena: Você recebe +5 na Defesa. …
```

- **DT:** 10 + limite de PE + Presença, mais os bônus dos poderes.
- **Custo:** as reduções não se somam, então vale a maior. Só Ritual Predileto soma com as outras. O mínimo é 1 PE.
- **O que falta** é aviso: nada impede de ativar uma forma que o mestre liberou.
- **Ritual ativo** entra na conta de Defesa, perícias, atributos e resistências. Outra forma do mesmo ritual troca a que estava ativa.
- **Presença e Intelecto de Aprimorar Mente** não aumentam PE nem perícias.

## Ver a ficha

`python ficha.py` lista os personagens, e `python ficha.py 1` mostra a ficha do 1. A do exemplo, com parte das perícias:

```text
Ana: Combatente (Guerreiro), Desgarrado, NEX 20%
AGI 2  FOR 2  INT 1  PRE 1  VIG 3
PV 59/71 = 44 de Combatente + 4 de Calejado + 8 de Sangue de Ferro + 15 de Pacto com a entidade
PE 13/16 = 12 de Combatente + 4 de Treino com o mentor
SAN 18/18 = 21 de Combatente – 3 de Transcender
Limite de PE por turno 4
Carga 10
Defesa sem itens 12 = 10 de base + 2 de Agilidade
Deslocamento em metros 9
RD do bloqueio 5

Perícias:
  Fortitude: 3d20 em VIG, bônus 5
  Luta: 2d20 em FOR, bônus 5
  Ocultismo: 1d20 em INT, bônus 0 (exige treino)
  Reflexos: 2d20 em AGI, bônus 5
  …

Proficiências: armas simples, armas táticas corpo a corpo, armas táticas de disparo, armas táticas de fogo, proteções leves

Poderes:
  [1] Calejado
  [2] Ataque Especial
  [3] Técnica Letal
  [4] Transcender
  [5] Sangue de Ferro
  [6] Aumento de Atributo

Só em certas situações:
  Técnica Letal: Margem de ameaça, somar +2 (arma corpo a corpo)

Para conferir:
  - Aumento de Atributo [6]: falta escolher atributo (até o máximo de 5)
```

O número entre colchetes é o ID da linha em `personagem_poderes`. É ele que `escolher` usa: `escolher(conexao, 6, "atributo", "FOR")` responde o Aumento de Atributo acima.

## O que cada função faz

| Função | Faz |
|---|---|
| `criar` | cria o personagem com tudo o que é automático e os valores atuais cheios |
| `mudar` | muda NEX, nível, estágio, trilha, afinidade ou o modo sem Sanidade |
| `virar_agente` | o Sobrevivente vira Combatente, Especialista ou Ocultista e guarda o que já tinha |
| `dar_poder`, `tirar_poder` | poder escolhido, presente do mestre ou o que veio de outro poder |
| `escolher` | responde o que o poder pergunta, ou troca a resposta |
| `treinar`, `tirar_treino` | treino de classe, de grau, por Intelecto ou do mestre |
| `mudar_pericia` | troca o atributo de rolagem ou a profissão |
| `ajustar`, `ligar_ajuste`, `tirar_ajuste` | buff, penalidade e homebrew |
| `mudar_atual`, `encher` | dano, gasto e cura |
| `aprender_ritual`, `esquecer_ritual` | ritual escolhido, ou presente do mestre |
| `ativar_ritual`, `encerrar_ritual` | liga e desliga um ritual sobre o personagem |

Cada função é tudo ou nada: se algo for inválido, dá erro e a ficha fica como estava.

**O que mudar com `ajustar`:** qualquer código da [lista de alvos](tabelas.md#alvos), como `pv_max`, `pe_max`, `san_max`, `atributo_for`, `defesa`, `deslocamento`, `limite_pe`, `pericia_luta` ou `pericias_todas`.

## Regras do cálculo

- **Máximo muda, atual acompanha:** se os PV máximos sobem 10, os atuais sobem 10. Se descem, os atuais descem o mesmo tanto, mas quem tinha pelo menos 1 não chega a 0 por isso.
- **Baixar o NEX** não apaga nada. Os poderes acima dele param de valer, e voltam se o NEX subir.
- **Vigor, Presença e Intelecto** valem desde o início: aumentar Vigor recalcula todos os PV.
- **Presença ou outro atributo nos PE:** quem pode trocar, como em Racionalidade Inflexível, usa o maior.
- **Sem Sanidade:** os bônus de PE valem para os PD, e os de Sanidade são ignorados.
- **Regra de nível:** classe, trilha, origem e ajustes seguem o nível. Poderes paranormais e alterações seguem o NEX, e Transcender deixa de tirar Sanidade.
- **Sobrevivente que virou agente:** o estágio em que parou fica guardado. PV, PE e Sanidade somam o que ele tinha, o bônus da troca e os aumentos da classe nova, sem o valor inicial dela. O livro não diz os PD da troca.
- **NEX com a regra de nível:** sobe de 1 em 1. Em NEX 18%, os poderes paranormais contam como em 15%.
- **Menos de 1 dado:** rola um a mais para cada ponto que falta e fica com o pior, como no Sobrevivendo ao Horror.
- **Situações:** o que só vale às vezes aparece como lembrete e não entra no total. Machucado é visto sozinho. As outras o jogador liga: `calcular(conexao, 1, {"cena_de_acao"})`. Hoje são `cena_de_acao`, `etapa_ritualistica` e `protecao_pesada`.

## O que a ficha ainda não faz

- **Condições:** nem as condições, nem imunidades como a de Sangue de Ferro contra veneno.
- **Conjurar:** a tela gasta os PE, mas não faz o teste de Ocultismo (DT 20 + custo), não tira a Sanidade e não cobra 1 PE por rodada dos sustentados.
- **PV temporários:** aparecem no ritual ativo, mas não há onde contar quantos sobraram.
- **Usos:** a tela gasta os PE do que se ativa, mas só aplica o efeito nos ataques, e os usos por cena não são contados.
- **Evolução por patentes:** a regra opcional não está no banco.
- **Fora deste computador:** a tela ([tela.py](../tela.py)) só abre na máquina em que está rodando.
