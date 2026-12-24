"""Ícones remotos (`:tech[python]`, `:icon[prefixo:nome]`) embutidos como SVG seguro.

O SVG é baixado só quando aparece no deck, validado por lista de permissão de tags
e incorporado ao HTML; nada é gravado em disco. Endpoints: dados/icon-providers.yaml.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as etree
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import markdown
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

from .comum import DADOS, BuildError, carregar_yaml

ICON_PROVIDERS_FILE = DADOS / "icon-providers.yaml"
ICON_PART_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$", re.IGNORECASE)
ICON_TOKEN_RE = r"(?<!\\):(tech|icon)\[([a-z0-9][a-z0-9:_-]*)\]"
MAX_ICON_BYTES = 256 * 1024
SAFE_SVG_TAGS = {
    "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline",
    "polygon", "defs", "clippath", "mask", "lineargradient",
    "radialgradient", "stop", "title", "desc",
}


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
    config = carregar_yaml(path)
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
                        "User-Agent": "Lousa-slides/1.0",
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
