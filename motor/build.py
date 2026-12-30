"""Build: Markdown + style pack + tema -> um HTML standalone (funciona offline)."""
from __future__ import annotations

import base64
import mimetypes
import re
import xml.etree.ElementTree as etree
from html import escape
from pathlib import Path
from typing import Optional

import markdown
import yaml

from . import fontes, formulas, ilustra
from .comum import DADOS, SAFE_NAME_RE, SAIDA, BuildError, dentro_de
from .estilos import load_style, resolve_style
from .icones import (ICON_TOKEN_RE, RemoteIconResolver, RemoteIconsExtension,
                     load_icon_config)
from .tema import TemaError, tema_css

TEMPLATE_FILE = DADOS / "template.html"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
SLIDE_SEP_RE = re.compile(r"^---\s*$", re.MULTILINE)
WIDGET_RE = re.compile(
    r"^\s*<!--\s*widget:\s*([a-z0-9_-]+)(.*?)-->\s*",
    re.IGNORECASE | re.DOTALL,
)
OPTION_RE = re.compile(
    r'([a-z0-9_-]+)=("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|\S+)',
    re.IGNORECASE,
)
NOTES_RE = re.compile(r"<!--\s*notes\s*-->(.*?)<!--\s*/notes\s*-->", re.DOTALL)
HTML_IMAGE_RE = re.compile(r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])', re.IGNORECASE)
CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)([^)'\"]+)\1\s*\)", re.IGNORECASE)


def parse_frontmatter(source: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(source)
    if not match:
        return {}, source
    return yaml.safe_load(match.group(1)) or {}, source[match.end():]


def _data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _resolve_asset(reference: str, roots: list[Path]) -> Path:
    clean = reference.split("?", 1)[0].split("#", 1)[0]
    if clean.startswith(("data:", "#")):
        raise BuildError("referência já embutida")
    if clean.startswith(("http://", "https://", "//")):
        raise BuildError(f"asset remoto não é permitido em build offline: {reference}")

    for root in roots:
        root = root.resolve()
        candidate = (root / clean).resolve()
        if dentro_de(candidate, root) and candidate.is_file():
            return candidate
    raise BuildError(f"asset não encontrado: {reference}")


SVG_ABRE_RE = re.compile(r"<svg\b[^>]*>", re.IGNORECASE)


def _svg_com_fontes(path: Path, tema: Optional[dict]) -> Optional[str]:
    """data URI de um SVG com texto, levando as fontes do tema dentro dele.

    SVG usado em <img> não enxerga as fontes da página; sem isto o texto dos diagramas
    cairia em Helvetica. Devolve None quando não há o que embutir."""
    if path.suffix.lower() != ".svg" or not tema:
        return None
    texto = path.read_text(encoding="utf-8")
    nomes = dict.fromkeys(fontes.canonico(str(tema[k])) for k in ("fonte", "fonte_titulo") if k in tema)
    faces = "".join(fontes.font_face(n) for n in nomes if n)
    abertura = SVG_ABRE_RE.search(texto)
    if "<text" not in texto or not faces or not abertura:
        return None
    texto = texto[:abertura.end()] + f"<style>{faces}</style>" + texto[abertura.end():]
    return "data:image/svg+xml;base64," + base64.b64encode(texto.encode("utf-8")).decode("ascii")


def inline_html_images(html: str, asset_roots: list[Path], tema: Optional[dict] = None) -> str:
    def replace(match: re.Match) -> str:
        reference = match.group(2)
        if reference.startswith("data:"):
            return match.group(0)
        if reference.startswith("ilustra:"):
            svg = ilustra.gerar(reference.split(":", 1)[1].strip(), tema)
            encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
            return f"{match.group(1)}data:image/svg+xml;base64,{encoded}{match.group(3)}"
        path = _resolve_asset(reference, asset_roots)
        return f"{match.group(1)}{_svg_com_fontes(path, tema) or _data_uri(path)}{match.group(3)}"

    return HTML_IMAGE_RE.sub(replace, html)


def inline_css_assets(css: str, css_path: Path, style_dir: Path) -> str:
    def replace(match: re.Match) -> str:
        reference = match.group(2).strip()
        if reference.startswith(("data:", "#")):
            return match.group(0)
        path = _resolve_asset(reference, [css_path.parent, style_dir / "assets"])
        return f'url("{_data_uri(path)}")'

    return CSS_URL_RE.sub(replace, css)


def separar_citacoes(texto: str) -> str:
    """Python-Markdown funde blockquotes separados só por linha em branco; os decks esperam
    blocos distintos (`> ...` + linha em branco + `> ...`). Um comentário HTML entre eles os separa."""
    saida: list[str] = []
    em_codigo = em_citacao = apos_branco = False
    for linha in texto.split("\n"):
        if linha.lstrip().startswith(("```", "~~~")):
            em_codigo = not em_codigo
        eh_citacao = not em_codigo and re.match(r" {0,3}>", linha) is not None
        if eh_citacao:
            if apos_branco and em_citacao:
                saida.extend(["<!-- -->", ""])
            em_citacao = True
        elif linha.strip() and apos_branco:
            em_citacao = False
        apos_branco = not linha.strip()
        saida.append(linha)
    return "\n".join(saida)


def parse_widget(block: str, default_widget: str) -> tuple[str, dict, str]:
    match = WIDGET_RE.match(block)
    if not match:
        return default_widget, {}, block.strip()
    widget = match.group(1).lower()
    options = {
        option.group(1).lower(): option.group(2).strip("\"'")
        for option in OPTION_RE.finditer(match.group(2) or "")
    }
    return widget, options, block[match.end():].strip()


def render_slide(block: str, style: dict, deck_assets: Path, number: int,
                 icon_resolver: RemoteIconResolver, tema: Optional[dict] = None,
                 achadas: Optional[list] = None) -> str:
    """`achadas`, se dada, recebe as fórmulas LaTeX do slide (o build usa para embutir o KaTeX)."""
    widget, options, content = parse_widget(block, style["default_widget"])
    if widget not in style["widgets"]:
        known = ", ".join(style["widgets"].keys())
        raise BuildError(f"slide {number}: widget `{widget}` não existe; disponíveis: {known}")

    notes_match = NOTES_RE.search(content)
    notes = notes_match.group(1).strip() if notes_match else ""
    content = NOTES_RE.sub("", content).strip()
    content, formulas_do_slide = formulas.proteger(content)
    if achadas is not None:
        achadas.extend(formulas_do_slide)
    try:
        body = markdown.markdown(
            separar_citacoes(content),
            extensions=[
                "tables", "fenced_code", "attr_list", "sane_lists",
                RemoteIconsExtension(icon_resolver),
            ],
        )
    except BuildError as exc:
        raise BuildError(f"slide {number}: {exc}") from exc
    body = formulas.restaurar(body, formulas_do_slide)

    # Resolve ícones remanescentes em blocos HTML brutos, sem tocar em código
    def _replace_icon(m: re.Match) -> str:
        k, req = m.group(1).lower(), m.group(2).lower()
        elem = icon_resolver.fetch(k, req)
        return etree.tostring(elem, encoding="unicode")
    parts = re.split(r"(<pre\b.*?</pre>|<code\b.*?</code>)", body, flags=re.S)
    body = "".join(
        part if index % 2 else re.sub(ICON_TOKEN_RE, _replace_icon, part)
        for index, part in enumerate(parts)
    )
    body = inline_html_images(body, [deck_assets, style["dir"] / "assets"], tema)

    attrs = {
        "class": "slide",
        "data-widget": widget,
        "data-style": style["id"],
        "data-slide": str(number),
    }
    for key, value in options.items():
        if SAFE_NAME_RE.match(key):
            attrs[f"data-{key}"] = value
    attrs_html = " ".join(f'{key}="{escape(value, quote=True)}"' for key, value in attrs.items())
    notes_html = (
        f'<aside class="speaker-notes">{markdown.markdown(notes)}</aside>'
        if notes else ""
    )
    return f"<section {attrs_html}>\n{body}\n{notes_html}\n</section>"


def build(deck_value: str, style_override: Optional[str] = None,
          output: Optional[str] = None) -> Path:
    deck_dir = Path(deck_value).expanduser().resolve()
    slides_path = deck_dir / "slides.md"
    if not slides_path.is_file():
        raise BuildError(f"slides.md não encontrado em {deck_dir}")

    meta, body = parse_frontmatter(slides_path.read_text(encoding="utf-8"))
    style_value = style_override or str(meta.get("style", "minimal"))
    style = load_style(resolve_style(style_value, deck_dir))
    icon_resolver = RemoteIconResolver(load_icon_config())
    blocks = [part.strip() for part in SLIDE_SEP_RE.split(body) if part.strip()]
    if not blocks:
        raise BuildError("o deck não contém slides")

    assets_dir = deck_dir / "assets"
    achadas: list = []
    slides = [render_slide(block, style, assets_dir, index, icon_resolver, meta.get("tema"), achadas)
              for index, block in enumerate(blocks, 1)]

    css_text = style["css_path"].read_text(encoding="utf-8")
    css_text = inline_css_assets(css_text, style["css_path"], style["dir"])
    css_math, script_math = formulas.css_e_script(bool(achadas))
    css_text += "\n" + css_math
    try:
        css_text += "\n" + tema_css(meta.get("tema"))
    except TemaError as exc:
        raise BuildError(str(exc)) from exc
    template = TEMPLATE_FILE.read_text(encoding="utf-8")
    replacements = {
        "{{LANG}}": escape(str(meta.get("lang", "pt-BR")), quote=True),
        "{{TITLE}}": escape(str(meta.get("titulo", deck_dir.name))),
        "{{STYLE_ID}}": escape(style["id"], quote=True),
        "{{STYLE_NAME}}": escape(style["name"], quote=True),
        "{{STYLE_CSS}}": css_text,
        "{{SLIDES}}": "\n".join(slides),
        "{{MATH_SCRIPT}}": script_math,
        "{{SLIDE_COUNT}}": str(len(slides)),
    }
    result = template
    for key, value in replacements.items():
        result = result.replace(key, value)

    out_path = Path(output).expanduser().resolve() if output else SAIDA / f"{deck_dir.name}.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result, encoding="utf-8")
    print(f"✓ {len(slides)} slides · estilo {style['id']} · {out_path}")
    return out_path
