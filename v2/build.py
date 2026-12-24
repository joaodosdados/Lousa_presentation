#!/usr/bin/env python3
"""Build mínimo: Markdown + style pack -> HTML standalone."""

from __future__ import annotations

import argparse
import base64
import mimetypes
import re
import sys
import xml.etree.ElementTree as etree
from html import escape
from pathlib import Path
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import markdown
import yaml
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

from tema import TemaError, tema_css


V2_DIR = Path(__file__).resolve().parent
TEMPLATE_FILE = V2_DIR / "template.html"
BUILTIN_STYLES_DIR = V2_DIR / "styles"
INSTALLED_STYLES_DIR = V2_DIR / ".styles"
OUTPUT_DIR = V2_DIR / "output"
ICON_PROVIDERS_FILE = V2_DIR / "icon-providers.yaml"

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
SAFE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$", re.IGNORECASE)
ICON_PART_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$", re.IGNORECASE)
ICON_TOKEN_RE = r"(?<!\\):(tech|icon)\[([a-z0-9][a-z0-9:_-]*)\]"
MAX_ICON_BYTES = 256 * 1024
SAFE_SVG_TAGS = {
    "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline",
    "polygon", "defs", "clippath", "mask", "lineargradient",
    "radialgradient", "stop", "title", "desc",
}


class BuildError(RuntimeError):
    pass


def _local_xml_name(value: str) -> str:
    return value.rsplit("}", 1)[-1] if "}" in value else value


def _safe_svg(svg_text: str, icon_id: str, kind: str, label: str) -> etree.Element:
    """Valida o SVG remoto e o converte em um elemento inline seguro."""
    try:
        root = etree.fromstring(svg_text)
    except etree.ParseError as exc:
        raise BuildError(f"resposta inválida para o ícone `{icon_id}`") from exc
    if _local_xml_name(root.tag).lower() != "svg":
        raise BuildError(f"resposta de `{icon_id}` não é um SVG")

    for element in root.iter():
        tag = _local_xml_name(element.tag)
        if tag.lower() not in SAFE_SVG_TAGS:
            raise BuildError(f"SVG de `{icon_id}` contém elemento não permitido: {tag}")
        element.tag = tag
        for attribute in list(element.attrib):
            local_attribute = _local_xml_name(attribute).lower()
            value = element.attrib[attribute]
            if (
                local_attribute.startswith("on")
                or local_attribute in {"href", "style"}
                or "javascript:" in value.lower()
                or ("url(" in value.lower() and "url(#" not in value.lower())
            ):
                del element.attrib[attribute]

    root.attrib.pop("width", None)
    root.attrib.pop("height", None)
    existing_class = root.attrib.get("class", "").strip()
    root.set("class", f"remote-icon remote-icon--{kind} {existing_class}".strip())
    root.set("width", "1em")
    root.set("height", "1em")
    root.set("role", "img")
    root.set("aria-label", label)
    root.set("focusable", "false")
    root.set("data-icon", icon_id)
    return root


def load_icon_config(path: Path = ICON_PROVIDERS_FILE) -> dict:
    config = _load_yaml(path)
    if config.get("schema") != 1:
        raise BuildError(f"{path}: `schema` precisa ser 1")
    providers = config.get("providers")
    provider_id = str(config.get("default_provider", ""))
    if not isinstance(providers, dict) or provider_id not in providers:
        raise BuildError(f"{path}: `default_provider` não existe em `providers`")
    provider = providers[provider_id]
    endpoints = provider.get("endpoints") if isinstance(provider, dict) else None
    if not isinstance(endpoints, list) or not endpoints:
        raise BuildError(f"{path}: o provedor precisa declarar `endpoints`")
    for endpoint in endpoints:
        if not (
            isinstance(endpoint, str)
            and endpoint.startswith("https://")
            and "{prefix}" in endpoint
            and "{name}" in endpoint
        ):
            raise BuildError(f"{path}: endpoint de ícones inválido: {endpoint}")
    aliases = config.get("aliases", {})
    if not isinstance(aliases, dict):
        raise BuildError(f"{path}: `aliases` precisa ser um objeto")
    return {
        "provider_id": provider_id,
        "endpoints": endpoints,
        "timeout": float(provider.get("timeout_seconds", 8)),
        "aliases": {str(key).lower(): str(value).lower() for key, value in aliases.items()},
    }


