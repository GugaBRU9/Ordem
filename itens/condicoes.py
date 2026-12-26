"""As condições que um personagem pode sofrer.

vira: a condição em que ela se transforma quando acontece de novo.
"""


def _condicao(condicao_id, nome, descricao, tipo=None, vira=None):
    return {"id": condicao_id, "nome": nome, "descricao": descricao, "tipo": tipo, "vira": vira}


CONDICOES = [
    _condicao(1, "abalado", "–1 dado em testes.", "medo", "apavorado"),
    _condicao(2, "agarrado", "Desprevenido e imóvel, com –1 dado em ataques e só com armas leves. Quem atirar no bolo tem 50% de "
              "chance de acertar o alvo errado.", "paralisia"),
    _condicao(3, "alquebrado", "Habilidades e rituais custam +1 PE.", "mental"),
    _condicao(4, "apavorado", "–2 dados em perícias, e precisa fugir da fonte do medo. Se não puder, age, mas não chega perto dela.",
              "medo"),
    _condicao(5, "asfixiado", "Prende a respiração por Vigor rodadas. Depois, Fortitude por rodada (DT 5, +5 por teste anterior): "
              "se falhar, cai inconsciente e perde 1d6 PV por rodada."),
    _condicao(6, "atordoado", "Desprevenido e sem ações.", "mental"),
    _condicao(7, "caído", "–2 dados em ataques corpo a corpo e deslocamento de 1,5m. –5 na Defesa contra ataques corpo a corpo e +5 "
              "contra ataques à distância."),
    _condicao(8, "cego", "Desprevenido e lento, não observa com Percepção e tem –2 dados em perícias de Agilidade ou Força. Os alvos "
              "dele têm camuflagem total.", "sentidos"),
    _condicao(9, "confuso", "Age ao acaso. 1d6 no início do turno: 1, anda em uma direção sorteada; 2 ou 3, não age; 4 ou 5, ataca o "
              "ser mais próximo, ou a si mesmo; 6, a condição acaba.", "mental"),
    _condicao(10, "debilitado", "–2 dados em testes de Agilidade, Força e Vigor.", None, "inconsciente"),
    _condicao(11, "desprevenido", "–5 na Defesa e –1 dado em Reflexos."),
    _condicao(12, "doente", "Sob o efeito de uma doença, que diz o que acontece."),
    _condicao(13, "em chamas", "1d6 de dano de fogo no início dos turnos. Uma ação padrão, ou água, apaga."),
    _condicao(14, "enjoado", "Só faz uma ação padrão ou uma de movimento por rodada, e não as duas."),
    _condicao(15, "enlouquecendo", "Quem começa três turnos assim na mesma cena fica insano. Acaba com Diplomacia (DT 20, +5 por vez "
              "que já foi acalmado na cena) ou com a cura de pelo menos 1 de Sanidade."),
    _condicao(16, "enredado", "Lento e vulnerável, com –1 dado em ataques.", "paralisia"),
    _condicao(17, "envenenado", "O veneno diz o que acontece: outra condição ou dano por rodada. O dano de venenos se acumula."),
    _condicao(18, "esmorecido", "–2 dados em testes de Intelecto e Presença.", "mental"),
    _condicao(19, "exausto", "Debilitado, lento e vulnerável.", "fadiga", "inconsciente"),
    _condicao(20, "fascinado", "–2 dados em Percepção e só observa o que o fascinou. Uma ação hostil contra ele, ou uma ação padrão de "
              "quem o balançar, acaba com isso.", "mental"),
    _condicao(21, "fatigado", "Fraco e vulnerável.", "fadiga", "exausto"),
    _condicao(22, "fraco", "–1 dado em testes de Agilidade, Força e Vigor.", None, "debilitado"),
    _condicao(23, "frustrado", "–1 dado em testes de Intelecto e Presença.", "mental", "esmorecido"),
    _condicao(24, "imóvel", "Deslocamento 0m.", "paralisia"),
    _condicao(25, "inconsciente", "Indefeso e sem ações, nem reações. Uma ação padrão de quem o balançar acorda."),
    _condicao(26, "indefeso", "Desprevenido, mas com –10 na Defesa. Falha em Reflexos e pode sofrer golpe de misericórdia."),
    _condicao(27, "lento", "Deslocamento pela metade, sem correr nem fazer investida.", "paralisia"),
    _condicao(28, "machucado", "Está com metade dos PV ou menos."),
    _condicao(29, "morrendo", "Está com 0 PV. Quem começa três turnos assim na mesma cena morre. Acaba com Medicina (DT 20, +5 por vez "
              "que já foi estabilizado na cena)."),
    _condicao(30, "ofuscado", "–1 dado em ataques e em Percepção.", "sentidos"),
    _condicao(31, "paralisado", "Imóvel e indefeso. Só faz ações puramente mentais.", "paralisia"),
    _condicao(32, "pasmo", "Sem ações.", "mental"),
    _condicao(33, "perturbado", "Na primeira vez em cada cena, recebe um efeito de insanidade."),
    _condicao(34, "petrificado", "Inconsciente, com resistência a dano 10."),
    _condicao(35, "sangrando", "Teste de Vigor (DT 20) no início dos turnos: se passar, para; se falhar, perde 1d6 PV. Medicina (DT 20) "
              "em uma ação completa também estabiliza."),
    _condicao(36, "surdo", "Não ouve com Percepção e tem –2 dados em Iniciativa. Conta como condição ruim para conjurar.", "sentidos"),
    _condicao(37, "surpreendido", "Desprevenido e sem ações."),
    _condicao(38, "vulnerável", "–2 na Defesa."),
    # Citada pelos itens, mas fora do apêndice de condições.
    _condicao(39, "invisível", "Camuflagem total e +15 em Furtividade. Quem não o vê fica desprevenido contra os ataques dele."),
]
