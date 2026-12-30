"""Linha de comando da Lousa (`python3 lousa.py <comando>`)."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .build import BuildError, build
from .check import find_chrome, verificar
from .comum import RAIZ
from .doutor import executar as executar_doutor
from .estilos import ESTILOS_INSTALADOS, import_mcp, install, listar
from .gerar import AULAS, NOME_SEGURO, _professor, gerar_deck
from .llm import carregar_config
from .novo import RespostaInvalida, esqueleto, montar_pedido, nome_da_pasta, perguntar, validar
from .padroes import auditar, resumo
from .pdf import exportar
from .servir import PORTA_PADRAO, servir

DESCRICAO = """Lousa: gera slides de aula em HTML a partir de Markdown.

Comandos:
  doutor                   confere Python, Chrome, chave, lousa.yaml e rede
  instalar                 prepara .env e lousa.yaml
  novo                     assistente: 5 perguntas viram o pedido (ou um esqueleto sem IA)
  gerar "Pedido da aula"   a IA define o tema, escreve o deck e gera o HTML
  servir <deck>            pré-visualização ao vivo no navegador (recarrega ao salvar)
  build <deck>             Markdown -> HTML (sem IA)
  check <deck>             build + verificação visual no Chrome
  padroes <deck>           audita o deck contra os padrões P1-P11 (sem IA, sem rede)
  pdf <deck>               build + PDF (um slide por página, com bookmarks)
  estilo ...               instala estilos de pasta, Git ou bundle MCP