class RemoteIconResolver:
    """Busca somente os ícones usados e mantém cache apenas durante o build."""

    def __init__(self, config: dict):
        self.config = config
        self.memory: dict[str, str] = {}

    def _icon_id(self, kind: str, requested: str) -> str:
        requested = requested.lower()
        icon_id = self.config["aliases"].get(requested, requested)
        if ":" not in icon_id:
            prefix = "logos" if kind == "tech" else "material-symbols"
            icon_id = f"{prefix}:{icon_id}"
        prefix, name = icon_id.split(":", 1)
        if not ICON_PART_RE.match(prefix) or not ICON_PART_RE.match(name):
            raise BuildError(f"identificador de ícone inválido: `{requested}`")
        return icon_id

    def fetch(self, kind: str, requested: str) -> etree.Element:
        icon_id = self._icon_id(kind, requested)
        if icon_id not in self.memory:
            prefix, name = icon_id.split(":", 1)
            errors = []
            for endpoint in self.config["endpoints"]:
                url = endpoint.format(prefix=quote(prefix), name=quote(name))
                request = Request(
                    url,
                    headers={
                        "Accept": "image/svg+xml",
                        "User-Agent": "motor-slides-v2/1",
                    },
                )
                try:
                    with urlopen(request, timeout=self.config["timeout"]) as response:
                        payload = response.read(MAX_ICON_BYTES + 1)
                    if len(payload) > MAX_ICON_BYTES:
                        raise BuildError(f"ícone `{icon_id}` excede {MAX_ICON_BYTES} bytes")
                    self.memory[icon_id] = payload.decode("utf-8")
                    break
                except (HTTPError, URLError, TimeoutError, UnicodeDecodeError) as exc:
                    errors.append(f"{url}: {exc}")
            else:
                detail = "; ".join(errors)
                raise BuildError(f"não foi possível buscar `{icon_id}`: {detail}")
        return _safe_svg(self.memory[icon_id], icon_id, kind, requested)


class RemoteIconInlineProcessor(InlineProcessor):
    def __init__(self, pattern: str, resolver: RemoteIconResolver):
        super().__init__(pattern)
        self.resolver = resolver

    def handleMatch(self, match: re.Match, data: str):
        kind, requested = match.group(1).lower(), match.group(2).lower()
        element = self.resolver.fetch(kind, requested)
        return element, match.start(0), match.end(0)


class RemoteIconsExtension(Extension):
    def __init__(self, resolver: RemoteIconResolver):
        super().__init__()
        self.resolver = resolver

    def extendMarkdown(self, md: markdown.Markdown):
        md.inlinePatterns.register(
            RemoteIconInlineProcessor(ICON_TOKEN_RE, self.resolver),
            "remote_icons",
            175,
        )


