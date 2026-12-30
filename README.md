# Lousa

Motor de slides para aulas. Você escreve (ou pede para uma IA escrever) um
`slides.md` e recebe **um único arquivo HTML**, que abre em qualquer navegador,
funciona offline e traz notas do professor.

- **Markdown** guarda o conteúdo, sem conhecer a marca.
- **Style packs** definem os layouts (`estilos/`): `editorial` (18 widgets, aparência de pôster:
  títulos grandes, pouco texto, cards, passos numerados e diagramas em tela cheia), `aula`
  (18 widgets, sem marca) e `minimal`.
- **Tema por deck** define cores, fonte e rodapé, e a IA o infere do seu pedido
  ("aula para a IBM") ou de um modelo que você envie.
- **Widgets** são layouts com nome (`cover`, `cards`, `stats`, `timeline`, `ficha`…), escolhidos
  em cada slide com `<!-- widget: nome -->`.
- **IA opcional**: Anthropic, OpenAI, Google Gemini ou Ollama (local, sem chave).

## Requisitos

- Python 3.9 ou mais novo
- Chrome, Chromium ou Edge, **somente** para os comandos `check` (verificação visual) e `pdf`

## Começando

```bash
git clone https://github.com/joaodosdados/Lousa_presentation.git
cd Lousa_presentation

python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 lousa.py instalar        # cria .env e lousa.yaml a partir dos exemplos
python3 lousa.py doutor          # confere Python, Chrome, chave, lousa.yaml e rede; diz o que falta
```

Teste sem IA e sem chave, com o deck de demonstração:

```bash
python3 lousa.py build exemplos/demo
# abra saida/demo.html no navegador
```

## Gerando uma aula com IA

1. Edite o `.env` e preencha **só** a chave do provedor que for usar
   (para Ollama não precisa de chave).
2. Em `lousa.yaml`, escolha `provedor` e `modelo` e escreva o seu nome em `professor:`
   (a IA o coloca na capa e ele vai para o campo `autor` do `slides.md`; vazio = sem nome).
3. **Não sabe como pedir?** Rode `python3 lousa.py novo`: ele faz 5 perguntas (tema, público,
   duração, caso condutor e objetivo) e monta o pedido já com a estrutura de uma boa aula
   (pergunta de abertura, verificação, atividade, referências). Com `--sem-ia`, só cria o
   esqueleto do `slides.md` para você preencher à mão; com `--mostrar-pedido`, só mostra o pedido.
4. Ou descreva a aula em linguagem natural. **O visual vem do pedido**: cite a
   organização, o público e o tom, e a IA define cores, fonte e rodapé.
   Veja **[como pedir (modelo e exemplos)](docs/como-pedir.md)**.

```bash
python3 lousa.py gerar "Aula de introdução a redes para a IBM, 20 slides, tom técnico"
python3 lousa.py gerar "Oficina de direitos indígenas para servidores da FUNAI, 15 slides"
```

Para a IA acertar a identidade visual, você pode dar referências:

```bash
# Um modelo de PowerPoint da empresa: as cores e fontes do tema são lidas dele
python3 lousa.py gerar "Treinamento de segurança" --referencia modelo-empresa.pptx
# Logo e imagens suas
python3 lousa.py gerar "Aula de IoT" --logo logo.svg --imagens ./minhas-fotos
```

Etapas do `gerar`: (1) um agente de arte define o `tema`, usando seu pedido, o seu
conhecimento da organização citada e as `--referencia` (`.pptx`, `.potx`, `.css`, `.md`,
`.txt`, `.yaml`, `.json`; para imagens, descreva as cores no pedido); (2) um agente
escreve os slides, escolhendo os layouts (widgets) e pedindo fotos livres ao Wikimedia
Commons, que entram com crédito. O comando mostra o tema escolhido e em que ele se
baseou. **Confira**: a IA pode errar a cor de uma marca; basta editar o bloco `tema:`
do `slides.md` e rodar `build` de novo.

