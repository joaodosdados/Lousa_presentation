"""Padrões obrigatórios dos decks: o prompt do autor e a auditoria saem das mesmas regras.

Regras (docs/padroes-de-geracao.md e docs/didatica-de-slides.md):
  P1 logo       a capa tem a logo da instituição (informada pelo usuário ou inferida).
  P2 imagens    mínimo de 5 imagens em 20 slides (proporcional); alvo de 10 a 15 em 20.
  P3 diagramas  conceitos, metodologias e literatura vêm com diagrama ou fluxograma.
  P4 fontes     texto com citações e fontes, mais um slide de Referências.
  P5 cenário    a partir de 20 slides, ao menos um cenário real e realista para analisar.
  P6 apoio      slides de conteúdo têm texto de apoio visível, não só título e tópicos.
  P7 marcas     toda tecnologia, patente ou organização citada aparece com logotipo/imagem.
  P8 autônomo   cada slide fecha um raciocínio: título-afirmação e notas do professor detalhadas.
  P9 exemplo    conceitos vêm com exemplo concreto, com números e unidades.
  P10 verificar erro comum e pergunta de verificação (múltipla escolha) ao longo da aula.
  P11 atividade a prática só cobra o que foi ensinado: pré-requisitos, dados, critérios, níveis e gabarito.

Convenção de nomes dos arquivos em assets/: `logo.*` (instituição), `marca-*` (logotipo de
tecnologia/organização), `diag-*` (diagrama ou fluxograma); o resto é foto.
Só biblioteca padrão e os módulos do próprio projeto.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from .build import NOTES_RE, parse_widget
from .revisar import dividir

IMG_RE = re.compile(r"!\[([^\]]*)\]\(((?:commons|logo|diagrama|ia):[^)\n]+|[^)\s]+)[^)]*\)(\{:[^}]*\})?")
ICONE_RE = re.compile(r"(?<!\\):(?:tech|icon)\[([a-z0-9][a-z0-9:_-]*)\]", re.IGNORECASE)
KICKER_RE = re.compile(r'kicker="([^"]*)"')
COMENTARIO_RE = re.compile(r"<!--.*?-->", re.DOTALL)
CREDITO_RE = re.compile(r"<small[^>]*>.*?</small>", re.DOTALL | re.IGNORECASE)
CITACAO_RE = re.compile(
    r"Fontes?:|Refer[eê]ncias?:|\([A-ZÀ-Ú][^()]{1,60}?,? (?:19|20)\d{2}\)|\bet al\.?|\bRFC \d{3,5}\b|"
    r"\bISO/IEC \d+|\bIEEE \d{3}|\bNBR \d+")
CENARIO_RE = re.compile(r"cen[aá]rio|estudo de caso|caso real", re.IGNORECASE)
REFERENCIAS_RE = re.compile(r"refer[eê]ncias|bibliografia", re.IGNORECASE)
CONCEITO_RE = re.compile(r"conceito|metodologia|m[eé]todo|modelo|arquitetura|processo|framework|"
                         r"fluxo|ciclo|pilha|camadas", re.IGNORECASE)
ENTIDADE_RE = re.compile(r"\b(?:[A-Z]{2,}[A-Za-z0-9\-]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*)\b")
# Siglas genéricas que não são marca, produto nem organização.
SIGLAS_GENERICAS = {
    "KB", "MB", "GB", "TB",
    "IOT", "TCP", "UDP", "IP", "IPV4", "IPV6", "DNS", "JSON", "RFC", "ADC", "GPIO", "MTU", "UART",
    "PBL", "RAM", "CPU", "GPS", "LED", "OTA", "TLS", "MAC", "ISO", "IEC", "MHZ", "GHZ", "KBPS",
    "MBPS", "GBPS", "KHZ", "NBR", "SIM", "API", "SQL", "USB", "DVR", "DVRS", "PDF", "HTML", "ARA",
    "ARA0058", "MSC", "PHD", "SM1", "SM2", "APS",
}
SEM_TEXTO_DE_APOIO = {"cover", "chapter", "hero", "quote", "agenda"}
MIN_APOIO = 120
MIN_APOIO_VISUAL = 50
MAX_PALAVRAS = 90
MIN_PALAVRAS_TITULO = 6
MIN_NOTAS = 250
NUMERO_RE = re.compile(r"\d+(?:[.,]\d+)?")
EXEMPLO_RE = re.compile(r"exemplo", re.IGNORECASE)
ERRO_COMUM_RE = re.compile(r"erro comum|equ[ií]voco comum|armadilha", re.IGNORECASE)
VERIFICACAO_RE = re.compile(r"verifica[cç][aã]o|quiz|kahoot|vota[cç][aã]o", re.IGNORECASE)
ATIVIDADE_RE = re.compile(r"atividade|an[aá]lise em grupo|pr[aá]tica (?:guiada|em grupo|aut[oô]noma)|desafio",
                          re.IGNORECASE)
PREREQUISITO_RE = re.compile(r"pr[eé]-?requisitos?|voc[eê] j[aá] viu|j[aá] vimos", re.IGNORECASE)
DADOS_RE = re.compile(r"\bdados\b", re.IGNORECASE)
CRITERIOS_RE = re.compile(r"crit[eé]rios?|\bpontos?\b|rubrica", re.IGNORECASE)
NIVEL_RE = re.compile(r"n[ií]vel\s*[123]", re.IGNORECASE)
GABARITO_RE = re.compile(r"gabarito|respostas? esperadas?", re.IGNORECASE)
ALTERNATIVAS_RE = re.compile(r"\bA\)[\s\S]*\bB\)")


@dataclass(frozen=True)
class Violacao:
    regra: str
    gravidade: str  # "erro" | "aviso"
    mensagem: str
    slide: int | None = None

    def __str__(self) -> str:
        onde = f"slide {self.slide}: " if self.slide else ""
        return f"[{self.regra}] {onde}{self.mensagem}"


def metas(n: int) -> dict:
    """Quantidades mínimas e alvo para um deck de `n` slides."""
    return {
        "imagens_min": max(5, math.ceil(n / 4)),
        "imagens_alvo": (round(n * 0.5), round(n * 0.75)),
        "diagramas_min": max(2, math.ceil(n / 6)),
        "fontes_min": math.ceil(n / 3),
        "cenario": n >= 20,
        "marcas_min": max(3, math.ceil(n / 5)),
        "exemplos_min": max(1, n // 10) if n >= 12 else 0,
        "verificacao": n >= 15,
    }


def texto_do_prompt() -> str:
    """Bloco de regras inserido no prompt do agente autor."""
    return """PADRÕES OBRIGATÓRIOS (siga à risca; o sistema audita o resultado e pede correção):
