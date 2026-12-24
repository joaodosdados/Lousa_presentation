#!/usr/bin/env python3
"""Lousa: gera slides de aula em HTML a partir de Markdown.

Comandos:
  python3 lousa.py instalar                       prepara .env e lousa.yaml
  python3 lousa.py gerar "Tema da aula"           a IA escreve o deck e o HTML é gerado
  python3 lousa.py build  v2/decks/<deck>         Markdown -> HTML (sem IA, sem rede)
  python3 lousa.py check  v2/decks/<deck>         build + verificação visual no Chrome
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2 = ROOT / "v2"
sys.path.insert(0, str(V2))

import yaml  # noqa: E402
from build import BuildError, build, load_style, resolve_style  # noqa: E402
from llm import LLMError, carregar_config, carregar_env, gerar  # noqa: E402

DECKS = V2 / "decks"
NOME_SEGURO = re.compile(r"^[a-z0-9][a-z0-9_-]*$")

SYSTEM = """Você é um designer instrucional que escreve slides de aula em Markdown.
Responda SOMENTE com o Markdown dos slides, sem explicação e sem cercas de código.

Formato:
- Não escreva frontmatter (o sistema o adiciona).
- Separe os slides com uma linha contendo apenas `---`.
- Todo slide começa com um comentário de widget: `<!-- widget: nome -->`.
  Opções entram no mesmo comentário: `<!-- widget: stats cols=3 -->`.
- Use só os widgets listados abaixo, com a estrutura que cada um descreve.
- Não use imagens (não existem arquivos de imagem no deck). Prefira widgets que
  não dependem de foto.
- Notas do professor, quando úteis, ficam em `<!-- notes -->...<!-- /notes -->`
  no fim do slide.
- Português do Brasil, frases curtas, um assunto por slide.

Widgets disponíveis:
{widgets}
"""


def _estilo(config: dict, escolhido: str | None) -> dict:
    valor = escolhido or str(config.get("estilo", "minimal"))
    return load_style(resolve_style(valor, ROOT))


def _limpar_resposta(texto: str) -> str:
    """Remove cercas ``` e um frontmatter que o modelo tenha escrito por conta própria."""
    texto = texto.strip()
    cerca = re.match(r"^```[a-z]*\n(.*?)\n```$", texto, re.DOTALL)
    if cerca:
        texto = cerca.group(1).strip()
    return re.sub(r"^---\s*\n.*?\n---\s*\n", "", texto, count=1, flags=re.DOTALL).strip()


def cmd_instalar(_: argparse.Namespace) -> int:
    for exemplo, destino in ((".env.example", ".env"), ("lousa.example.yaml", "lousa.yaml")):
        if (ROOT / destino).exists():
            print(f"= {destino} já existe, mantido")
        else:
            shutil.copyfile(ROOT / exemplo, ROOT / destino)
            print(f"✓ {destino} criado a partir de {exemplo}")
    from check import find_chrome
    print("✓ Chrome/Chromium/Edge encontrado (o comando `check` está disponível)"
          if find_chrome() else
          "! Chrome/Chromium/Edge não encontrado: só o comando `check` precisa dele")
    print("\nPróximo passo: coloque sua chave no .env (ou use `provedor: ollama` em lousa.yaml) e rode:")
    print('  python3 lousa.py gerar "Introdução a redes de computadores"')
    return 0


def cmd_gerar(args: argparse.Namespace) -> int:
    carregar_env()
    config = carregar_config()
    estilo = _estilo(config, args.estilo)
    sem_acento = unicodedata.normalize("NFKD", args.tema).encode("ascii", "ignore").decode()
    nome = args.nome or re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")[:50] or "aula"
    if not NOME_SEGURO.match(nome):
        print("erro: --nome deve usar letras minúsculas, números, - ou _", file=sys.stderr)
        return 1
    pasta = DECKS / nome
    if (pasta / "slides.md").exists() and not args.forcar:
        print(f"erro: {pasta}/slides.md já existe; use --forcar para substituir", file=sys.stderr)
        return 1

    widgets = "\n".join(f"- {n}: {w.get('descricao', '')}" for n, w in estilo["widgets"].items())
    pedido = (f"Tema da aula: {args.tema}\nNúmero aproximado de slides: {args.slides}\n"
              + (f"Público e contexto: {args.publico}\n" if args.publico else ""))
    print(f"Gerando com {args.provedor or config.get('provedor', 'anthropic')}… (pode levar alguns minutos)")
    try:
        corpo = _limpar_resposta(gerar(pedido, SYSTEM.format(widgets=widgets), config,
                                       provedor=args.provedor))
    except LLMError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    if not corpo:
        print("erro: o modelo devolveu uma resposta vazia", file=sys.stderr)
        return 1

    frontmatter = yaml.safe_dump({"titulo": args.tema, "lang": "pt-BR", "style": estilo["id"]},
                                 allow_unicode=True, sort_keys=False)
    (pasta / "assets").mkdir(parents=True, exist_ok=True)
    (pasta / "slides.md").write_text(f"---\n{frontmatter}---\n\n{corpo}\n", encoding="utf-8")
    print(f"✓ Markdown salvo em {pasta / 'slides.md'}")
    try:
        saida = build(str(pasta))
    except BuildError as exc:
        print(f"! o deck foi salvo, mas o build falhou: {exc}\n"
              f"  Corrija o slides.md e rode: python3 lousa.py build {pasta}", file=sys.stderr)
        return 1
    print(f"Abra no navegador: {saida}")
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    try:
        build(args.deck, args.estilo, args.saida)
        return 0
    except BuildError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


def cmd_check(args: argparse.Namespace) -> int:
    comando = [sys.executable, str(V2 / "check.py"), str(Path(args.deck).resolve())]
    if args.estilo:
        comando += ["--style", args.estilo]
    return subprocess.run(comando, cwd=V2).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("instalar", help="cria .env e lousa.yaml a partir dos exemplos") \
        .set_defaults(func=cmd_instalar)

    g = sub.add_parser("gerar", help="a IA escreve o deck e o HTML é gerado")
    g.add_argument("tema", help="tema da aula, entre aspas")
    g.add_argument("--nome", help="nome da pasta do deck (padrão: derivado do tema)")
    g.add_argument("--slides", type=int, default=20, help="número aproximado de slides (padrão: 20)")
    g.add_argument("--publico", help="público e contexto, ex.: 'graduação, 1º semestre'")
    g.add_argument("--estilo", help="estilo em v2/styles/ (padrão: o de lousa.yaml)")
    g.add_argument("--provedor", help="anthropic | openai | google | ollama (padrão: o de lousa.yaml)")
    g.add_argument("--forcar", action="store_true", help="substitui um deck existente")
    g.set_defaults(func=cmd_gerar)

    for nome, func, ajuda in (("build", cmd_build, "Markdown -> HTML"),
                              ("check", cmd_check, "build + verificação visual no Chrome")):
        p = sub.add_parser(nome, help=ajuda)
        p.add_argument("deck", help="pasta do deck (contém slides.md)")
        p.add_argument("--estilo", help="sobrescreve o estilo do deck")
        if nome == "build":
            p.add_argument("--saida", help="caminho do HTML (padrão: v2/output/<deck>.html)")
        p.set_defaults(func=func)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
