"""Logotipos de tecnologias, organizações e instituições (padrões P1 e P7).

`![logo NOME](logo:NOME)` vira um arquivo `assets/marca-<nome>.svg`. A busca usa só o
Iconify (https://api.iconify.design), nos conjuntos de marcas; o SVG passa por lista de
permissão de tags. Se nada for encontrado ou a rede falhar, o sistema cria um selo com o
nome, de modo que sempre exista uma imagem. A logo da instituição segue o mesmo caminho e
é gravada como `assets/logo.svg`.
"""
from __future__ import annotations

import json
import re
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as etree
from html import escape
from pathlib import Path

from .icones import SAFE_SVG_TAGS, _local_xml_name

HOST = "api.iconify.design"
PREFIXOS = "logos,simple-icons,thesvg-color"
USER_AGENT = "Lousa-slides/1.0 (https://github.com/joaodosdados/Lousa_presentation)"
MAX_BYTES = 256 * 1024
MARCADOR = re.compile(r"^[ \t]*!\[([^\]]*)\]\(logo:([^)\n]+)\)[ \t]*$", re.MULTILINE)
NOME_RE = re.compile(r"^[\w .&+\-/]{1,60}$", re.UNICODE)


def _get(url: str, timeout: int = 8) -> bytes:
    partes = urllib.parse.urlparse(url)
    if partes.scheme != "https" or partes.hostname != HOST:
        raise ValueError("endereço fora da lista permitida")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dados = resp.read(MAX_BYTES + 1)
    if len(dados) > MAX_BYTES:
        raise ValueError("arquivo grande demais")
    return dados


def slug(nome: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")[:40] or "marca"


def svg_seguro(texto: str) -> str | None:
    """Devolve o SVG sem elementos/atributos perigosos, ou None se não for um SVG válido."""
    try:
        raiz = etree.fromstring(texto)
    except etree.ParseError:
        return None
    if _local_xml_name(raiz.tag).lower() != "svg":
        return None
    for el in raiz.iter():
        tag = _local_xml_name(el.tag)
        if tag.lower() not in SAFE_SVG_TAGS:
            return None
        el.tag = tag
        for atributo in list(el.attrib):
            nome = _local_xml_name(atributo).lower()
            valor = el.attrib[atributo].lower()
            if (nome.startswith("on") or nome in {"href", "style"} or "javascript:" in valor
                    or ("url(" in valor and "url(#" not in valor)):
                del el.attrib[atributo]
    if "viewBox" not in raiz.attrib:
        return None
    for chave in ("width", "height"):
        raiz.attrib.pop(chave, None)
    raiz.set("xmlns", "http://www.w3.org/2000/svg")
    return etree.tostring(raiz, encoding="unicode")


def selo(nome: str, cor: str = "#88005b") -> str:
    """Selo textual (SVG) usado quando não existe logotipo: nome da entidade sobre a cor da marca."""
    texto = escape(nome.strip()[:40])
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
        cor = "#88005b"

    largura = max(160, 30 + 24 * len(texto))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} 64" role="img" '
            f'aria-label="{texto}"><rect width="{largura}" height="64" rx="14" fill="{cor}"/>'
            f'<text x="{largura / 2}" y="42" text-anchor="middle" font-family="Inter, Helvetica, '
            f'Arial, sans-serif" font-size="30" font-weight="800" fill="#ffffff">{texto}</text></svg>')


def buscar_logo(nome: str) -> str | None:
    """Procura o logotipo no Iconify; devolve o SVG seguro ou None."""
    consulta = urllib.parse.urlencode({"query": nome, "prefixes": PREFIXOS, "limit": 5})
    try:
        achados = json.loads(_get(f"https://{HOST}/search?{consulta}")).get("icons", [])
        for icone in achados:
            prefixo, _, arquivo = icone.partition(":")
            if not (re.fullmatch(r"[a-z0-9-]+", prefixo) and re.fullmatch(r"[a-z0-9-]+", arquivo)):
                continue
            svg = svg_seguro(_get(f"https://{HOST}/{prefixo}/{arquivo}.svg").decode("utf-8"))
            if svg:
                return svg
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    return None


def obter(nome: str, destino: Path, arquivo: str, cor: str = "#88005b") -> tuple[str, bool]:
    """Grava o logotipo em destino/arquivo. Devolve (arquivo, achou_logotipo_real)."""
    nome = nome.strip()
    if not NOME_RE.match(nome):
        raise ValueError(f"nome de entidade inválido: {nome[:40]!r}")
    svg = buscar_logo(nome)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / arquivo).write_text(svg or selo(nome, cor), encoding="utf-8")
    return arquivo, svg is not None


def resolver(texto: str, assets: Path, cor: str = "#88005b") -> tuple[str, list[str]]:
    """Troca cada `![..](logo:NOME)` por imagem local `marca-<nome>.svg`. Devolve (texto, avisos)."""
    avisos: list[str] = []
    feitos: dict[str, str] = {}

    def troca(m: re.Match) -> str:
        nome = m.group(2).strip()
        chave = slug(nome)
        try:
            if chave not in feitos:
                arquivo, real = obter(nome, assets, f"marca-{chave}.svg", cor)
                feitos[chave] = arquivo
                if not real:
                    avisos.append(f"logotipo de `{nome}` não encontrado: usei um selo com o nome")
        except ValueError as exc:
            avisos.append(str(exc))
            return ""
        return f"![{m.group(1) or 'logo ' + nome}]({feitos[chave]})"

    return MARCADOR.sub(troca, texto), avisos
