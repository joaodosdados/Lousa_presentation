"""Fórmulas em LaTeX: `$...$`, `$$...$$`, `\\(...\\)`, `\\[...\\]` e `:latim[texto]`.

O Markdown estraga `_`, `*` e `\\`, então o build troca cada fórmula por um marcador antes do
Markdown (`proteger`) e devolve um `<span class="math">` depois (`restaurar`). O KaTeX
(`motor/dados/katex/`, licença MIT) é embutido no HTML só quando o deck tem fórmula e desenha
tudo no navegador, offline. Código (``` e `crase`) nunca é tocado.
"""
from __future__ import annotations

import base64
import re
from html import escape

from .comum import DADOS

KATEX = DADOS / "katex"
MARCADOR = "zzlousamath{}zz"
MARCADOR_RE = re.compile(r"zzlousamath(\d+)zz")
CODIGO_RE = re.compile(r"(```.*?```|~~~.*?~~~|`[^`\n]+`)", re.DOTALL)
# Ordem importa: `$$` antes de `$`. O `$` de abertura não pode vir colado a uma letra ou número
# (assim `US$ 5` e `R$ 10` seguem como texto), nem ser seguido de espaço; o de fechamento não
# pode vir depois de espaço nem antes de dígito.
BLOCO_RE = re.compile(r"\$\$(.+?)\$\$|\\\[(.+?)\\\]", re.DOTALL)
LINHA_RE = re.compile(
    r"\\\((.+?)\\\)"
    r"|(?<![\w\\$])\$(?=[^\s$])((?:\\.|[^$\\\n])+?)(?<=[^\s\\])\$(?![\d$])")
LATIM_RE = re.compile(r":latim\[([^\]\n]+)\]")
ESCAPES_TEX = {"\\": "", "{": "", "}": "", "%": r"\%", "&": r"\&", "#": r"\#", "_": r"\_", "$": r"\$"}


def _tex_latim(texto: str) -> str:
    """Frase em latim (ou qualquer citação) em itálico de LaTeX, com os caracteres especiais neutralizados."""
    limpo = "".join(ESCAPES_TEX.get(c, c) for c in texto.strip())
    return rf"\textit{{{limpo}}}"


def proteger(texto: str) -> tuple[str, list[tuple[str, bool]]]:
    """Troca cada fórmula por um marcador. Devolve (texto, [(tex, em_bloco), ...])."""
    achadas: list[tuple[str, bool]] = []

    def guardar(tex: str, bloco: bool) -> str:
        achadas.append((tex.strip(), bloco))
        return MARCADOR.format(len(achadas) - 1)

    partes = CODIGO_RE.split(texto)
    for i in range(0, len(partes), 2):  # índices pares = fora de código
        parte = BLOCO_RE.sub(lambda m: guardar(m.group(1) or m.group(2), True), partes[i])
        parte = LINHA_RE.sub(lambda m: guardar(m.group(1) or m.group(2), False), parte)
        parte = LATIM_RE.sub(lambda m: guardar(_tex_latim(m.group(1)), False), parte)
        partes[i] = parte.replace(r"\$", "&#36;")
    return "".join(partes), achadas


def restaurar(html: str, achadas: list[tuple[str, bool]]) -> str:
    """Troca os marcadores por `<span class="math">`; o texto cru serve de reserva se o JS não rodar."""
    def voltar(m: re.Match) -> str:
        tex, bloco = achadas[int(m.group(1))]
        tex_html = escape(tex, quote=True)
        return f'<span class="math" data-display="{int(bloco)}" data-tex="{tex_html}">{tex_html}</span>'

    return MARCADOR_RE.sub(voltar, html)


def _css_com_fontes() -> str:
    css = (KATEX / "katex.min.css").read_text(encoding="utf-8")

    def embutir(m: re.Match) -> str:
        dados = (KATEX / m.group(1)).read_bytes()
        return f"url(data:font/woff2;base64,{base64.b64encode(dados).decode('ascii')})"

    css = re.sub(r"url\((fonts/[A-Za-z0-9_-]+\.woff2)\)", embutir, css)
    return css + (
        "\n.math[data-display=\"1\"] { display: block; text-align: center; margin: .4em 0; }"
        "\n.math .katex { font-size: 1.1em; }"
        "\n.math .katex-display { margin: 0; }"
    )


def css_e_script(achadas: bool) -> tuple[str, str]:
    """(css, bloco_de_script) a acrescentar ao HTML; vazios quando o deck não tem fórmula."""
    if not achadas:
        return "", ""
    js = (KATEX / "katex.min.js").read_text(encoding="utf-8")
    desenhar = (
        "document.querySelectorAll('.math').forEach(function (el) {"
        " try { katex.render(el.dataset.tex, el, {displayMode: el.dataset.display === '1',"
        " throwOnError: false, strict: false, trust: false}); } catch (e) {} });"
    )
    return _css_com_fontes(), f"<script>{js}</script>\n  <script>{desenhar}</script>"