O deck fica em `aulas/<nome>/slides.md` e o HTML em `saida/`:

```bash
python3 lousa.py servir aulas/<nome>  # pré-visualização ao vivo: salve o slides.md e a página recarrega
python3 lousa.py build aulas/<nome>
python3 lousa.py check aulas/<nome>   # exige Chrome; detecta texto que estoura o slide
python3 lousa.py pdf aulas/<nome>     # exige Chrome; PDF em saida/<nome>.pdf, 1 slide por página,
                                      # com bookmarks, idioma e fontes embutidas (use --saida p/ outro caminho)
python3 lousa.py padroes aulas/<nome> # sem IA e sem rede; audita os padrões P1–P11 (docs/padroes-de-geracao.md, docs/didatica-de-slides.md)

```

**Produzindo uma aula completa** (caso condutor, fontes `[S#]`, exemplos resolvidos, verificações,
diagramas, conferência visual do PDF e armadilhas de layout): veja
**[docs/fluxo-de-trabalho.md](docs/fluxo-de-trabalho.md)**, que começa com o **diagrama do fluxo**
(da instalação ao PDF). O deck de referência, com os diagramas
gerados por script, está em [`exemplos/exemplo-iot-aula-01`](exemplos/exemplo-iot-aula-01/slides.md).

Para marcar um slide cujo cenário é inventado, use a opção `origem="ficticio"` no comentário do
widget: o estilo `aula` desenha a etiqueta **CASO FICTÍCIO** no canto do slide.

Outras opções do `gerar`: `--nome`, `--titulo`, `--slides`, `--estilo`, `--provedor`,
`--sem-imagens-web`, `--imagens-ia`, `--sem-revisao`, `--forcar` (sobrescreve um deck existente).

**Revisão automática de layout.** Se há Chrome, o `gerar` abre o deck, detecta slides cujo
conteúdo estoura a tela e pede à IA uma versão mais curta só daquele slide (até 2 rodadas). A
reescrita só é aceita se mantiver o widget, as imagens e os créditos e se for menor; o que não
couber é avisado para você ajustar à mão. Sem Chrome, a etapa é pulada. Desligue com `--sem-revisao`.

## Formato do `slides.md`

```markdown
---
titulo: Minha aula
style: aula
---

<!-- widget: cover -->

# Título da aula

Subtítulo

---

<!-- widget: cards -->

## Três ideias

- **Primeira** explicação curta
- **Segunda** explicação curta

<!-- notes -->
O que eu falo neste slide.
<!-- /notes -->
```

- Slides são separados por uma linha `---`.
- Imagens ficam em `assets/` ao lado do `slides.md` e são embutidas no HTML.
- Ícones: `:tech[python]` e `:icon[material-symbols:database]` (baixados no build).
- Ícones de cards e passos: `![](ilustra:sensor)` gera um SVG nas cores do tema (22 nomes, ver
  `motor/ilustra.py`); `ilustra:capa-iot` é uma cena para capas escuras. Em listas de `cards` e
  `flow`, escreva os itens **sem linha em branco** entre eles (`- ![](ilustra:x)`, `**Título**`
  e a frase em linhas seguidas); `{: .hot}` na última linha destaca o item.
- Blockquotes separados só por uma linha em branco viram blocos distintos (o build insere o
  separador), e SVGs com texto recebem as fontes do tema.
- Os widgets de cada estilo estão em `estilos/<estilo>/widgets.yaml`; veja
  `exemplos/exemplo-iot-aula-01` para um deck completo.

## Fórmulas e latim (LaTeX)

