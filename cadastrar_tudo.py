"""Cadastra o catálogo inteiro e cria as tabelas das fichas, em dados/ordem.db.

Pode rodar de novo sem medo: só entra o que falta, e as fichas não são mexidas.
"""

import criar_fichas

if __name__ == "__main__":
    criar_fichas.criar()  # cadastra antes tudo de que as fichas dependem
    print("Tudo cadastrado.")
