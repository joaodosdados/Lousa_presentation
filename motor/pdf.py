"""Exporta o deck para PDF (um slide por página) usando o Chrome headless.

O PDF sai com bookmarks (um por título), idioma do documento e estrutura marcada
(tagged PDF), que o Chrome gera a partir do HTML. Não precisa de bibliotecas extras.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

from .build import BuildError, build
from .check import find_chrome
from .comum import SAIDA

TIMEOUT = 120


def exportar(deck: str, estilo: Optional[str] = None, saida: Optional[str] = None) -> int:
    """Gera o HTML do deck e o converte em PDF. Devolve 0 em sucesso, 1 em falha."""
    chrome = find_chrome()
    if not chrome:
        print("erro: Chrome, Chromium ou Edge não encontrado (necessário para gerar PDF)",
              file=sys.stderr)
        return 1
    try:
        html = build(deck, estilo)
    except BuildError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1

    destino = Path(saida).expanduser().resolve() if saida else SAIDA / f"{html.stem}.pdf"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as perfil:
        comando = [
            chrome, "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}",
            "--allow-file-access-from-files", "--no-pdf-header-footer",
            "--generate-pdf-document-outline", "--export-tagged-pdf",
            f"--print-to-pdf={destino}", html.as_uri(),
        ]
        try:
            resultado = subprocess.run(comando, text=True, capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f"erro: o Chrome passou de {TIMEOUT}s gerando o PDF", file=sys.stderr)
            return 1
    if resultado.returncode or not destino.is_file():
        print(resultado.stderr.strip() or "erro: o Chrome não gerou o PDF", file=sys.stderr)
        return 1
    print(f"✓ PDF · {destino}")
    return 0
