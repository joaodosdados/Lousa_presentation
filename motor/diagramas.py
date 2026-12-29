"""Diagramas e fluxogramas (padrão P3): `![alt](diagrama:tipo; descrição)` vira `assets/diag-NN.svg`.

O agente de diagramas devolve SVG; o motor só aceita o que passar pela lista de permissão
de tags e atributos (sem script, sem imagem externa, sem CSS embutido). Sem chave de IA ou
se a resposta for rejeitada, o marcador é removido e o aviso aparece no fim do `gerar`.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as etree
from pathlib import Path

from .llm import LLMError, completar

MARCADOR = re.compile(r"^[ \t]*!\[([^\]]*)\]\(diagrama:([^)\n]+)\)[ \t]*$", re.MULTILINE)
MAX_BYTES = 80 * 1024
MAX_DESCRICAO = 400
TAGS = {"svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon", "defs",
        "marker", "text", "tspan", "lineargradient", "radialgradient", "stop", "title", "desc"}
ATRIBUTOS_PROIBIDOS = {"href", "style", "src", "xlink:href"}

SYSTEM = """Você desenha UM diagrama ou fluxograma didático em SVG para um slide de aula.
Responda SOMENTE com o SVG, sem explicação e sem cercas de código.

Regras:
- Raiz `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1432 560">` (largura 1432, altura até 600).
- Só estas tags: svg, g, path, circle, ellipse, rect, line, polyline, polygon, defs, marker, text,
  tspan, linearGradient, radialGradient, stop, title, desc. Sem script, sem imagem, sem `style`,
  sem `href`, sem filtros, sem fontes externas.
- Texto em `font-family="Inter, Helvetica, Arial, sans-serif"`, tamanho mínimo 22, em português.
- Use só as cores da marca do deck: caixas principais {brand} com texto branco, caixas claras em um tom bem
  claro de {brand} (mistura com branco) com texto #1b1b1b, bordas em {brand}. No máximo UM destaque por
  diagrama, em {highlight}. Não use cinza, azul nem verde.
- Setas com `<marker>` ou `<path>`; cantos arredondados; espaçamento generoso; nada fora do viewBox.
- No máximo 12 caixas ou nós; rótulos curtos. O diagrama deve ser entendido sem o texto do slide.
"""


def limpar(texto: str) -> str:
    texto = texto.strip()
    cerca = re.match(r"^```[a-z]*\n(.*?)\n```$", texto, re.DOTALL)
    return cerca.group(1).strip() if cerca else texto


def svg_seguro(texto: str) -> str | None:
    """SVG validado por lista de permissão, ou None. Mantém `text`, que ícones não usam."""
    if len(texto.encode("utf-8")) > MAX_BYTES:
        return None
    try:
        raiz = etree.fromstring(texto)
    except etree.ParseError:
        return None
    if raiz.tag.rsplit("}", 1)[-1].lower() != "svg" or "viewBox" not in raiz.attrib:
        return None
    for el in raiz.iter():
        el.tag = el.tag.rsplit("}", 1)[-1]
        if el.tag.lower() not in TAGS:
            return None
        for atributo in list(el.attrib):
            nome = atributo.rsplit("}", 1)[-1].lower()
            valor = el.attrib[atributo].lower()
            if nome.startswith("on") or nome in ATRIBUTOS_PROIBIDOS or "javascript:" in valor \
                    or ("url(" in valor and "url(#" not in valor):
                del el.attrib[atributo]
    raiz.attrib.pop("width", None)
    raiz.attrib.pop("height", None)
    raiz.set("xmlns", "http://www.w3.org/2000/svg")
    return etree.tostring(raiz, encoding="unicode")


def resolver(texto: str, assets: Path, config: dict, tema: dict | None = None,
             provedor: str | None = None) -> tuple[str, list[str]]:
    """Gera cada diagrama pedido. Devolve (texto, avisos)."""
    avisos: list[str] = []
    contador = 0
    tema = tema or {}
    system = SYSTEM.replace("{brand}", tema.get("brand") or "#1f4e79").replace(
        "{highlight}", tema.get("highlight") or "#f2a900")

    def troca(m: re.Match) -> str:
        nonlocal contador
        contador += 1
        pedido = re.sub(r"\s+", " ", m.group(2)).strip()[:MAX_DESCRICAO]
        try:
            svg = svg_seguro(limpar(completar(f"Diagrama pedido: {pedido}\nLegenda: {m.group(1)}",
                                              system, config, provedor=provedor)))
        except LLMError as exc:
            avisos.append(f"diagrama {contador} não gerado: {exc}")
            return ""
        if not svg:
            avisos.append(f"diagrama {contador} rejeitado (SVG inválido ou com elementos não permitidos)")
            return ""
        arquivo = f"diag-{contador:02d}.svg"
        assets.mkdir(parents=True, exist_ok=True)
        (assets / arquivo).write_text(svg, encoding="utf-8")
        return f"![{m.group(1)}]({arquivo})"

    return MARCADOR.sub(troca, texto), avisos