Escreva a matemática como no papel; o build a compõe com o [KaTeX](https://katex.org) (MIT), que
vai **dentro do HTML**: funciona offline, no projetor e no PDF. Só entra nos decks que têm fórmula.

| Você escreve | Resultado |
|---|---|
| `$E = mc^2$` | fórmula no meio do texto |
| `$$x = \frac{-b \pm \sqrt{b^2-4ac}}{2a}$$` | fórmula em destaque, centralizada (também `\[ ... \]`) |
| `:latim[Per aspera ad astra]` | frase em latim (ou citação) em itálico de LaTeX |
| `$\textit{Quod erat demonstrandum}$` | o mesmo, escrito à mão dentro de uma fórmula |
| `US$ 5`, `R$ 10` | continuam texto comum (o `$` colado a uma letra ou seguido de espaço não abre fórmula) |
| `\$` | um cifrão literal |

Código (crases e cercas) nunca é interpretado. Deck de exemplo:
[`exemplos/exemplo-formulas`](exemplos/exemplo-formulas/slides.md). Se uma fórmula tiver erro de
sintaxe, o KaTeX a mostra em vermelho no slide. Matrizes, somatórios, integrais, limites e a
maioria dos pacotes comuns funcionam; a lista completa está em katex.org/docs/supported.html.

## Tema (cores, fonte, rodapé) por deck

Os estilos `aula` e `editorial` não têm marca: tudo vem do bloco `tema:` no início do `slides.md`.
Só `brand` e `highlight` são necessárias; o resto é derivado.

```yaml
style: aula
tema:
  brand: "#0f62fe"          # cor principal (escura o bastante para texto branco)
  highlight: "#ff832b"      # cor de destaque
  fonte: "IBM Plex Sans"    # opcional; do catálogo, vai embutida no HTML
  fonte_titulo: "Fraunces"  # opcional; fonte só dos títulos (ex.: serifa)
  rodape: "IBM · Aula 1"    # opcional
```

**Fontes embutidas.** Estas fontes livres (SIL OFL) vão dentro do HTML, então aparecem em
qualquer máquina, offline: Inter, Manrope, Source Sans 3, IBM Plex Sans, DM Sans,
Fraunces, Playfair Display, Source Serif 4 e JetBrains Mono (`fonte_mono`). Os arquivos e
as licenças ficam em `motor/dados/fontes/`. Outro nome de fonte ainda funciona, mas só
aparece se estiver instalada em quem abrir o HTML.

Os valores são validados (cor `#rrggbb`, nome de fonte e rodapé sem caracteres
especiais), então um tema vindo de uma IA não consegue injetar CSS ou HTML. A logo é
um arquivo em `assets/`, usado no slide de capa com `![logo](logo.svg){: .logo}`.

## Criando um estilo próprio

Para mudar **layouts**, não só cores: copie `estilos/aula/` para uma pasta nova,
ajuste `style.yaml`, `theme.css` e `widgets.yaml` e use o caminho em `style:` ou em
`--estilo`. Estilos também podem ser instalados de uma pasta, de um repositório Git ou de
um bundle MCP com `python3 lousa.py estilo instalar|mcp|listar` (contrato em
`docs/estilos-mcp.md`).

## Imagens geradas por IA (opcional)

Desligado por padrão, porque **cada imagem é cobrada** pelo provedor. Ligue com
`imagens_ia: {ativo: true}` em `lousa.yaml` ou com `--imagens-ia`:

```bash
python3 lousa.py gerar "Aula de bolos caseiros para iniciantes" --imagens-ia
```

- O agente de arte define uma **direção de arte** única (estilo, luz, paleta) e ela é
  aplicada a todas as imagens do deck, para o conjunto ficar coerente. Fica registrada no
  `slides.md` como `direcao_arte`.
- O autor dos slides escreve `![descrição](ia:cena em inglês)`; o sistema gera um JPEG por
  marcador (até `max_por_deck`) e adiciona o crédito "Imagem gerada por IA".
- Usa a API de imagens da OpenAI (`gpt-image-1`, chave `OPENAI_API_KEY` no `.env`; `base_url`
  aceita APIs compatíveis, só por https). Tamanho e qualidade são listas fixas.
- O mesmo pedido não é cobrado duas vezes (cache por hash em `assets/`), e a chave e a
  configuração são checadas antes de qualquer chamada paga.
- Se uma chamada falhar, as imagens seguintes são descartadas com um aviso e o deck sai sem elas.

## Segurança e privacidade

- As chaves ficam só no `.env` (ignorado pelo Git). Nunca as cole em arquivo versionado.
- O `gerar` envia o **pedido e os arquivos de `--referencia`** ao provedor escolhido. Para
  que nada saia da sua máquina, use `provedor: ollama`.
- A busca de fotos envia só a consulta curta (em inglês) ao Wikimedia Commons; desligue
  com `imagens_web: false` em `lousa.yaml` ou `--sem-imagens-web`.
- Imagens por IA enviam a descrição da cena e a direção de arte ao provedor de imagens.
- Suas aulas em `aulas/` e o seu `lousa.yaml` não são versionados.

## Estrutura do projeto

```
lousa.py                 ponto de entrada (python3 lousa.py ...)
lousa.example.yaml       configuração: provedor de IA, modelo, estilo
.env.example             modelo do .env com as chaves de API
motor/                   o código
  cli.py                   comandos: doutor, instalar, novo, gerar, servir, build, check, pdf, padroes, estilo
  doutor.py                `doutor`: confere o ambiente e diz o que falta
  novo.py                  `novo`: 5 perguntas -> pedido do gerar (ou esqueleto do slides.md)
  servir.py                `servir`: pré-visualização ao vivo em 127.0.0.1
  formulas.py              fórmulas LaTeX ($..$, $$..$$, :latim[..]) compostas pelo KaTeX embutido
  gerar.py                 pipeline da IA: tema -> slides -> imagens
  build.py                 Markdown + estilo + tema -> HTML
  tema.py                  valida o tema e lê cores/fontes de um .pptx
  fontes.py                catálogo de fontes OFL embutidas no HTML
  pdf.py                   exporta o deck para PDF pelo Chrome
  imagens.py               fotos livres do Wikimedia Commons
  marcas.py                logotipos (Iconify) e selo de texto quando não há logotipo
  diagramas.py             `![alt](diagrama:tipo; descrição)` vira SVG validado
  ilustra.py               ilustrações vetoriais em código: `![alt](ilustra:sensor)`
  padroes.py               audita os padrões P1–P11 (comando `padroes`)
  imagens_ia.py            ilustrações geradas por IA (opcional)
  icones.py                ícones remotos :tech[...] e :icon[...]
  estilos.py               carrega e instala estilos (pasta, Git, MCP)
  llm.py                   chamada ao provedor de IA
  check.py                 verificação visual no Chrome (detecta overflow)
  revisar.py               a IA encurta os slides que estouram
  comum.py                 caminhos e erro compartilhados
  dados/                   template.html, icon-providers.yaml, fontes/ e katex/ (woff2 + licenças)
estilos/                 layouts: editorial, aula e minimal
exemplos/                decks de exemplo: demo, exemplo-iot-aula-01 (com gerar_diagramas.py) e exemplo-formulas
docs/                    fluxo de trabalho, padrões, didática, como pedir e contrato de estilos MCP
tests/                   testes
aulas/                   suas aulas (criada pelo `gerar`; não vai para o Git)
saida/                   HTMLs e PDFs gerados (não vai para o Git)
```


## Testes

```bash
python3 -m unittest
```

## Licença

Código sob licença MIT (arquivo `LICENSE`). O KaTeX embutido (`motor/dados/katex/`, versão 0.19.5)
é MIT, com a licença ao lado. O deck `exemplo-iot-aula-01` mantém as
licenças de cada foto, creditadas no próprio slide (CC BY / CC BY-SA, Wikimedia
Commons). O logo da UniFacimp Wyden e o tema roxo/laranja desse deck pertencem à
instituição e ficam aqui apenas como exemplo; não representam endosso dela. O motor
em si não tem nenhuma marca embutida.
