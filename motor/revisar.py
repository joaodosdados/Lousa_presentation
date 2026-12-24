"""Loop crítico: renderiza o deck, acha slides que estouram e pede à IA para encurtá-los.

Depois do `gerar`, o deck é aberto no Chrome (`check.auditar`). Para cada slide com
overflow, o modelo reescreve só aquele slide, mais curto. A reescrita só é aceita se
mantiver o mesmo widget e as mesmas imagens e se for menor que o original; caso
contrário o slide fica como estava. Repete por poucas rodadas e avisa o que sobrou.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Optional

from .build import FRONTMATTER_RE, SLIDE_SEP_RE, BuildError, parse_widget
from .check import ChromeError, auditar
from .llm import LLMError, completar

RODADAS = 2

SYSTEM = """Você reescreve UM slide de aula em Markdown para ele caber na tela sem estourar.
Responda SOMENTE com o Markdown do slide, sem explicação e sem cercas de código.

Regras:
- Mantenha o comentário `<!-- widget: ... -->` da primeira linha, com as mesmas opções.
- Mantenha EXATAMENTE as linhas de imagem (`![...](...)`) e de crédito (`<small class="credit">...`).
- Mantenha as notas `<!-- notes -->...<!-- /notes -->`, se existirem.
- Corte texto: frases mais curtas, menos itens, sem repetir o que o título já diz.
  Preserve a ideia principal e a estrutura que o widget pede.
- Não use `---` e não crie slides novos.
"""

IMAGEM_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


def dividir(texto: str) -> tuple[str, list[str]]:
    """Separa o frontmatter e os slides do `slides.md`, do mesmo jeito que o build."""
    achou = FRONTMATTER_RE.match(texto)
    cabecalho, corpo = (texto[:achou.end()], texto[achou.end():]) if achou else ("", texto)
    return cabecalho, [p.strip() for p in SLIDE_SEP_RE.split(corpo) if p.strip()]


def juntar(cabecalho: str, blocos: list[str]) -> str:
    return cabecalho + "\n---\n\n".join(b + "\n" for b in blocos)


def _limpar(texto: str) -> str:
    texto = texto.strip()
    cerca = re.match(r"^```[a-z]*\n(.*?)\n```$", texto, re.DOTALL)
    return cerca.group(1).strip() if cerca else texto


def aceitavel(antigo: str, novo: str, widget_padrao: str) -> bool:
    """A reescrita mantém widget e imagens, não tem separador de slide e é menor."""
    if not novo or len(novo) >= len(antigo) or SLIDE_SEP_RE.search(novo):
        return False
    if parse_widget(novo, widget_padrao)[:2] != parse_widget(antigo, widget_padrao)[:2]:
        return False
    return IMAGEM_RE.findall(novo) == IMAGEM_RE.findall(antigo) and \
        novo.count('class="credit"') == antigo.count('class="credit"')


def _pedido(bloco: str, descricao: str, item: dict) -> str:
    return (f"Widget: {descricao or 'sem descrição'}\n"
            f"O slide tem {item['clientHeight']} px de altura útil, mas o conteúdo ocupa "
            f"{item['scrollHeight']} px (largura {item['scrollWidth']} de {item['clientWidth']} px): "
            f"corte o suficiente para caber.\n\n"
            f"SLIDE:\n{bloco}\n")


def corrigir(pasta: Path, construir: Callable[[str], Path], config: dict, widgets: dict,
             widget_padrao: str = "default", provedor: Optional[str] = None,
             rodadas: int = RODADAS) -> list[str]:
    """Encurta os slides que estouram. Devolve avisos (vazio quando tudo coube)."""
    caminho = pasta / "slides.md"
    excesso: list[dict] = []
    for rodada in range(rodadas + 1):
        try:
            excesso = auditar(construir(str(pasta)))["overflow"]
        except (ChromeError, BuildError) as exc:
            return [f"revisão automática de layout ignorada: {exc}"]
        if not excesso:
            return []
        if rodada == rodadas:
            break
        cabecalho, blocos = dividir(caminho.read_text(encoding="utf-8"))
        mudou = False
        for item in excesso:
            i = item["slide"] - 1
            if not 0 <= i < len(blocos):
                continue
            descricao = widgets.get(parse_widget(blocos[i], widget_padrao)[0], {}).get("descricao", "")
            print(f"    slide {item['slide']} estoura; pedindo uma versão mais curta…")
            try:
                novo = _limpar(completar(_pedido(blocos[i], descricao, item), SYSTEM, config,
                                         provedor=provedor))
            except LLMError as exc:
                return [f"revisão automática interrompida: {exc}"]
            if aceitavel(blocos[i], novo, widget_padrao):
                blocos[i], mudou = novo, True
        if not mudou:
            break
        caminho.write_text(juntar(cabecalho, blocos), encoding="utf-8")
    return [f"o slide {item['slide']} ainda estoura o espaço; encurte-o à mão" for item in excesso]