P1. Slide 1 (capa) com a logo da instituição: `![logo](logo.svg){: .logo}` (o nome do arquivo
    é o informado na seção Imagens). A instituição vem do pedido; se não vier, infira.
P2. Imagens: no mínimo 5 em 20 slides (proporcional ao total), idealmente 10 a 15 em 20,
    espalhadas, complementando cada assunto. Fotos: `![descrição](commons:consulta em inglês)`.
P3. Todo slide que explica conceito, metodologia, modelo ou informação da literatura leva um
    diagrama ou fluxograma: `![descrição do que o diagrama mostra](diagrama:tipo; elementos e
    relações em uma frase)`. Tipos: fluxograma, pilha, ciclo, comparação, linha do tempo, mapa.
    Use pelo menos 1 diagrama para cada 6 slides.
P4. Texto com citações e fontes: afirmações de literatura levam `(Autor, ano)` no texto ou
    `<small class="credit">Fonte: ...</small>`; pelo menos 1 em cada 3 slides cita fonte.
    Termine com um slide `Referências`. Nunca invente fonte; se não tem certeza, omita o número.
P5. Com 20 slides ou mais, inclua pelo menos 1 cenário real e realista para a turma analisar
    (kicker="Cenário real"): contexto, dados plausíveis, e uma pergunta de análise terminada em `?`.
