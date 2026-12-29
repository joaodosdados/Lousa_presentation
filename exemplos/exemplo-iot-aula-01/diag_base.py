"""Auxiliares para desenhar diagramas SVG (paleta vinho e laranja, texto >= 22 px)."""
from pathlib import Path


M, D, L, K, P = "#88005b", "#29001b", "#f7e4ef", "#e8b5d2", "#a2307a"
A, AL, INK, MUT, W = "#ffa21c", "#ffe9c7", "#2a1424", "#5e3a52", "#ffffff"
SANS = "'Source Sans 3', 'Helvetica Neue', Helvetica, Arial, sans-serif"
TIT = "Manrope, 'Source Sans 3', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def svg(w, h, corpo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="{SANS}">'
            f'<defs><marker id="seta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="16" markerHeight="16" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{MUT}"/></marker></defs>'
            f'{corpo}</svg>\n')


def rect(x, y, w, h, fill, rx=18, stroke=None, sw=3):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}/>'


def tx(x, y, s, size=24, peso=400, cor=INK, ancora="middle", fam=SANS):
    return (f'<text x="{x}" y="{y}" text-anchor="{ancora}" font-size="{size}" font-weight="{peso}" '
            f'fill="{cor}" font-family="{fam}">{s}</text>')


def tit(x, y, s, size=30, cor=INK, ancora="middle"):
    return tx(x, y, s, size, 800, cor, ancora, TIT)


def linhas(x, y, itens, size=24, cor=INK, passo=None, peso=400):
    passo = passo or round(size * 1.3)
    return "".join(tx(x, y + i * passo, s, size, peso, cor) for i, s in enumerate(itens))


def seta(d, w=4):
    return f'<path d="{d}" fill="none" stroke="{MUT}" stroke-width="{w}" stroke-linecap="round" marker-end="url(#seta)"/>'


def bolinha(x, y, n, r=22):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{A}"/>'
            + tx(x, y + 9, n, 26, 800, INK, "middle", TIT))