"""


def cmd_instalar(_: argparse.Namespace) -> int:
    for exemplo, destino in ((".env.example", ".env"), ("lousa.example.yaml", "lousa.yaml")):
        if (RAIZ / destino).exists():
            print(f"= {destino} já existe, mantido")
        else:
            shutil.copyfile(RAIZ / exemplo, RAIZ / destino)
            print(f"✓ {destino} criado a partir de {exemplo}")
    print("✓ Chrome/Chromium/Edge encontrado (o comando `check` está disponível)"
          if find_chrome() else
          "! Chrome/Chromium/Edge não encontrado: só o comando `check` precisa dele")
    print("\nPróximo passo: coloque sua chave no .env (ou use `provedor: ollama` em lousa.yaml) e rode:")
    print('  python3 lousa.py gerar "Aula de introdução a redes para a IBM, 20 slides"')
    return 0


def cmd_novo(args: argparse.Namespace) -> int:
    respostas = {k: getattr(args, k) for k in ("tema", "publico", "duracao", "caso", "objetivo")}
    try:
        if not all(respostas[k] for k in ("tema", "publico", "objetivo")):
            print("Vamos montar a aula. Responda em uma linha cada (Ctrl+C para sair).\n")
            respostas = perguntar(respostas)
        resposta = validar(respostas)
    except RespostaInvalida as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    except EOFError:
        print("erro: faltam respostas; use as opções --tema, --publico e --objetivo", file=sys.stderr)
        return 1
    nome = args.nome or nome_da_pasta(resposta["tema"])
    if not NOME_SEGURO.match(nome):
        print("erro: --nome deve usar letras minúsculas, números, - ou _", file=sys.stderr)
        return 1
    pedido = montar_pedido(resposta)
    if args.mostrar_pedido:
        print(pedido)
        return 0
    if not args.sem_ia:
        extra = (["--forcar"] if args.forcar else []) + (["--provedor", args.provedor] if args.provedor else [])
        return gerar_deck(_parser().parse_args(["gerar", pedido, "--nome", nome, *extra]))
    pasta = AULAS / nome
    if (pasta / "slides.md").exists() and not args.forcar:
        print(f"erro: {pasta}/slides.md já existe; use --forcar para substituir", file=sys.stderr)
        return 1
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "slides.md").write_text(esqueleto(resposta, _professor(carregar_config())), encoding="utf-8")
    print(f"✓ Esqueleto criado em {pasta}/slides.md")
    print(f"  Preencha os trechos entre [colchetes] vendo ao vivo:  python3 lousa.py servir {pasta}")
    print("  O `padroes` ainda vai cobrar logo, imagens, diagramas e fontes [S#]: são materiais seus.")
    return 0


def cmd_servir(args: argparse.Namespace) -> int:
    return servir(args)


def cmd_build(args: argparse.Namespace) -> int:
    try:
        build(args.deck, args.estilo, args.saida)
        return 0
    except BuildError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


def cmd_check(args: argparse.Namespace) -> int:
    return verificar(args.deck, args.estilo)


def cmd_pdf(args: argparse.Namespace) -> int:
    return exportar(args.deck, args.estilo, args.saida)


def cmd_padroes(args: argparse.Namespace) -> int:
    caminho = Path(args.deck) / "slides.md"
    if not caminho.is_file():
        print(f"erro: {caminho} não existe", file=sys.stderr)
        return 1
    violacoes = auditar(caminho)
    print(resumo(violacoes) if violacoes else "✓ padrões P1-P11: conforme")
    return 1 if any(x.gravidade == "erro" for x in violacoes) else 0


def cmd_estilo(args: argparse.Namespace) -> int:
    try:
        if args.acao == "instalar":
            install(args.origem, ESTILOS_INSTALADOS, args.forcar)
        elif args.acao == "mcp":
            import_mcp(args.bundle.resolve(), ESTILOS_INSTALADOS, args.forcar)
        else:
            for estilo_id, nome in listar():
                print(f"{estilo_id}\t{nome}")
        return 0
    except (BuildError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lousa.py", description=DESCRICAO,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("instalar", help="cria .env e lousa.yaml a partir dos exemplos") \
        .set_defaults(func=cmd_instalar)
    sub.add_parser("doutor", help="confere o ambiente e diz o que falta") \
        .set_defaults(func=executar_doutor)

    n = sub.add_parser("novo", help="assistente: 5 perguntas viram o pedido do gerar (ou um esqueleto)")
    n.add_argument("--tema", help="tema da aula")
    n.add_argument("--publico", help="curso, semestre e nível da turma")
    n.add_argument("--duracao", help="minutos da aula (padrão 100)")
    n.add_argument("--caso", help="caso condutor (vazio: a IA escolhe)")
    n.add_argument("--objetivo", help="ao final, o aluno consegue...")
    n.add_argument("--nome", help="nome da pasta em aulas/ (padrão: derivado do tema)")
    n.add_argument("--sem-ia", action="store_true", help="só cria o esqueleto do slides.md, sem chamar a IA")
    n.add_argument("--mostrar-pedido", action="store_true", help="só mostra o pedido que iria ao gerar")
    n.add_argument("--provedor", help="anthropic | openai | google | ollama (padrão: o de lousa.yaml)")
    n.add_argument("--forcar", action="store_true", help="substitui um deck existente")
    n.set_defaults(func=cmd_novo)

    s = sub.add_parser("servir", help="pré-visualização ao vivo: recarrega o navegador ao salvar o slides.md")
    s.add_argument("deck", help="pasta do deck (contém slides.md)")
    s.add_argument("--estilo", help="sobrescreve o estilo do deck")
    s.add_argument("--porta", type=int, default=PORTA_PADRAO, help=f"porta local (padrão {PORTA_PADRAO})")
    s.add_argument("--sem-abrir", action="store_true", help="não abrir o navegador sozinho")
    s.set_defaults(func=cmd_servir)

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
    g.add_argument("--sem-revisao", action="store_true",
                   help="não revisar o layout no Chrome (por padrão, a IA encurta slides que estouram)")
    g.add_argument("--imagens-ia", action="store_true",
                   help="gera ilustrações por IA (cobradas pelo provedor; veja imagens_ia em lousa.yaml)")
    g.add_argument("--nome", help="nome da pasta do deck em aulas/ (padrão: derivado do pedido)")
    g.add_argument("--titulo", help="título do deck (padrão: o primeiro título dos slides)")
    g.add_argument("--slides", type=int, help="número aproximado de slides (padrão: o que o pedido "
                                              "disser; se não disser, cerca de 20)")
    g.add_argument("--estilo", help="estilo em estilos/ (padrão: o de lousa.yaml)")
    g.add_argument("--provedor", help="anthropic | openai | google | ollama (padrão: o de lousa.yaml)")
    g.add_argument("--forcar", action="store_true", help="substitui um deck existente")
    g.set_defaults(func=gerar_deck)

    for nome, func, ajuda in (("build", cmd_build, "Markdown -> HTML"),
                              ("check", cmd_check, "build + verificação visual no Chrome"),
                              ("pdf", cmd_pdf, "build + PDF pelo Chrome (um slide por página)")):
        p = sub.add_parser(nome, help=ajuda)
        p.add_argument("deck", help="pasta do deck (contém slides.md)")
        p.add_argument("--estilo", help="sobrescreve o estilo do deck")
        if nome in ("build", "pdf"):
            p.add_argument("--saida", help=f"caminho do {'HTML' if nome == 'build' else 'PDF'} "
                                           f"(padrão: saida/<deck>.{'html' if nome == 'build' else 'pdf'})")
        p.set_defaults(func=func)

    p = sub.add_parser("padroes", help="audita o deck contra os padrões P1-P11")
    p.add_argument("deck", help="pasta do deck (contém slides.md)")
    p.set_defaults(func=cmd_padroes)

    e = sub.add_parser("estilo", help="gerencia estilos instalados em estilos/_instalados/")
    esub = e.add_subparsers(dest="acao", required=True)
    inst = esub.add_parser("instalar", help="instala de uma pasta ou de um repositório Git")
    inst.add_argument("origem")
    mcp = esub.add_parser("mcp", help="importa um bundle JSON no contrato MCP (docs/estilos-mcp.md)")
    mcp.add_argument("bundle", type=Path)
    for p in (inst, mcp):
        p.add_argument("--forcar", action="store_true", help="substitui um estilo já instalado")
    esub.add_parser("listar", help="lista os estilos instalados")
    e.set_defaults(func=cmd_estilo)
    return parser


def main() -> int:
    args = _parser().parse_args()
    return args.func(args)
