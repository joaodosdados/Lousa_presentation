"""Pipeline do `lousa.py gerar`: tema pelo agente de arte, slides pelo agente autor, imagens.

1. Agente de arte  -> `tema` (cores, fontes, rodapé) a partir do pedido e das referências.
2. Agente autor     -> slides.md, usando os widgets do estilo.
3. Imagens          -> logo/fotos do professor + fotos livres do Wikimedia Commons.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml

from . import diagramas, imagens_ia, marcas, padroes, revisar
from .build import BuildError, build
from .check import find_chrome
from .comum import AULAS, RAIZ
from .estilos import load_style, resolve_style
from .fontes import CATALOGO
from .imagens import resolver as resolver_imagens
from .llm import LLMError, carregar_config, carregar_env, completar
from .tema import TemaError, extrair_pptx, validar

NOME_SEGURO = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
EXT_IMAGEM = {".jpg", ".jpeg", ".png", ".svg", ".webp"}
EXT_TEXTO = {".css", ".md", ".txt", ".yaml", ".yml", ".json"}
MAX_ARQUIVO = 5 * 1024 * 1024
MAX_IMAGENS = 30
RODADAS_PADROES = 2

SYSTEM_TEMA = """Você é um diretor de arte. Com base no pedido do professor, defina a
identidade visual do deck. Responda SOMENTE com YAML, sem explicação e sem cercas:

tema:
  brand: "#rrggbb"          # cor principal
  highlight: "#rrggbb"      # cor de destaque
  fonte: "Nome da família"  # opcional
  fonte_titulo: "Nome"      # opcional, só para títulos
  fonte_mono: "Nome"        # opcional
  rodape: "texto curto"     # opcional, até 60 caracteres
direcao_arte: "estilo das imagens"  # opcional, em inglês, uma frase
instituicao: "nome da instituição ou organização para a qual o deck é feito"
observacao: "uma frase dizendo em que você se baseou"

Regras:
- `instituicao`: o nome oficial da instituição do pedido (a logo dela vai na capa). Se o pedido
  não citar nenhuma, infira a mais provável pelo contexto; só deixe vazio se for impossível.
- Se o pedido citar uma organização (empresa, órgão, universidade), use a identidade
  visual pública dela como você a conhece. Se não tiver certeza, escolha cores
  coerentes com o assunto e diga isso em `observacao`.
- Se houver REFERÊNCIA (cores e fontes extraídas de um modelo enviado ou o texto
  dele), ela vence o seu conhecimento.
- `brand` precisa ser escura o bastante para texto branco por cima.
- `highlight` precisa se distinguir de `brand`.
- Fonte: só o nome da família. Prefira UMA destas, que vão embutidas no HTML e aparecem
  em qualquer máquina: {fontes}. Outro nome só aparece se estiver instalada em quem abrir.
  Combine, quando fizer sentido ao tom, uma serifa em `fonte_titulo` com uma sans em `fonte`.
- `direcao_arte`: uma frase em inglês com o estilo visual que TODAS as imagens do deck devem
  seguir (fotografia editorial ou ilustração plana, luz, paleta coerente com `brand` e
  `highlight`, ambiente). Ex.: "editorial photography, soft natural window light, warm
  burgundy and peach palette, shallow depth of field". Sem texto nem marcas na imagem.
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
- Português do Brasil. Um assunto por slide, e o slide fecha um raciocínio sozinho: título-afirmação,
  UMA evidência (diagrama, número, tabela ou 2 a 4 blocos curtos) e uma frase de apoio. Pouco texto
  (25 a 60 palavras visíveis), hierarquia forte; o detalhe vai para as notas do professor.
- Em listas de `cards` e `flow`, use itens compactos (sem linha em branco entre os itens):
  `- ![](ilustra:sensor)` + linha `**Título**` + linha com uma frase. Ícones `ilustra:NOME`
  (sensor, gateway, nuvem, servidor, fabrica, celular, escudo, grafico, atualizar, balanca, banco,
  wifi, relogio, engrenagem, cadeado, alerta, camadas, container, pessoas, documento, sino, local).
