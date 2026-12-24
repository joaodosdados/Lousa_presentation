#!/usr/bin/env python3
"""Lousa: gera slides de aula em HTML a partir de Markdown.

Comandos:
  python3 lousa.py instalar                       prepara .env e lousa.yaml
  python3 lousa.py gerar "Pedido da aula"         a IA define o tema, escreve o deck e gera o HTML
  python3 lousa.py build  v2/decks/<deck>         Markdown -> HTML (sem IA)
  python3 lousa.py check  v2/decks/<deck>         build + verificação visual no Chrome
"""
from __future__ import annotations

import argparse
import json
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
from imagens import resolver as resolver_imagens  # noqa: E402
from llm import LLMError, carregar_config, carregar_env, gerar  # noqa: E402
from tema import TemaError, extrair_pptx, validar  # noqa: E402

DECKS = V2 / "decks"
NOME_SEGURO = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
EXT_IMAGEM = {".jpg", ".jpeg", ".png", ".svg", ".webp"}
EXT_TEXTO = {".css", ".md", ".txt", ".yaml", ".yml", ".json"}
MAX_ARQUIVO = 5 * 1024 * 1024
MAX_IMAGENS = 30

SYSTEM_TEMA = """Você é um diretor de arte. Com base no pedido do professor, defina a
identidade visual do deck. Responda SOMENTE com YAML, sem explicação e sem cercas:

tema:
  brand: "#rrggbb"          # cor principal
  highlight: "#rrggbb"      # cor de destaque
  fonte: "Nome da família"  # opcional
  fonte_mono: "Nome"        # opcional
  rodape: "texto curto"     # opcional, até 60 caracteres
observacao: "uma frase dizendo em que você se baseou"

Regras:
- Se o pedido citar uma organização (empresa, órgão, universidade), use a identidade
  visual pública dela como você a conhece. Se não tiver certeza, escolha cores
  coerentes com o assunto e diga isso em `observacao`.
- Se houver REFERÊNCIA (cores e fontes extraídas de um modelo enviado ou o texto
  dele), ela vence o seu conhecimento.
- `brand` precisa ser escura o bastante para texto branco por cima.
- `highlight` precisa se distinguir de `brand`.
- Fonte: só o nome da família. Ela só aparece se estiver instalada em quem abrir o HTML.
"""

SYSTEM_SLIDES = """Você é um designer instrucional que escreve slides de aula em Markdown.
Responda SOMENTE com o Markdown dos slides, sem explicação e sem cercas de código.

Formato:
- Não escreva frontmatter (o sistema o adiciona).
- Separe os slides com uma linha contendo apenas `---`.
- Todo slide começa com um comentário de widget: `<!-- widget: nome -->`.
  Opções entram no mesmo comentário: `<!-- widget: stats cols=3 -->`.
- Use só os widgets listados abaixo, com a estrutura que cada um descreve.
- Notas do professor, quando úteis, ficam em `<!-- notes -->...<!-- /notes -->`
  no fim do slide.
- Português do Brasil, frases curtas, um assunto por slide.
- Adapte tom, exemplos e vocabulário ao público e ao contexto do pedido.

Imagens:
{imagens}

Widgets disponíveis:
{widgets}
"""


def _estilo(config: dict, escolhido: str | None) -> dict:
    valor = escolhido or str(config.get("estilo", "aula"))
    return load_style(resolve_style(valor, ROOT))


def _limpar_resposta(texto: str) -> str:
    """Remove cercas ``` ao redor da resposta do modelo."""
    texto = texto.strip()
    cerca = re.match(r"^```[a-z]*\n(.*?)\n```$", texto, re.DOTALL)
    return cerca.group(1).strip() if cerca else texto


def _sem_frontmatter(texto: str) -> str:
    return re.sub(r"^---\s*\n.*?\n---\s*\n", "", texto, count=1, flags=re.DOTALL).strip()


