"""Abre no navegador a tela para criar homebrew sem código. Só este computador consegue acessar.

    python tela.py            usa dados/ordem.db
    python tela.py outro.db   usa outro banco, para experimentar

O que cada formulário pergunta está em mesa/formularios.py. mesa/leitor.py lê o texto colado.
"""

import json
import sqlite3
import sys
import traceback
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import criar_fichas
from banco import BANCO, conectar
from mesa import formularios, leitor

PORTA = 8420
PAGINA = Path(__file__).parent / "mesa" / "pagina.html"


def em_portugues(erro: Exception) -> str:
    texto = str(erro)
    if texto.startswith("UNIQUE"):
        return "Já existe algo com este nome. Se for uma versão da mesa, mude um pouco o nome, como \"Nome (rework)\"."
    if texto.startswith("FOREIGN KEY"):
        return "Algum personagem ou outro cadastro ainda usa isto, ou uma parte que saiu daqui."
    return texto if isinstance(erro, ValueError) else f"O banco recusou: {texto}"


def responder(banco: Path, acao: str, pedido: dict) -> dict:
    """Uma ação da página. Tudo ou nada: com erro, o banco fica como estava."""
    with closing(conectar(banco)) as conexao:
        conexao.execute("BEGIN")
        try:
            tipo, id_ = pedido.get("tipo"), pedido.get("id")
            if acao == "inicio":
                saida = {"nomes": formularios.NOMES, "campos": formularios.CAMPOS}
            elif acao == "abrir":
                saida = {"respostas": formularios.abrir(conexao, tipo, id_)}
            elif acao == "salvar":
                saida = {"id": formularios.salvar(conexao, tipo, pedido["respostas"], id_)}
            elif acao == "previa":
                saida = {"linhas": formularios.previa(conexao, tipo, pedido["respostas"], id_)}
                conexao.rollback()
            elif acao == "apagar":
                formularios.apagar(conexao, tipo, id_)
                saida = {}
            elif acao == "ler":
                saida = {"achados": leitor.ler(tipo, pedido["texto"], formularios.opcoes(conexao))}
            else:
                raise ValueError(f"não existe a ação {acao}")
            conexao.commit()
        except (ValueError, sqlite3.Error) as erro:
            conexao.rollback()
            return {"erro": em_portugues(erro)}
        if acao in ("inicio", "salvar", "apagar"):
            saida |= {"listas": formularios.opcoes(conexao), "criados": formularios.listar(conexao)}
        return saida


class Tela(BaseHTTPRequestHandler):
    banco = BANCO

    def _enviar(self, codigo: int, tipo: str, corpo: bytes) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _daqui(self) -> bool:
        """Recusa pedidos feitos por outros sites abertos no mesmo navegador."""
        aqui = [f"{nome}:{self.server.server_port}" for nome in ("127.0.0.1", "localhost")]
        origem = self.headers.get("Origin")
        return self.headers.get("Host") in aqui and (origem is None or origem in [f"http://{x}" for x in aqui])

    def do_GET(self):
        if self.path == "/" and self._daqui():
            self._enviar(200, "text/html", PAGINA.read_bytes())
        else:
            self._enviar(404, "text/plain", "Não achei.".encode())

    def do_POST(self):
        if not self._daqui() or self.headers.get("Content-Type") != "application/json":
            self._enviar(403, "text/plain", "Recusado.".encode())
            return
        pedido = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            saida = responder(self.banco, self.path.removeprefix("/"), pedido)
        except Exception:
            traceback.print_exc()
            saida = {"erro": "Deu um erro que a tela não esperava, e nada foi gravado. O detalhe está na janela preta."}
        self._enviar(200, "application/json", json.dumps(saida, ensure_ascii=False).encode())

    def log_message(self, *_):
        """Sem uma linha no terminal por clique."""


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = False  # no Windows, com isto ligado, duas telas abririam na mesma porta


def main() -> None:
    bancos = [Path(x) for x in sys.argv[1:] if not x.startswith("--")]
    if bancos:
        Tela.banco = bancos[0]
    criar_fichas.criar(Tela.banco)
    endereco = f"http://localhost:{PORTA}"
    try:
        servidor = Servidor(("127.0.0.1", PORTA), Tela)
    except OSError:
        print(f"A tela já está aberta em {endereco}")
        webbrowser.open(endereco)
        return
    print(f"Tela de homebrew aberta em {endereco}\nPara fechar, feche esta janela.")
    if "--sem-navegador" not in sys.argv:
        webbrowser.open(endereco)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