- Diagramas largos (`diag-*.svg`) vão em tela cheia (widget `visual`, quando o estilo o tiver), nunca em painel estreito.
- Matemática em LaTeX, SEM o pedido precisar dizer: se o assunto tiver fórmula, equação, cálculo
  (potência, raiz, fração, índice, somatório, integral, matriz, probabilidade), notação científica,
  unidade com expoente (m/s², 10⁶), fórmula química (H₂O) ou expressão/citação em latim, escreva em
  LaTeX: fórmulas no texto entre cifrões simples e em destaque entre cifrões duplos
  (`$E = mc^2$`, `$$x = \\frac{{-b \\pm \\sqrt{{b^2-4ac}}}}{{2a}}$$`, `$\\mathrm{{H_2O}}$`,
  `$3\\times10^8\\ \\mathrm{{m/s}}$`); frase em latim a compor em itálico: `:latim[Per aspera ad astra]`.
  Nunca escreva `x^2`, `H_2O` ou `1e6` em texto puro. Dinheiro (R$ 5, US$ 5) fica como texto.
  Exemplos resolvidos de cálculo levam cada passo em LaTeX.
- Adapte tom, exemplos e vocabulário ao público e ao contexto do pedido.

Imagens:
{imagens}

{padroes}

Widgets disponíveis:
{widgets}
"""

SYSTEM_CORRECAO = """Você revisa um deck de slides que não cumpre alguns padrões obrigatórios.
Receba a lista de VIOLAÇÕES e o DECK inteiro. Devolva o deck COMPLETO corrigido, no mesmo formato
(Markdown com `---` entre slides, `<!-- widget: ... -->` em cada slide), sem explicação e sem cercas.
- Corrija todas as violações: acrescente diagramas, logotipos, fontes, texto de apoio, cenário real,
  imagens ou o slide de Referências onde faltarem. Se o aviso for de texto demais, mova o detalhe para as notas.
- Mantenha o que já está conforme: não remova slides, imagens, créditos nem notas.
- Preserve a estrutura de cada widget.

