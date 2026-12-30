"""`lousa.py servir`: pré-visualização ao vivo. Reconstrói o deck quando algo muda e recarrega o navegador.

O servidor escuta só em 127.0.0.1 e entrega apenas duas coisas: a página do deck (em memória) e
o número da versão. Nenhum arquivo do disco é servido pelo caminho da URL.
"""
from __future__ import annotations

import sys
import threading
import webbrowser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

from .build import BuildError, build

HOST = "127.0.0.1"
PORTA_PADRAO = 8765
RECARGA = """<script>
(function () {
  var versao = null;
  setInterval(function () {
    fetch('/__versao', {cache: 'no-store'}).then(function (r) { return r.text(); }).then(function (v) {
      if (versao === null) { versao = v; } else if (v !== versao) { location.reload(); }
    }).catch(function () {});
  }, 1000);
})();
</script>"""


class Preview:
    """Guarda o HTML mais recente do deck e o reconstrói só quando um arquivo muda."""

    def __init__(self, deck: Path, estilo: Optional[str] = None):
        self.deck, self.estilo = deck, estilo
        self.carimbo: Optional[tuple] = None
        self.pagina = ""
        self.versao = 0
        self.lock = threading.Lock()

    def _carimbo(self) -> tuple:
        return tuple(sorted((str(p), p.stat().st_mtime_ns) for p in self.deck.rglob("*") if p.is_file()))

    def atualizar(self) -> None:
        with self.lock:
            carimbo = self._carimbo()
            if carimbo == self.carimbo:
                return
            self.carimbo = carimbo
            self.versao += 1
            try:
                html = build(str(self.deck), self.estilo).read_text(encoding="utf-8")
            except BuildError as exc:
                print(f"erro: {exc}", file=sys.stderr)
                html = ("<!doctype html><meta charset='utf-8'><body style='font:20px system-ui;padding:40px'>"
                        f"<h2>Erro ao montar o deck</h2><pre>{escape(str(exc))}</pre>"
                        "<p>Corrija o slides.md e salve: a página recarrega sozinha.</p></body>")
            self.pagina = html.replace("</body>", RECARGA + "</body>", 1) if "</body>" in html else html + RECARGA


def criar_servidor(deck: Path, estilo: Optional[str] = None, porta: int = PORTA_PADRAO) -> ThreadingHTTPServer:
    preview = Preview(deck, estilo)
    preview.atualizar()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            caminho = self.path.split("?")[0]
            if caminho not in ("/", "/__versao"):
                self.send_error(404)
                return
            preview.atualizar()
            corpo = str(preview.versao) if caminho == "/__versao" else preview.pagina
            dados = corpo.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8" if caminho == "/__versao"
                             else "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)

        def log_message(self, *args) -> None:  # silencioso
            pass

    servidor = ThreadingHTTPServer((HOST, porta), Handler)
    servidor.preview = preview  # type: ignore[attr-defined]
    return servidor


def servir(args) -> int:
    deck = Path(args.deck).expanduser().resolve()
    if not (deck / "slides.md").is_file():
        print(f"erro: {deck / 'slides.md'} não existe", file=sys.stderr)
        return 1
    try:
        servidor = criar_servidor(deck, args.estilo, args.porta)
    except OSError as exc:
        print(f"erro: não consegui abrir a porta {args.porta} ({exc.strerror}); tente --porta 8766", file=sys.stderr)
        return 1
    url = f"http://{HOST}:{servidor.server_address[1]}/"
    print(f"✓ Pré-visualização em {url}  (Ctrl+C para sair)")
    print("  Edite o slides.md e salve: a página recarrega sozinha.")
    if not args.sem_abrir:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")
    finally:
        servidor.server_close()
    return 0
