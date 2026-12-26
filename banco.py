"""Caminho do banco, a única forma certa de abrir uma conexão com ele, e como ler e gravar linhas."""

import sqlite3
from pathlib import Path

BANCO = Path(__file__).parent / "dados" / "ordem.db"


def conectar(banco: Path = BANCO) -> sqlite3.Connection:
    """Abre o banco com as ligações entre tabelas valendo.

    O SQLite ignora as REFERENCES se isto não for ligado em cada conexão.
    """
    banco.parent.mkdir(exist_ok=True)
    conexao = sqlite3.connect(banco)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def linhas(conexao: sqlite3.Connection, sql: str, *valores) -> list[dict]:
    """O resultado da consulta, com cada linha como um dicionário."""
    cursor = conexao.execute(sql, valores)
    campos = [campo[0] for campo in cursor.description]
    return [dict(zip(campos, linha)) for linha in cursor]


def inserir(conexao: sqlite3.Connection, tabela: str, linha: dict) -> int:
    """Campos vazios ficam de fora, para valer o padrão da tabela. Devolve o id."""
    linha = {campo: valor for campo, valor in linha.items() if valor is not None}
    campos, marcas = ", ".join(linha), ", ".join(f":{campo}" for campo in linha)
    return conexao.execute(f"INSERT INTO {tabela} ({campos}) VALUES ({marcas})", linha).lastrowid
