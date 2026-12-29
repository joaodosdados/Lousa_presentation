"""Ilustrações vetoriais geradas em código, nas cores do `tema:` do deck.

No Markdown: `![descrição](ilustra:sensor)`. O build troca a referência por um SVG
embutido, pintado com `brand` e `highlight` do deck. Não há arquivo para manter, não
há imagem de terceiros e o estilo é sempre o mesmo (formas chapadas, duas cores da marca).

Ícones (grade 96x96): sensor, gateway, nuvem, servidor, fabrica, celular, escudo,
grafico, atualizar, balanca, banco, wifi, relogio, engrenagem, cadeado, alerta,
camadas, container, pessoas, documento, sino, local.
Cenas: capa-iot (pilha de camadas em perspectiva isométrica com nuvem e sensores).
"""
from __future__ import annotations

import math
import re
from typing import Callable, Optional

from .comum import BuildError

BRAND_PADRAO = "#1f4e79"
HIGHLIGHT_PADRAO = "#f2a900"
PAPEL = "#fbf6ef"
COR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------- cores ----------
def _rgb(c: str) -> tuple[float, float, float]:
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def mix(a: str, b: str, t: float) -> str:
    """Mistura `a` com `b`; t=0 devolve `a`, t=1 devolve `b`."""
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(x * (1 - t) + y * t):02x}" for x, y in zip(ra, rb))


def paleta(tema: Optional[dict]) -> dict:
    tema = tema or {}
    brand = tema.get("brand") if COR_RE.match(str(tema.get("brand", ""))) else BRAND_PADRAO
    high = tema.get("highlight") if COR_RE.match(str(tema.get("highlight", ""))) else HIGHLIGHT_PADRAO
    return {
        "m": brand,                         # cor principal
        "a": high,                          # destaque
        "d": mix(brand, "#000000", .70),    # escuro (fundo de slides escuros)
        "n": mix(brand, "#000000", .45),    # intermediário escuro
        "l": mix(brand, PAPEL, .86),        # tom claro da marca
        "k": mix(brand, PAPEL, .62),        # tom médio-claro da marca
        "p": PAPEL,                         # papel
        "w": "#ffffff",
    }