"""


def _estilo(config: dict, escolhido: str | None) -> dict:
    valor = escolhido or str(config.get("estilo", "aula"))
    return load_style(resolve_style(valor, RAIZ))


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


def _definir_tema(pedido: str, referencia: str, config: dict,
                  provedor: str | None) -> tuple[dict, str, str, str]:
    """Agente de arte: devolve (tema validado, observação, direção de arte, instituição).

    Em falha, tema vazio e o motivo na observação.
    """
    entrada = f"Pedido do professor:\n{pedido}\n"
    if referencia:
        entrada += f"\nREFERÊNCIA:\n{referencia}\n"
    system_tema = SYSTEM_TEMA.replace("{fontes}", ", ".join(CATALOGO))
    bruto = _limpar_resposta(completar(entrada, system_tema, config, provedor=provedor))
    try:
        dados = yaml.safe_load(bruto) or {}
        tema = validar(dados.get("tema") or {})
        return (tema, str(dados.get("observacao", "")),
                imagens_ia.limpar(dados.get("direcao_arte", ""), imagens_ia.MAX_DIRECAO),
                str(dados.get("instituicao") or "").strip()[:60])
    except (yaml.YAMLError, AttributeError, TemaError) as exc:
        return {}, f"o tema sugerido pela IA foi descartado ({exc}); usando as cores padrão", "", ""


def _instrucoes_de_imagem(nome_logo: str | None, imagens_locais: list[str], web: bool,
                          ia: str | None = None) -> str:
    linhas = []
    if nome_logo:
        linhas.append(f"- Existe a logo da instituição `{nome_logo}`: o slide 1 (capa) DEVE usar "
                      f"`![logo]({nome_logo}){{: .logo}}`.")
    linhas.append("- Logotipo de tecnologia, produto, patente ou organização citada: em linha própria "
                  "`![logo NOME](logo:NOME)`; o sistema busca o logotipo (ou cria um selo).")
    linhas.append("- Diagrama ou fluxograma: em linha própria `![o que mostra](diagrama:tipo; elementos "
                  "e relações)`; o sistema desenha o SVG.")
    if imagens_locais:
        linhas.append("- Imagens do professor em assets (use pelo nome, onde fizerem sentido): "
                      + ", ".join(imagens_locais))
    if web:
        linhas.append("- Para ilustrar com foto real, escreva em uma linha própria "
                      "`![descrição](commons:consulta curta em inglês)`; o sistema busca no Wikimedia "
                      "Commons e cria o crédito.")
    if ia:
        linhas.append(ia)
    return "\n".join(linhas)


def _nota(violacoes: list[padroes.Violacao]) -> int:
    return sum(10 if v.gravidade == "erro" else 1 for v in violacoes)


def _conformar(corpo: str, system: str, config: dict, widget_padrao: str,
               provedor: str | None) -> str:
    """Audita os padrões P1-P7 e pede à IA o deck corrigido; só aceita se a nota melhorar."""
    for _ in range(RODADAS_PADROES):
        violacoes = padroes.auditar(corpo, widget_padrao)
        if not violacoes:
            break
        print(f"    {len(violacoes)} pendências nos padrões; pedindo correção…")
        novo = _sem_frontmatter(_limpar_resposta(completar(
            f"VIOLAÇÕES:\n{padroes.resumo(violacoes)}\n\nDECK:\n{corpo}\n",
            SYSTEM_CORRECAO + system, config, provedor=provedor)))
        if not novo or _nota(padroes.auditar(novo, widget_padrao)) >= _nota(violacoes):
            break
        corpo = novo
    return corpo


def _professor(config: dict) -> str:
    """Nome do professor em lousa.yaml (`professor:`): vai ao prompt (capa) e ao `autor` do slides.md."""
    return " ".join(str(config.get("professor") or "").split())[:80]


def gerar_deck(args: argparse.Namespace) -> int:
    carregar_env()
    config = carregar_config()
    estilo = _estilo(config, args.estilo)
    sem_acento = unicodedata.normalize("NFKD", args.pedido).encode("ascii", "ignore").decode()
    nome = args.nome or re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")[:50] or "aula"
    if not NOME_SEGURO.match(nome):
        print("erro: --nome deve usar letras minúsculas, números, - ou _", file=sys.stderr)
        return 1
    pasta = AULAS / nome
    if (pasta / "slides.md").exists() and not args.forcar:
        print(f"erro: {pasta}/slides.md já existe; use --forcar para substituir", file=sys.stderr)
        return 1
    web = bool(config.get("imagens_web", True)) and not args.sem_imagens_web
    ia = imagens_ia.ativo(config, args.imagens_ia)
    provedor = args.provedor or config.get("provedor", "anthropic")
    professor = _professor(config)

    try:
        if ia:
            imagens_ia.validar(config)  # falha antes de qualquer chamada paga
        referencia = _ler_referencias(args.referencia or [])
        nome_logo, imagens_locais = _copiar_assets(pasta, args.logo, args.imagens)

        print(f"1/2 Definindo o tema visual com {provedor}…")
        tema, observacao, direcao, instituicao = _definir_tema(args.pedido, referencia, config, args.provedor)
        print(f"    tema: {tema or 'padrão'}" + (f"\n    {observacao}" if observacao else ""))
        if ia and direcao:
            print(f"    direção de arte das imagens: {direcao}")

        avisos: list[str] = []
        if not nome_logo and instituicao:  # P1: sem logo informada, infere a da instituição
            try:
                nome_logo, real = marcas.obter(instituicao, pasta / "assets", "logo.svg",
                                               tema.get("brand", "#88005b"))
                print(f"    logo de {instituicao}: " + ("encontrada" if real else "selo com o nome"))
                if not real:
                    avisos.append(f"logo de `{instituicao}` não encontrada: usei um selo com o nome; "
                                  "passe a logo oficial com --logo")
            except ValueError as exc:
                avisos.append(str(exc))

        widgets = "\n".join(f"- {n}: {w.get('descricao', '')}" for n, w in estilo["widgets"].items())
        system = SYSTEM_SLIDES.format(
            widgets=widgets, padroes=padroes.texto_do_prompt(),
            imagens=_instrucoes_de_imagem(nome_logo, imagens_locais, web,
                                          imagens_ia.instrucao(config) if ia else None))
        print("2/2 Escrevendo os slides… (pode levar alguns minutos)")
        corpo = _sem_frontmatter(_limpar_resposta(completar(
            f"{args.pedido}\n\n"
            + (f"Professor autor da aula (coloque este nome na capa, no slide 1): {professor}\n" if professor else "")
            + (f"Número aproximado de slides: {args.slides}\n" if args.slides else
               "Se o pedido não disser quantos slides, escolha pela duração: cerca de 1 "
               "slide a cada 2,5 minutos (aula de 105 min ≈ 40 slides). Sem duração, use cerca de 20.\n"),
            system, config, provedor=args.provedor)))
        if corpo:
            corpo = _conformar(corpo, system, config, estilo["default_widget"], args.provedor)
    except (LLMError, TemaError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    if not corpo:
        print("erro: o modelo devolveu uma resposta vazia", file=sys.stderr)
        return 1

    assets = pasta / "assets"
    if web:
        corpo, avisos_web = resolver_imagens(corpo, assets)
        avisos += avisos_web
    corpo, avisos_marcas = marcas.resolver(corpo, assets, (tema or {}).get("brand") or "#1f4e79")
    corpo, avisos_diag = diagramas.resolver(corpo, assets, config, tema, args.provedor)
    avisos += avisos_marcas + avisos_diag
    if ia:
        print("Gerando imagens por IA (cada imagem é cobrada pelo provedor)…")
        corpo, avisos_ia = imagens_ia.resolver(corpo, pasta / "assets", config, direcao)
        avisos += avisos_ia

    titulo = args.titulo or (re.search(r"^#{1,2}\s+(.+)$", corpo, re.MULTILINE) or [None, args.pedido[:80]])[1]
    meta = {"titulo": titulo, "lang": "pt-BR", "style": estilo["id"]}
    if professor:
        meta["autor"] = professor
    if tema:
        meta["tema"] = tema
    if ia and direcao:
        meta["direcao_arte"] = direcao
    frontmatter = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
    (pasta / "slides.md").write_text(f"---\n{frontmatter}---\n\n{corpo}\n", encoding="utf-8")
    print(f"✓ Markdown salvo em {pasta / 'slides.md'}")
    for aviso in avisos:
        print(f"! {aviso}", file=sys.stderr)
    pendencias = padroes.auditar(pasta / "slides.md", estilo["default_widget"])
    if pendencias:
        print("Padrões P1-P7 ainda pendentes (veja docs/padroes-de-geracao.md):", file=sys.stderr)
        print(padroes.resumo(pendencias), file=sys.stderr)
    try:
        saida = build(str(pasta))
    except BuildError as exc:
        print(f"! o deck foi salvo, mas o build falhou: {exc}\n"
              f"  Corrija o slides.md e rode: python3 lousa.py build {pasta}", file=sys.stderr)
        return 1
    if not args.sem_revisao and find_chrome():
        print("Revisando o layout (slides que estouram são encurtados pela IA)…")
        for aviso in revisar.corrigir(pasta, build, config, estilo["widgets"],
                                      estilo["default_widget"], args.provedor):
            print(f"! {aviso}", file=sys.stderr)
    print(f"Abra no navegador: {saida}")
    return 0
