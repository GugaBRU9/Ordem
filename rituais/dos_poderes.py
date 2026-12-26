"""Os rituais que um poder dá sozinho, sem o jogador escolher.

aprende: o personagem conhece o ritual. pode conjurar: conjura sem conhecer.
efeito permanente: vive sob a forma básica dele, sem conjurar.

As alterações cobram 1 PE a menos de quem já conhece o ritual por outro caminho.
O ritual de 4º círculo que Ser Aterrorizante dá a quem tem afinidade com
Conhecimento é escolhido pelo jogador, então fica na ficha.
"""

JA_CONHECE = {"pe_a_menos_se_ja_conhece": 1}

# poder, ritual, o que dá, opções
DOS_PODERES = [
    (229, "Forma Monstruosa", "aprende", {"elemento_da_afinidade": "Sangue"}),
    (229, "Fim Inevitável", "aprende", {"elemento_da_afinidade": "Morte"}),
    (229, "Deflagração de Energia", "aprende", {"elemento_da_afinidade": "Energia"}),
    (265, "Canalizar o Medo", "aprende", {}),
    (269, "Medo Tangível", "aprende", {}),
    (273, "Conhecendo o Medo", "aprende", {}),
    (277, "Presença do Medo", "aprende", {}),
    (278, "Amaldiçoar Arma", "aprende", {}),
    (281, "Lâmina do Medo", "aprende", {}),
    (303, "Aprimorar Físico", "pode conjurar", JA_CONHECE | {"so_em_voce": 1}),
    (304, "Forma Monstruosa", "pode conjurar", JA_CONHECE),
    (306, "Velocidade Mortal", "pode conjurar", JA_CONHECE),
    (308, "Terceiro Olho", "efeito permanente", JA_CONHECE),
    (309, "Detecção de Ameaças", "efeito permanente", JA_CONHECE),
    (310, "Vidência", "pode conjurar", JA_CONHECE),
    (311, "Coincidência Forçada", "pode conjurar", JA_CONHECE),
    (312, "Tela de Ruído", "pode conjurar", JA_CONHECE),
    (313, "Salto Fantasma", "pode conjurar", JA_CONHECE),
]