# ---------- helpers de desenho ----------
def _pt(cx: float, cy: float, r: float, graus: float) -> tuple[float, float]:
    rad = math.radians(graus)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def arco(cx: float, cy: float, r: float, a0: float, a1: float, cor: str, larg: float = 6) -> str:
    x0, y0 = _pt(cx, cy, r, a0)
    x1, y1 = _pt(cx, cy, r, a1)
    grande = 1 if abs(a1 - a0) > 180 else 0
    return (f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 {grande} 1 {x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="{cor}" stroke-width="{larg}" stroke-linecap="round"/>')


def faisca(x: float, y: float, r: float, cor: str, larg: float = 5) -> str:
    """Asterisco de 3 traços, o detalhe decorativo das capas."""
    linhas = []
    for g in (90, 30, -30):
        x0, y0 = _pt(x, y, r, g)
        x1, y1 = _pt(x, y, r, g + 180)
        linhas.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
    return f'<g stroke="{cor}" stroke-width="{larg}" stroke-linecap="round">{"".join(linhas)}</g>'


SOMBRA = "#3a0a2a"


def iso_caixa(cx: float, cy: float, a: float, alt: float, cor: str, esq: float = .80, dir_: float = .62) -> str:
    """Caixa isométrica: (cx, cy) é o centro da face superior; `a` é a meia-largura do losango."""
    b = a / 2
    topo = f"{cx},{cy - b} {cx + a},{cy} {cx},{cy + b} {cx - a},{cy}"
    lado_e = f"{cx - a},{cy} {cx},{cy + b} {cx},{cy + b + alt} {cx - a},{cy + alt}"
    lado_d = f"{cx},{cy + b} {cx + a},{cy} {cx + a},{cy + alt} {cx},{cy + b + alt}"
    return (f'<polygon points="{lado_e}" fill="{mix(cor, SOMBRA, 1 - esq)}"/>'
            f'<polygon points="{lado_d}" fill="{mix(cor, SOMBRA, 1 - dir_)}"/>'
            f'<polygon points="{topo}" fill="{cor}"/>')


def _envolve(corpo: str, w: int = 96, h: int = 96, titulo: str = "") -> str:
    t = f"<title>{titulo}</title>" if titulo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">{t}{corpo}</svg>')


# ---------- ícones (96x96) ----------
def _sensor(p: dict) -> str:
    arcos = "".join(arco(38, 60, r, -80, -10, p["a"], 6) for r in (24, 36, 48))
    return (f'<circle cx="38" cy="60" r="20" fill="{p["m"]}"/><circle cx="38" cy="60" r="8" fill="{p["a"]}"/>'
            f'<rect x="33" y="76" width="10" height="12" rx="3" fill="{p["n"]}"/>' + arcos)


def _gateway(p: dict) -> str:
    return (f'<rect x="25" y="20" width="6" height="30" rx="3" fill="{p["n"]}"/>'
            f'<rect x="65" y="20" width="6" height="30" rx="3" fill="{p["n"]}"/>'
            + arco(28, 18, 11, -150, -30, p["a"], 5) + arco(68, 18, 11, -150, -30, p["a"], 5)
            + f'<rect x="10" y="48" width="76" height="34" rx="10" fill="{p["m"]}"/>'
            f'<circle cx="28" cy="65" r="5" fill="{p["a"]}"/><circle cx="44" cy="65" r="5" fill="{p["l"]}"/>'
            f'<rect x="58" y="62" width="20" height="6" rx="3" fill="{p["l"]}"/>')


def _nuvem(p: dict) -> str:
    return (f'<g fill="{p["m"]}"><circle cx="32" cy="54" r="17"/><circle cx="52" cy="40" r="23"/>'
            f'<circle cx="72" cy="55" r="15"/><rect x="20" y="52" width="64" height="20" rx="10"/></g>'
            f'<path d="M48 78 V50 M36 61 L48 49 L60 61" fill="none" stroke="{p["a"]}" stroke-width="7" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def _servidor(p: dict) -> str:
    linhas = []
    for i, y in enumerate((14, 40, 66)):
        cor = (p["m"], p["n"], p["m"])[i]
        linhas.append(f'<rect x="12" y="{y}" width="72" height="22" rx="7" fill="{cor}"/>'
                      f'<circle cx="26" cy="{y + 11}" r="4" fill="{p["a"]}"/><circle cx="38" cy="{y + 11}" r="4" fill="{p["l"]}"/>'
                      f'<rect x="54" y="{y + 8}" width="22" height="6" rx="3" fill="{p["l"]}"/>')
    return "".join(linhas)


def _fabrica(p: dict) -> str:
    return (f'<rect x="58" y="12" width="12" height="40" rx="3" fill="{p["n"]}"/>'
            f'<circle cx="64" cy="10" r="6" fill="{p["a"]}"/><circle cx="76" cy="18" r="4" fill="{p["k"]}"/>'
            f'<path d="M8 84 V44 L28 56 V44 L48 56 V44 L68 56 V44 L88 56 V84 Z" fill="{p["m"]}"/>'
            f'<rect x="38" y="62" width="20" height="22" rx="3" fill="{p["a"]}"/>'
            f'<rect x="14" y="64" width="14" height="10" rx="2" fill="{p["l"]}"/>'
            f'<rect x="68" y="64" width="14" height="10" rx="2" fill="{p["l"]}"/>')


def _celular(p: dict) -> str:
    return (f'<rect x="26" y="8" width="44" height="80" rx="11" fill="{p["n"]}"/>'
            f'<rect x="31" y="18" width="34" height="58" rx="4" fill="{p["l"]}"/>'
            f'<rect x="36" y="52" width="6" height="18" rx="2" fill="{p["m"]}"/>'
            f'<rect x="45" y="42" width="6" height="28" rx="2" fill="{p["a"]}"/>'
            f'<rect x="54" y="32" width="6" height="38" rx="2" fill="{p["m"]}"/>'
            f'<circle cx="48" cy="82" r="3" fill="{p["k"]}"/>')


def _escudo(p: dict) -> str:
    return (f'<path d="M48 8 L82 21 V46 C82 67 67 82 48 90 C29 82 14 67 14 46 V21 Z" fill="{p["m"]}"/>'
            f'<path d="M32 48 L44 60 L66 35" fill="none" stroke="{p["a"]}" stroke-width="9" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def _grafico(p: dict) -> str:
    barras = [(14, 50, 30), (34, 36, 44), (54, 22, 58), (74, 10, 70)]
    corpo = "".join(f'<rect x="{x}" y="{y}" width="14" height="{h + 0}" rx="4" fill="{p["a"] if i == 3 else p["m"]}"/>'
                    for i, (x, y, h) in enumerate(barras))
    return corpo + f'<rect x="8" y="82" width="80" height="5" rx="2.5" fill="{p["n"]}"/>'


def _atualizar(p: dict) -> str:
    a1 = arco(48, 48, 28, 200, 330, p["m"], 11)
    a2 = arco(48, 48, 28, 20, 150, p["a"], 11)
    x1, y1 = _pt(48, 48, 28, 330)
    x2, y2 = _pt(48, 48, 28, 150)
    seta1 = f'<polygon points="{x1 + 15:.1f},{y1 + 4:.1f} {x1 - 4:.1f},{y1 - 3:.1f} {x1 + 8:.1f},{y1 + 17:.1f}" fill="{p["m"]}"/>'
    seta2 = f'<polygon points="{x2 - 15:.1f},{y2 - 4:.1f} {x2 + 4:.1f},{y2 + 3:.1f} {x2 - 8:.1f},{y2 - 17:.1f}" fill="{p["a"]}"/>'
    return a1 + a2 + seta1 + seta2


def _balanca(p: dict) -> str:
    return (f'<rect x="44" y="14" width="8" height="64" rx="3" fill="{p["n"]}"/>'
            f'<rect x="28" y="78" width="40" height="8" rx="4" fill="{p["n"]}"/>'
            f'<rect x="12" y="22" width="72" height="7" rx="3.5" fill="{p["m"]}"/>'
            f'<path d="M16 29 L6 56 H38 Z" fill="{p["k"]}"/><path d="M80 29 L58 56 H90 Z" fill="{p["a"]}"/>'
            f'<path d="M4 56 H40 A18 14 0 0 1 4 56 Z" fill="{p["m"]}"/><path d="M56 56 H92 A18 14 0 0 1 56 56 Z" fill="{p["m"]}"/>')


def _banco(p: dict) -> str:
    return (f'<path d="M16 22 V74 C16 84 80 84 80 74 V22 Z" fill="{p["m"]}"/>'
            f'<ellipse cx="48" cy="22" rx="32" ry="12" fill="{p["k"]}"/>'
            f'<path d="M16 42 C16 52 80 52 80 42" fill="none" stroke="{p["a"]}" stroke-width="5"/>'
            f'<path d="M16 58 C16 68 80 68 80 58" fill="none" stroke="{p["a"]}" stroke-width="5"/>')


def _wifi(p: dict) -> str:
    return (arco(48, 74, 58, -135, -45, p["k"], 9) + arco(48, 74, 40, -135, -45, p["m"], 9)
            + arco(48, 74, 22, -135, -45, p["a"], 9) + f'<circle cx="48" cy="74" r="7" fill="{p["n"]}"/>')


def _relogio(p: dict) -> str:
    return (f'<circle cx="48" cy="48" r="38" fill="{p["m"]}"/><circle cx="48" cy="48" r="30" fill="{p["l"]}"/>'
            f'<path d="M48 26 V50 L64 58" fill="none" stroke="{p["n"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="48" cy="48" r="5" fill="{p["a"]}"/>')


def _engrenagem(p: dict) -> str:
    pts = []
    for i in range(32):
        r = 42 if (i // 2) % 2 == 0 else 30
        g = i * 11.25 - 5.6
        x, y = _pt(48, 48, r, g)
        pts.append(f"{x:.1f},{y:.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{p["m"]}" stroke="{p["m"]}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="48" cy="48" r="15" fill="{p["l"]}"/><circle cx="48" cy="48" r="7" fill="{p["a"]}"/>')


def _cadeado(p: dict) -> str:
    return (f'<path d="M30 44 V32 a18 18 0 0 1 36 0 V44" fill="none" stroke="{p["n"]}" stroke-width="9" stroke-linecap="round"/>'
            f'<rect x="16" y="42" width="64" height="46" rx="11" fill="{p["m"]}"/>'
            f'<circle cx="48" cy="62" r="7" fill="{p["a"]}"/><rect x="45" y="64" width="6" height="13" rx="3" fill="{p["a"]}"/>')


def _alerta(p: dict) -> str:
    return (f'<path d="M48 12 L86 80 H10 Z" fill="{p["a"]}" stroke="{p["a"]}" stroke-width="8" stroke-linejoin="round"/>'
            f'<rect x="44" y="34" width="8" height="26" rx="4" fill="{p["d"]}"/><circle cx="48" cy="68" r="5" fill="{p["d"]}"/>')


def _camadas(p: dict) -> str:
    return (iso_caixa(48, 66, 36, 8, p["k"]) + iso_caixa(48, 48, 36, 8, p["m"]) + iso_caixa(48, 30, 36, 8, p["a"]))


def _container(p: dict) -> str:
    return (iso_caixa(32, 62, 24, 20, p["m"]) + iso_caixa(64, 62, 24, 20, p["k"])
            + iso_caixa(48, 38, 24, 20, p["a"]))


def _pessoas(p: dict) -> str:
    return (f'<circle cx="34" cy="32" r="14" fill="{p["m"]}"/><path d="M8 84 C8 62 20 54 34 54 C48 54 60 62 60 84 Z" fill="{p["m"]}"/>'
            f'<circle cx="66" cy="38" r="11" fill="{p["a"]}"/><path d="M48 84 C50 66 58 58 68 58 C80 58 90 66 90 84 Z" fill="{p["a"]}"/>')


def _documento(p: dict) -> str:
    return (f'<path d="M22 8 H58 L78 28 V88 H22 Z" fill="{p["m"]}"/><path d="M58 8 V28 H78 Z" fill="{p["k"]}"/>'
            f'<rect x="32" y="42" width="36" height="6" rx="3" fill="{p["l"]}"/><rect x="32" y="56" width="36" height="6" rx="3" fill="{p["l"]}"/>'
            f'<rect x="32" y="70" width="22" height="6" rx="3" fill="{p["a"]}"/>')


def _sino(p: dict) -> str:
    return (f'<path d="M48 10 C30 10 24 26 24 42 C24 58 14 64 12 70 H84 C82 64 72 58 72 42 C72 26 66 10 48 10 Z" fill="{p["m"]}"/>'
            f'<circle cx="48" cy="82" r="8" fill="{p["a"]}"/><circle cx="72" cy="22" r="10" fill="{p["a"]}"/>')


def _local(p: dict) -> str:
    return (f'<path d="M48 90 C28 66 16 54 16 38 A32 32 0 0 1 80 38 C80 54 68 66 48 90 Z" fill="{p["m"]}"/>'
            f'<circle cx="48" cy="38" r="12" fill="{p["a"]}"/>')


ICONES: dict[str, Callable[[dict], str]] = {
    "sensor": _sensor, "gateway": _gateway, "nuvem": _nuvem, "servidor": _servidor,
    "fabrica": _fabrica, "celular": _celular, "escudo": _escudo, "grafico": _grafico,
    "atualizar": _atualizar, "balanca": _balanca, "banco": _banco, "wifi": _wifi,
    "relogio": _relogio, "engrenagem": _engrenagem, "cadeado": _cadeado, "alerta": _alerta,
    "camadas": _camadas, "container": _container, "pessoas": _pessoas, "documento": _documento,
    "sino": _sino, "local": _local,
}


# ---------- cenas ----------
def _capa_iot(p: dict) -> str:
    """Pilha de 4 camadas em perspectiva, nuvem no topo e sensores na base (fundo escuro)."""
    a = 235
    ys = (310, 440, 570, 700)
    corpo: list[str] = []
    corpo.append(f'<circle cx="400" cy="480" r="340" fill="{p["n"]}" opacity=".55"/>')
    corpo.append(f'<line x1="400" y1="170" x2="400" y2="760" stroke="{p["k"]}" stroke-width="3" '
                 f'stroke-dasharray="3 12" stroke-linecap="round"/>')
    cores = (p["p"], p["a"], p["k"], mix(p["m"], "#ffffff", .25))
    for cy, cor in zip(ys, cores):
        corpo.append(iso_caixa(400, cy, a, 32, cor, esq=.84, dir_=.66))
    corpo.append(f'<g transform="translate(305 28) scale(1.95)">{_nuvem({**p, "m": p["p"]})}</g>')
    # camada 1: servidores
    corpo.append(iso_caixa(335, ys[0] - 8, 42, 28, p["m"]) + iso_caixa(465, ys[0] - 8, 42, 28, p["n"]))
    # camada 2: gateway
    corpo.append(iso_caixa(400, ys[1] - 4, 66, 24, p["m"]))
    corpo.append(f'<circle cx="380" cy="{ys[1] - 2}" r="7" fill="{p["a"]}"/><circle cx="404" cy="{ys[1] - 2}" r="7" fill="{p["l"]}"/>')
    # camada 3: nós de rede (linha atrás dos nós)
    corpo.append(f'<line x1="290" y1="{ys[2]}" x2="510" y2="{ys[2]}" stroke="{p["m"]}" stroke-width="5"/>')
    for x in (290, 400, 510):
        corpo.append(f'<circle cx="{x}" cy="{ys[2]}" r="16" fill="{p["m"]}"/><circle cx="{x}" cy="{ys[2]}" r="6" fill="{p["a"]}"/>')
    # camada 4: sensores com ondas
    for x in (290, 400, 510):
        corpo.append(f'<circle cx="{x}" cy="{ys[3]}" r="14" fill="{p["m"]}"/><circle cx="{x}" cy="{ys[3]}" r="5" fill="{p["a"]}"/>'
                     + arco(x, ys[3], 26, -150, -30, p["l"], 4) + arco(x, ys[3], 38, -150, -30, p["l"], 4))
    corpo.append(faisca(110, 150, 30, p["a"]) + faisca(690, 330, 22, p["k"], 4) + faisca(670, 800, 34, p["a"])
                 + faisca(120, 640, 20, p["k"], 4))
    return _envolve("".join(corpo), 800, 900)


CENAS: dict[str, Callable[[dict], str]] = {"capa-iot": _capa_iot}


def nomes() -> list[str]:
    return sorted([*ICONES, *CENAS])


def gerar(nome: str, tema: Optional[dict] = None) -> str:
    """SVG da ilustração `nome` nas cores do tema. Nome fora da lista levanta BuildError."""
    p = paleta(tema)
    if nome in CENAS:
        return CENAS[nome](p)
    if nome in ICONES:
        return _envolve(ICONES[nome](p))
    raise BuildError(f"ilustração `{nome}` não existe; disponíveis: {', '.join(nomes())}")
