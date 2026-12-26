"""Armas que vêm do corpo, por causa de um poder. Elas entram e saem sozinhas da ficha."""

from itens.formato import arma, item

CORPO = {"espacos": 0, "modo": "no corpo"}

ITENS = [
    item(184, "Arma de Sangue", "arma", "Garras, chifres ou uma lâmina de sangue cristalizado que brotam do corpo.",
         arma=arma("simples", "leve", "corpo a corpo", "1d6", "Sangue"), **CORPO),
    # Sem proficiência: é uma arma natural.
    item(185, "Mordida", "arma", "Os dentes de quem o Sangue transformou.",
         arma=arma(None, "leve", "corpo a corpo", "1d8", "perfuração"), **CORPO),
]

# poder, item, opções. precisa_criar: só aparece depois de usar o poder, e some no fim da cena.
DOS_PODERES = [
    (192, "Arma de Sangue", {"precisa_criar": 1, "dano_com_afinidade": "1d10"}),
    (228, "Mordida", {"elemento_da_afinidade": "Sangue"}),
]