def _ler_referencias(caminhos: list[str]) -> str:
    """Resume os arquivos de referência (modelo .pptx/.potx, CSS, texto) para o diretor de arte."""
    partes = []
    for bruto in caminhos:
        caminho = Path(bruto).expanduser()
        if not caminho.is_file():
            raise TemaError(f"referência não encontrada: {bruto}")
        if caminho.stat().st_size > MAX_ARQUIVO:
            raise TemaError(f"referência grande demais (máx. 5 MB): {caminho.name}")
        sufixo = caminho.suffix.lower()
        if sufixo in (".pptx", ".potx"):
            partes.append(f"[{caminho.name}] tema do PowerPoint: "
                          + json.dumps(extrair_pptx(caminho), ensure_ascii=False))
        elif sufixo in EXT_TEXTO:
            partes.append(f"[{caminho.name}]\n" + caminho.read_text(encoding="utf-8", errors="replace")[:20000])
        else:
            raise TemaError(f"referência `{caminho.name}` não suportada: use .pptx, .potx, .css, "
                            f".md, .txt, .yaml ou .json (imagens: descreva as cores no pedido)")
    return "\n\n".join(partes)


def _copiar_assets(pasta: Path, logo: str | None, imagens: str | None) -> tuple[str | None, list[str]]:
    """Copia a logo e as imagens do professor para assets/. Devolve (nome_da_logo, nomes_das_imagens)."""
    assets = pasta / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    nome_logo = None
    if logo:
        origem = Path(logo).expanduser()
        if origem.suffix.lower() not in EXT_IMAGEM or not origem.is_file() or origem.stat().st_size > MAX_ARQUIVO:
            raise TemaError(f"logo inválida (use jpg, png, svg ou webp com até 5 MB): {logo}")
        nome_logo = "logo" + origem.suffix.lower()
        shutil.copyfile(origem, assets / nome_logo)
    nomes = []
    if imagens:
        origem = Path(imagens).expanduser()
        if not origem.is_dir():
            raise TemaError(f"pasta de imagens não encontrada: {imagens}")
        arquivos = sorted(p for p in origem.iterdir() if p.is_file() and p.suffix.lower() in EXT_IMAGEM
                          and p.stat().st_size <= MAX_ARQUIVO and not p.is_symlink())
        for arquivo in arquivos[:MAX_IMAGENS]:
            nome = re.sub(r"[^A-Za-z0-9._-]+", "-", arquivo.name)
            shutil.copyfile(arquivo, assets / nome)
            nomes.append(nome)
    return nome_logo, nomes


def _definir_tema(pedido: str, referencia: str, config: dict, provedor: str | None) -> tuple[dict, str]:
    """Agente de arte: devolve (tema validado, observação). Em falha, tema vazio e o motivo."""
    entrada = f"Pedido do professor:\n{pedido}\n"
    if referencia:
        entrada += f"\nREFERÊNCIA:\n{referencia}\n"
    bruto = _limpar_resposta(gerar(entrada, SYSTEM_TEMA, config, provedor=provedor))
    try:
        dados = yaml.safe_load(bruto) or {}
        tema = validar(dados.get("tema") or {})
        return tema, str(dados.get("observacao", ""))
    except (yaml.YAMLError, AttributeError, TemaError) as exc:
        return {}, f"o tema sugerido pela IA foi descartado ({exc}); usando as cores padrão"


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
    print('  python3 lousa.py gerar "Aula de introdução a redes para a IBM, 20 slides"')
    return 0