P6. Pouco texto, hierarquia forte: cada slide de conteúdo tem título, uma evidência (diagrama,
    número, tabela ou 2 a 4 blocos curtos) e uma frase de apoio. O detalhe vai para as notas.
    Exceções: capa, capítulo, gancho, citação, agenda.
P7. Toda tecnologia, patente, produto ou organização citada ganha logotipo ou imagem na
    primeira menção: `![logo NOME](logo:NOME)` (ou `:tech[nome]` inline). O sistema busca o
    logotipo e, se não achar, cria um selo com o nome. Para patente, use o logo do titular
    e escreva o número da patente no texto.
P8. Cada slide fecha um raciocínio sozinho (quem lê só aquele slide entende). Título = afirmação
    completa com verbo (6 a 16 palavras). Anatomia: título-afirmação, evidência (diagrama, tabela ou
    número em destaque), uma frase do porquê e, quando couber, exemplo com números. Texto visível
    de 25 a 60 palavras (nunca mais de 90); notas do professor com 80 a 200 palavras (o que dizer,
    a pergunta a fazer e a resposta esperada). Defina todo termo novo no slide em que ele aparece
    pela primeira vez.
P9. Todo conceito tem um exemplo concreto com pelo menos 2 números e unidades (ex.: "12 000
    sensores × 1 mensagem/min = 17,3 milhões de mensagens/dia"). Resolva o exemplo passo a
    passo ANTES de qualquer exercício do mesmo tipo. Para cada 10 slides, ao menos 1 exemplo
    resolvido: bloco `> **Exemplo resolvido**` com `{: .ex}`.
P10. Mostre também o contraexemplo: ao menos 1 slide com bloco `> **Erro comum**` (`{: .erro}`).
    Após cada bloco de conceito (no máximo 20 minutos de exposição seguidos) vem uma verificação:
    pergunta de múltipla escolha com alternativas `A) … B) … C) … D) …`, distratores plausíveis e,
    nas notas, o gabarito com o porquê de cada erro.
P11. Atividade, prática e debate só cobram o que a aula já ensinou. O slide da atividade traz:
    **Pré-requisitos** (nº dos slides onde cada coisa foi ensinada), **Dados** (todos os valores de
    entrada, tabelas e fórmulas no enunciado), **Critérios** com pontos, e três **Níveis**:
    Nível 1 guiado (exemplo parecido já resolvido, 2 a 3 lacunas), Nível 2 adaptado (mesma
    estrutura, dados novos e uma variação) e Nível 3 autônomo (decidir e justificar). Nas notas,
    o **Gabarito** (valores ou lista curta) e os erros esperados. Uma dificuldade nova por vez;
    a atividade se resolve com pelo menos 70% do que foi ensinado. Nunca peça para escolher entre
    opções que a aula não apresentou.

ESTRUTURA DA AULA (siga, mudando só os assuntos):
 gancho com caso real e número surpreendente (5 min) → objetivos e recuperação do que veio antes
 (5 min) → ciclo por conceito (definição → diagrama → exemplo resolvido com números → erro comum →
 verificação) em blocos de até 20 min → prática guiada com lacunas → prática em grupo (Níveis 1 a 3)
 → debriefing com a resposta esperada → ticket de saída → fechamento que retoma o gancho e aponta a
 próxima aula. Sem número de slides no pedido, use cerca de 1 slide a cada 2,5 minutos de aula.

CORES: o tema é claro e usa só as cores da marca (vinho e laranja do `tema:`), sempre com rótulo
textual: vinho claro = definição (`{: .def}`), laranja claro = exemplo (`{: .ex}`), laranja forte =
atenção ou pergunta (`{: .atencao}`), vinho forte = erro comum (`{: .erro}`), neutro = ponte
(`{: .ponte}`). Máximo de 3 tons por slide. Prefira os widgets `explica` e `blocos` para ensinar um conceito."""


def _blocos(slides_md: Path | str) -> list[str]:
    texto = Path(slides_md).read_text(encoding="utf-8") if isinstance(slides_md, Path) else slides_md
    return dividir(texto)[1]


def _tipo(destino: str) -> str:
    d = destino.lower()
    if d.startswith("diagrama:"):
        return "diagrama"
    if d.startswith("logo:"):
        return "marca"
    if d.startswith(("commons:", "ia:")):
        return "foto"
    nome = d.split("?")[0].rsplit("/", 1)[-1]
    if nome.startswith("logo."):
        return "logo"
    if nome.startswith("diag-"):
        return "diagrama"
    if nome.startswith("marca-"):
        return "marca"
    return "foto"


def _imagens(bloco: str) -> list[tuple[str, str, bool]]:
    """(alt, destino, é_logo_da_instituição) de cada imagem do slide."""
    achados = []
    for m in IMG_RE.finditer(bloco):
        institucional = _tipo(m.group(2)) == "logo" or ".logo" in (m.group(3) or "")
        achados.append((m.group(1), m.group(2), institucional))
    return achados


def _texto_visivel(bloco: str) -> str:
    texto = NOTES_RE.sub("", bloco)
    texto = COMENTARIO_RE.sub("", texto)
    texto = CREDITO_RE.sub("", texto)
    texto = IMG_RE.sub("", texto)
    texto = ICONE_RE.sub("", texto)
    texto = re.sub(r"^\s*#{1,6}\s+.*$", "", texto, flags=re.MULTILINE)
    texto = re.sub(r"^\s*[-*+>|]+\s*|^\s*\d+\.\s+|[*_`|]|-{3,}|\{:[^}]*\}", " ", texto, flags=re.MULTILINE)
    return re.sub(r"\s+", " ", texto).strip()


def _titulo(bloco: str, widget_padrao: str) -> str:
    _, opcoes, corpo = parse_widget(bloco, widget_padrao)
    h = re.search(r"^#{2,3}\s+(.+)$", corpo, re.MULTILINE)
    return f"{opcoes.get('kicker', '')} {h.group(1) if h else ''}".strip()


def auditar(slides_md: Path | str, widget_padrao: str = "default") -> list[Violacao]:
    """Confere o deck contra os padrões P1 a P7. Devolve as violações (vazio = conforme)."""
    blocos = _blocos(slides_md)
    n = len(blocos)
    if n == 0:
        return [Violacao("P0", "erro", "o deck não tem slides")]
    m = metas(n)
    v: list[Violacao] = []
    widgets = [parse_widget(b, widget_padrao)[0] for b in blocos]
    imgs = [_imagens(b) for b in blocos]

    # P1: logo da instituição na capa
    if not any(inst for _, _, inst in imgs[0]):
        v.append(Violacao("P1", "erro", "a capa não tem a logo da instituição "
                                        "(`![logo](logo.svg){: .logo}`)", 1))

    # P2: imagens
    todas = [(i + 1, alt, dest) for i, lista in enumerate(imgs) for alt, dest, inst in lista if not inst]
    if len(todas) < m["imagens_min"]:
        v.append(Violacao("P2", "erro", f"{len(todas)} imagens; o mínimo para {n} slides é "
                                        f"{m['imagens_min']}"))
    elif len(todas) < m["imagens_alvo"][0]:
        v.append(Violacao("P2", "aviso", f"{len(todas)} imagens; o alvo para {n} slides é "
                                         f"{m['imagens_alvo'][0]} a {m['imagens_alvo'][1]}"))

    # P3: diagramas
    diagramas = [s for s, _, d in todas if _tipo(d) == "diagrama"] + \
                [i + 1 for i, w in enumerate(widgets) if w == "flow"]
    if len(diagramas) < m["diagramas_min"]:
        v.append(Violacao("P3", "erro", f"{len(diagramas)} diagramas; o mínimo para {n} slides é "
                                        f"{m['diagramas_min']}"))
    for i, bloco in enumerate(blocos):
        if widgets[i] in SEM_TEXTO_DE_APOIO or not CONCEITO_RE.search(_titulo(bloco, widget_padrao)):
            continue
        if widgets[i] != "flow" and not any(_tipo(d) == "diagrama" for _, d, _ in imgs[i]):
            v.append(Violacao("P3", "aviso", "explica conceito/método sem diagrama ou fluxograma", i + 1))

    # P4: citações, fontes e referências
    citados = [i + 1 for i, b in enumerate(blocos) if CITACAO_RE.search(NOTES_RE.sub("", b))]
    if len(citados) < m["fontes_min"]:
        v.append(Violacao("P4", "erro", f"{len(citados)} slides citam fonte; o mínimo para {n} slides "
                                        f"é {m['fontes_min']}"))
    if not any(REFERENCIAS_RE.search(_titulo(b, widget_padrao)) for b in blocos):
        v.append(Violacao("P4", "erro", "falta o slide de Referências"))

    # P5: cenário real
    if m["cenario"]:
        cenarios = [i for i, b in enumerate(blocos) if CENARIO_RE.search(_titulo(b, widget_padrao))]
        if not cenarios:
            v.append(Violacao("P5", "erro", "deck com 20+ slides sem cenário real para analisar "
                                            '(use kicker="Cenário real")'))
        elif not any("?" in _texto_visivel(blocos[i]) for i in cenarios):
            v.append(Violacao("P5", "erro", "o cenário real não termina em uma pergunta de análise",
                              cenarios[0] + 1))

    # P6: texto de apoio
    for i, bloco in enumerate(blocos):
        if widgets[i] in SEM_TEXTO_DE_APOIO:
            continue
        minimo = MIN_APOIO_VISUAL if widgets[i] == "visual" else MIN_APOIO
        visivel = _texto_visivel(bloco)
        if len(visivel) < minimo:
            v.append(Violacao("P6", "aviso", f"pouco texto de apoio ({len(visivel)} caracteres; "
                                             f"mínimo {minimo})", i + 1))
        palavras = len(visivel.split())
        if palavras > MAX_PALAVRAS and widgets[i] not in {"code", "default", "activity"}:
            v.append(Violacao("P6", "aviso", f"texto demais ({palavras} palavras; passe o detalhe "
                                             f"para as notas, máximo {MAX_PALAVRAS})", i + 1))

    # P7: marcas, tecnologias e organizações com logotipo/imagem
    cobertas = {re.sub(r"[^a-z0-9]", "", t.lower()) for lista in imgs for alt, dest, _ in lista
                for t in (alt, dest.rsplit("/", 1)[-1].rsplit(".", 1)[0])}
    cobertas |= {re.sub(r"[^a-z0-9]", "", mt.lower().split(":")[-1]) for b in blocos for mt in ICONE_RE.findall(b)}
    marcas = [d for _, _, d in todas if _tipo(d) == "marca"] + \
             [mt for b in blocos for mt in ICONE_RE.findall(b)]
    if len(marcas) < m["marcas_min"]:
        v.append(Violacao("P7", "erro", f"{len(marcas)} logotipos de tecnologias/organizações; o mínimo "
                                        f"para {n} slides é {m['marcas_min']}"))
    vistos: list[str] = []
    for bloco in blocos:
        if REFERENCIAS_RE.search(_titulo(bloco, widget_padrao)):
            continue
        for nome in ENTIDADE_RE.findall(_texto_visivel(bloco)):
            chave = re.sub(r"[^a-z0-9]", "", nome.lower())
            if (nome.upper().replace("-", "") in SIGLAS_GENERICAS or nome in vistos
                    or any(chave in c for c in cobertas if c)):
                continue
            vistos.append(nome)
    if vistos:
        v.append(Violacao("P7", "aviso", "citados sem logotipo/imagem: " + ", ".join(vistos[:10])
                          + (" …" if len(vistos) > 10 else "")))

    # P8: cada slide fecha um raciocínio (título-afirmação e notas detalhadas)
    for i, bloco in enumerate(blocos):
        if widgets[i] in {"cover", "chapter", "hero", "quote"}:
            continue
        h2 = re.search(r"^##\s+(.+)$", parse_widget(bloco, widget_padrao)[2], re.MULTILINE)
        if h2 and len(h2.group(1).split()) < MIN_PALAVRAS_TITULO:
            v.append(Violacao("P8", "aviso", f"o título não é uma afirmação completa (mínimo "
                                             f"{MIN_PALAVRAS_TITULO} palavras)", i + 1))
        achou = NOTES_RE.search(bloco)
        notas = len(achou.group(1).strip()) if achou else 0
        if notas < MIN_NOTAS:
            v.append(Violacao("P8", "aviso", f"notas do professor curtas ({notas} caracteres; "
                                             f"mínimo {MIN_NOTAS})", i + 1))

    # P9: exemplos concretos com números
    exemplos = [i for i, b in enumerate(blocos)
                if EXEMPLO_RE.search(_titulo(b, widget_padrao) + " " + _texto_visivel(b))
                and len(NUMERO_RE.findall(_texto_visivel(b))) >= 2]
    if len(exemplos) < m["exemplos_min"]:
        v.append(Violacao("P9", "erro", f"{len(exemplos)} slides com exemplo numérico; o mínimo para "
                                        f"{n} slides é {m['exemplos_min']}"))

    # P10: erro comum e verificação com múltipla escolha
    if m["verificacao"]:
        if not any(ERRO_COMUM_RE.search(_titulo(b, widget_padrao) + " " + _texto_visivel(b)) for b in blocos):
            v.append(Violacao("P10", "erro", "falta um slide ou bloco de `Erro comum`"))
        verificacoes = [i for i, b in enumerate(blocos)
                        if VERIFICACAO_RE.search(_titulo(b, widget_padrao))
                        and "?" in _titulo(b, widget_padrao) + _texto_visivel(b)
                        and ALTERNATIVAS_RE.search(NOTES_RE.sub("", COMENTARIO_RE.sub("", b)))]
        if not verificacoes:
            v.append(Violacao("P10", "erro", "falta uma pergunta de verificação com alternativas "
                                             "`A) … B) …` (kicker \"Verificação\")"))

    # P11: atividade calibrada, só com o que foi ensinado
    for i, bloco in enumerate(blocos):
        if widgets[i] != "activity" and not ATIVIDADE_RE.search(_titulo(bloco, widget_padrao)):
            continue
        visivel = _texto_visivel(bloco)
        achou = NOTES_RE.search(bloco)
        notas = achou.group(1) if achou else ""
        faltam = [nome for nome, ok in (
            ("pré-requisitos", PREREQUISITO_RE.search(visivel)), ("dados", DADOS_RE.search(visivel)),
            ("critérios", CRITERIOS_RE.search(visivel)), ("gabarito nas notas", GABARITO_RE.search(notas)))
            if not ok]
        if faltam:
            v.append(Violacao("P11", "erro", "a atividade não traz " + ", ".join(faltam), i + 1))
        if len(set(NIVEL_RE.findall(visivel))) < 2:
            v.append(Violacao("P11", "aviso", "a atividade não gradua o desafio em Níveis 1, 2 e 3", i + 1))
    return v


def resumo(violacoes: list[Violacao]) -> str:
    return "\n".join(f"{'✗' if x.gravidade == 'erro' else '!'} {x}" for x in violacoes)
