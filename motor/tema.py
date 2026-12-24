"""Tema por deck: cores, fontes e rodapé que o autor (ou a IA) define no slides.md.

O estilo `aula` é neutro e lê tudo de variáveis CSS. O frontmatter do deck pode
trazer, por exemplo:

    tema:
      brand: "#0f62fe"          # cor principal (escura o bastante para texto branco)
      highlight: "#ff832b"      # cor de destaque
      fonte: "IBM Plex Sans"
      rodape: "IBM · Aula 1"

Valores são validados com listas de permissão antes de virar CSS, porque o texto
pode vir de um modelo de IA e nunca deve conseguir injetar CSS ou HTML.
"""
from __future__ import annotations

import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional

from . import fontes

CORES = {
    "brand": "--brand",
    "highlight": "--highlight",
    "brand_deep": "--brand-deep",
    "brand_mid": "--brand-mid",
    "highlight_deep": "--highlight-deep",
    "ink": "--ink",
    "tint": "--tint",
}
COR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FONTE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$")
RODAPE_MAX = 80
FONTES = ("fonte", "fonte_titulo", "fonte_mono")
RESERVA_SANS = 'Inter, "Helvetica Neue", system-ui, sans-serif'
RESERVA_MONO = "ui-monospace, Menlo, Consolas, monospace"


class TemaError(ValueError):
    pass


def _luminancia(cor: str) -> float:
    r, g, b = (int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def validar(tema: dict) -> dict:
    """Devolve só o que é seguro; levanta TemaError no resto."""
    if not isinstance(tema, dict):
        raise TemaError("`tema` precisa ser um mapa (chave: valor)")
    limpo: dict = {}
    for chave, valor in tema.items():
        if chave in CORES:
            if not isinstance(valor, str) or not COR_RE.match(valor):
                raise TemaError(f"tema.{chave}: use cor hexadecimal #rrggbb, recebi {valor!r}")
            limpo[chave] = valor.lower()
        elif chave in FONTES:
            if not isinstance(valor, str) or not FONTE_RE.match(valor):
                raise TemaError(f"tema.{chave}: nome de fonte inválido: {valor!r}")
            limpo[chave] = valor
        elif chave == "rodape":
            texto = re.sub(r"[\x00-\x1f\"'\\<>&{}]", "", str(valor)).strip()
            limpo[chave] = texto[:RODAPE_MAX]
        else:
            raise TemaError(f"tema.{chave}: chave desconhecida; use "
                            f"{', '.join([*CORES, *FONTES, 'rodape'])}")
    return limpo


def _pilha(nome: str, padrao: str) -> str:
    """Valor de font-family: a fonte pedida e as reservas (genérica do catálogo ou `padrao`)."""
    generica = fontes.reserva(nome)
    if generica == "serif":
        return f'"{nome}", Georgia, serif'
    if generica == "monospace":
        return f'"{nome}", ui-monospace, Menlo, Consolas, monospace'
    return f'"{nome}", {padrao}'


def tema_css(tema: Optional[dict]) -> str:
    """CSS que sobrescreve as variáveis do estilo `aula` (vazio se não há tema).

    Fontes do catálogo (`motor/fontes.py`) vão embutidas em `@font-face`.
    """
    if not tema:
        return ""
    tema = validar(tema)
    usadas = dict.fromkeys(fontes.canonico(tema[k]) for k in FONTES if k in tema)
    faces = "".join(fontes.font_face(nome) for nome in usadas if nome)
    linhas = [f"  {CORES[k]}: {v};" for k, v in tema.items() if k in CORES]
    if "highlight" in tema:
        escuro = _luminancia(tema["highlight"]) < 0.179  # ponto em que preto e branco têm o mesmo contraste
        linhas.append(f"  --on-highlight: {'#ffffff' if escuro else '#1b1b1b'};")
    if "fonte" in tema:
        linhas.append(f'  --font: {_pilha(tema["fonte"], RESERVA_SANS)};')
    if "fonte_titulo" in tema:
        linhas.append(f'  --font-title: {_pilha(tema["fonte_titulo"], "var(--font)")};')
    if "fonte_mono" in tema:
        linhas.append(f'  --mono: {_pilha(tema["fonte_mono"], RESERVA_MONO)};')
    if tema.get("rodape"):
        linhas.append(f'  --footer: "{tema["rodape"]}";')
    raiz = ":root {\n" + "\n".join(linhas) + "\n}\n" if linhas else ""
    return faces + raiz


def extrair_pptx(caminho: Path) -> dict:
    """Lê cores e fontes do tema de um .pptx/.potx (só leitura; nada é executado)."""
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    with zipfile.ZipFile(caminho) as zf:
        nomes = sorted(n for n in zf.namelist() if re.match(r"ppt/theme/theme\d+\.xml$", n))
        if not nomes:
            raise TemaError(f"{caminho.name}: nenhum tema encontrado dentro do arquivo")
        if zf.getinfo(nomes[0]).file_size > 2_000_000:
            raise TemaError(f"{caminho.name}: tema grande demais")
        dados = zf.read(nomes[0])
    if b"<!DOCTYPE" in dados or b"<!ENTITY" in dados:
        raise TemaError(f"{caminho.name}: XML com DTD/entidades não é aceito")
    raiz = ET.fromstring(dados)
    cores = {}
    esquema = raiz.find(".//a:clrScheme", ns)
    if esquema is not None:
        for filho in esquema:
            nome = filho.tag.rsplit("}", 1)[-1]
            cor = (filho[0].get("val") or filho[0].get("lastClr")) if len(filho) else None
            if cor and re.match(r"^[0-9A-Fa-f]{6}$", cor):
                cores[nome] = "#" + cor.lower()
    fontes = {}
    for tipo, chave in (("majorFont", "titulos"), ("minorFont", "texto")):
        el = raiz.find(f".//a:{tipo}/a:latin", ns)
        if el is not None and el.get("typeface"):
            fontes[chave] = el.get("typeface")
    return {"cores": cores, "fontes": fontes}