def cmd_gerar(args: argparse.Namespace) -> int:
    carregar_env()
    config = carregar_config()
    estilo = _estilo(config, args.estilo)
    sem_acento = unicodedata.normalize("NFKD", args.pedido).encode("ascii", "ignore").decode()
    nome = args.nome or re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")[:50] or "aula"
    if not NOME_SEGURO.match(nome):
        print("erro: --nome deve usar letras minúsculas, números, - ou _", file=sys.stderr)
        return 1
    pasta = DECKS / nome
    if (pasta / "slides.md").exists() and not args.forcar:
        print(f"erro: {pasta}/slides.md já existe; use --forcar para substituir", file=sys.stderr)
        return 1
    web = bool(config.get("imagens_web", True)) and not args.sem_imagens_web
    provedor = args.provedor or config.get("provedor", "anthropic")

    try:
        referencia = _ler_referencias(args.referencia or [])
        nome_logo, imagens_locais = _copiar_assets(pasta, args.logo, args.imagens)

        print(f"1/2 Definindo o tema visual com {provedor}…")
        tema, observacao = _definir_tema(args.pedido, referencia, config, args.provedor)
        print(f"    tema: {tema or 'padrão'}" + (f"\n    {observacao}" if observacao else ""))

        linhas_img = []
        if nome_logo:
            linhas_img.append(f"- Existe a logo `{nome_logo}`: use `![logo]({nome_logo}){{: .logo}}` no slide de capa.")
        if imagens_locais:
            linhas_img.append("- Imagens do professor em assets (use pelo nome, onde fizerem sentido): "
                              + ", ".join(imagens_locais))
        if web:
            linhas_img.append("- Para ilustrar com foto real, escreva em uma linha própria "
                              "`![descrição](commons:consulta curta em inglês)`; o sistema busca no Wikimedia "
                              "Commons e cria o crédito. Use poucas, só quando a foto ajuda.")
        if not linhas_img:
            linhas_img.append("- Não existem imagens: não use imagens e prefira widgets que não dependem de foto.")
        pedido = f"{args.pedido}\n\nNúmero aproximado de slides: {args.slides}\n"
        widgets = "\n".join(f"- {n}: {w.get('descricao', '')}" for n, w in estilo["widgets"].items())

        print("2/2 Escrevendo os slides… (pode levar alguns minutos)")
        corpo = _sem_frontmatter(_limpar_resposta(
            gerar(pedido, SYSTEM_SLIDES.format(widgets=widgets, imagens="\n".join(linhas_img)),
                  config, provedor=args.provedor)))
    except (LLMError, TemaError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    if not corpo:
        print("erro: o modelo devolveu uma resposta vazia", file=sys.stderr)
        return 1

    avisos: list[str] = []
    if web:
        corpo, avisos = resolver_imagens(corpo, pasta / "assets")

    titulo = args.titulo or (re.search(r"^#{1,2}\s+(.+)$", corpo, re.MULTILINE) or [None, args.pedido[:80]])[1]
    meta = {"titulo": titulo, "lang": "pt-BR", "style": estilo["id"]}
    if tema:
        meta["tema"] = tema
    frontmatter = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
    (pasta / "slides.md").write_text(f"---\n{frontmatter}---\n\n{corpo}\n", encoding="utf-8")
    print(f"✓ Markdown salvo em {pasta / 'slides.md'}")
    for aviso in avisos:
        print(f"! {aviso}", file=sys.stderr)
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

    g = sub.add_parser("gerar", help="a IA define o tema, escreve o deck e gera o HTML")
    g.add_argument("pedido", help="o que você quer, em linguagem natural: tema, público, "
                                  "organização (ex.: IBM, FUNAI), tom, número de slides")
    g.add_argument("--referencia", action="append", metavar="ARQUIVO",
                   help="modelo de exemplo para inferir cores e fontes (.pptx, .potx, .css, .md, "
                        ".txt, .yaml, .json); pode repetir")
    g.add_argument("--logo", help="arquivo da logo (jpg, png, svg ou webp)")
    g.add_argument("--imagens", metavar="PASTA", help="pasta com imagens suas para usar nos slides")
    g.add_argument("--sem-imagens-web", action="store_true",
                   help="não buscar fotos no Wikimedia Commons")
    g.add_argument("--nome", help="nome da pasta do deck (padrão: derivado do pedido)")
    g.add_argument("--titulo", help="título do deck (padrão: o primeiro título dos slides)")
    g.add_argument("--slides", type=int, default=20, help="número aproximado de slides (padrão: 20)")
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