def parse_frontmatter(source: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(source)
    if not match:
        return {}, source
    return yaml.safe_load(match.group(1)) or {}, source[match.end():]


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _load_yaml(path: Path) -> dict:
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError as exc:
        raise BuildError(f"arquivo obrigatório ausente: {path}") from exc
    except yaml.YAMLError as exc:
        raise BuildError(f"YAML inválido em {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise BuildError(f"{path} precisa conter um objeto YAML")
    return value


def load_style(style_dir: Path) -> dict:
    style_dir = style_dir.resolve()
    manifest = _load_yaml(style_dir / "style.yaml")
    if manifest.get("schema") != 1:
        raise BuildError(f"{style_dir}/style.yaml: `schema` precisa ser 1")

    style_id = str(manifest.get("id", "")).strip()
    if not SAFE_NAME_RE.match(style_id):
        raise BuildError("style.yaml: `id` precisa usar letras, números, _ ou -")

    css_path = (style_dir / str(manifest.get("css", "theme.css"))).resolve()
    widgets_path = (style_dir / str(manifest.get("widgets", "widgets.yaml"))).resolve()
    if not _inside(css_path, style_dir) or not _inside(widgets_path, style_dir):
        raise BuildError("style.yaml não pode apontar para fora do style pack")
    if not css_path.is_file():
        raise BuildError(f"CSS do estilo não encontrado: {css_path}")

    widgets_doc = _load_yaml(widgets_path)
    widgets = widgets_doc.get("widgets")
    if not isinstance(widgets, dict) or not widgets:
        raise BuildError("widgets.yaml precisa declarar `widgets:` com ao menos um item")
    invalid = [name for name in widgets if not SAFE_NAME_RE.match(str(name))]
    if invalid:
        raise BuildError(f"nomes de widget inválidos: {', '.join(map(str, invalid))}")

    default_widget = str(manifest.get("default_widget", "default"))
    if default_widget not in widgets:
        raise BuildError(f"default_widget `{default_widget}` não existe em widgets.yaml")

    return {
        "dir": style_dir,
        "id": style_id,
        "name": str(manifest.get("name", manifest.get("nome", style_id))),
        "manifest": manifest,
        "css_path": css_path,
        "widgets": widgets,
        "default_widget": default_widget,
    }


def resolve_style(value: str, deck_dir: Path) -> Path:
    raw = Path(value).expanduser()
    candidates = []
    if raw.is_absolute():
        candidates.append(raw)
    else:
        candidates.extend([
            (deck_dir / raw),
            (Path.cwd() / raw),
            (BUILTIN_STYLES_DIR / value),
            (INSTALLED_STYLES_DIR / value),
        ])
    for candidate in candidates:
        if (candidate / "style.yaml").is_file():
            return candidate.resolve()
    looked = "\n  - ".join(str(p) for p in candidates)
    raise BuildError(f"estilo `{value}` não encontrado. Procurei em:\n  - {looked}")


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
        if _inside(candidate, root) and candidate.is_file():
            return candidate
    raise BuildError(f"asset não encontrado: {reference}")


def inline_html_images(html: str, asset_roots: list[Path]) -> str:
    def replace(match: re.Match) -> str:
        reference = match.group(2)
        if reference.startswith("data:"):
            return match.group(0)
        path = _resolve_asset(reference, asset_roots)
        return f"{match.group(1)}{_data_uri(path)}{match.group(3)}"

    return HTML_IMAGE_RE.sub(replace, html)


def inline_css_assets(css: str, css_path: Path, style_dir: Path) -> str:
    def replace(match: re.Match) -> str:
        reference = match.group(2).strip()
        if reference.startswith(("data:", "#")):
            return match.group(0)
        path = _resolve_asset(reference, [css_path.parent, style_dir / "assets"])
        return f'url("{_data_uri(path)}")'

    return CSS_URL_RE.sub(replace, css)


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
                 icon_resolver: RemoteIconResolver) -> str:
    widget, options, content = parse_widget(block, style["default_widget"])
    if widget not in style["widgets"]:
        known = ", ".join(style["widgets"].keys())
        raise BuildError(f"slide {number}: widget `{widget}` não existe; disponíveis: {known}")

    notes_match = NOTES_RE.search(content)
    notes = notes_match.group(1).strip() if notes_match else ""
    content = NOTES_RE.sub("", content).strip()
    try:
        body = markdown.markdown(
            content,
            extensions=[
                "tables", "fenced_code", "attr_list", "sane_lists",
                RemoteIconsExtension(icon_resolver),
            ],
        )
    except BuildError as exc:
        raise BuildError(f"slide {number}: {exc}") from exc
    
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
    body = inline_html_images(body, [deck_assets, style["dir"] / "assets"])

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
    slides = [render_slide(block, style, assets_dir, index, icon_resolver)
              for index, block in enumerate(blocks, 1)]

    css_text = style["css_path"].read_text(encoding="utf-8")
    css_text = inline_css_assets(css_text, style["css_path"], style["dir"])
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
        "{{SLIDE_COUNT}}": str(len(slides)),
    }
    result = template
    for key, value in replacements.items():
        result = result.replace(key, value)

    out_path = Path(output).expanduser().resolve() if output else OUTPUT_DIR / f"{deck_dir.name}.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result, encoding="utf-8")
    print(f"✓ {len(slides)} slides · estilo {style['id']} · {out_path}")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", help="pasta que contém slides.md e assets/")
    parser.add_argument("--style", help="id ou caminho de um style pack")
    parser.add_argument("--output", help="caminho do HTML de saída")
    args = parser.parse_args()
    try:
        build(args.deck, args.style, args.output)
        return 0
    except BuildError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
