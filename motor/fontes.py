"""Catálogo de fontes livres (SIL OFL) embutidas no HTML em base64.

Só entram no arquivo as fontes que o `tema:` do deck pede, então o HTML continua
standalone e a fonte aparece em qualquer máquina. Nomes fora do catálogo seguem
valendo, mas dependem de a fonte estar instalada em quem abrir o HTML.

Os arquivos (woff2 variável, subset latin, que cobre o português) ficam em
`motor/dados/fontes/`, cada um com a licença original em `<arquivo>.LICENSE`.
"""
from __future__ import annotations

import base64
from typing import Optional

from .comum import DADOS

PASTA = DADOS / "fontes"

# nome canônico -> (arquivo sem extensão, família genérica de reserva)
CATALOGO = {
    "Inter": ("inter", "sans-serif"),
    "Manrope": ("manrope", "sans-serif"),
    "Source Sans 3": ("source-sans-3", "sans-serif"),
    "IBM Plex Sans": ("ibm-plex-sans", "sans-serif"),
    "DM Sans": ("dm-sans", "sans-serif"),
    "Fraunces": ("fraunces", "serif"),
    "Playfair Display": ("playfair-display", "serif"),
    "Source Serif 4": ("source-serif-4", "serif"),
    "JetBrains Mono": ("jetbrains-mono", "monospace"),
}
_POR_NOME = {nome.casefold(): nome for nome in CATALOGO}


def canonico(nome: str) -> Optional[str]:
    """Nome do catálogo para `nome` (sem diferenciar maiúsculas), ou None."""
    return _POR_NOME.get(nome.strip().casefold())


def reserva(nome: str) -> Optional[str]:
    """Família genérica (sans-serif, serif, monospace) de uma fonte do catálogo."""
    c = canonico(nome)
    return CATALOGO[c][1] if c else None


def font_face(nome: str) -> str:
    """`@font-face` com a fonte embutida; vazio se `nome` não está no catálogo."""
    c = canonico(nome)
    if not c:
        return ""
    dados = (PASTA / f"{CATALOGO[c][0]}.woff2").read_bytes()
    b64 = base64.b64encode(dados).decode("ascii")
    return ('@font-face { font-family: "%s"; font-style: normal; font-weight: 100 900; '
            'font-display: swap; src: url("data:font/woff2;base64,%s") format("woff2"); }\n' % (c, b64))
