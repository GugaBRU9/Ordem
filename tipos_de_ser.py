"""Contra quem, ou sobre quem, um efeito vale.

Os livros separam "1 ser", "1 pessoa", "1 pessoa ou animal" e "1 ser ou objeto".
Cada tipo diz que espécies de coisa inclui; a ficha compara com o que o alvo é.
Ser é qualquer criatura viva ou paranormal, incluindo pessoas e animais.

Os IDs nunca mudam. Um tipo novo entra no fim, com o próximo número.
"""

# id, nome, inclui_pessoa, inclui_animal, inclui_criatura_paranormal, inclui_objeto
TIPOS_DE_SER = [
    (1, "ser", 1, 1, 1, 0),
    (2, "pessoa", 1, 0, 0, 0),
    (3, "animal", 0, 1, 0, 0),
    (4, "pessoa ou animal", 1, 1, 0, 0),
    (5, "criatura paranormal", 0, 0, 1, 0),
    (6, "objeto", 0, 0, 0, 1),
    (7, "ser ou objeto", 1, 1, 1, 1),
]
