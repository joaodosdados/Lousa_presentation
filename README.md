# Lousa

Motor de slides para aulas. Você escreve (ou pede para uma IA escrever) um
`slides.md` e recebe **um único arquivo HTML**, que abre em qualquer navegador,
funciona offline e traz notas do professor.

- **Markdown** guarda o conteúdo, sem conhecer a marca.
- **Style packs** definem os layouts (`v2/styles/`): `aula` (15 widgets, sem marca) e `minimal`.
- **Tema por deck** define cores, fonte e rodapé, e a IA o infere do seu pedido
  ("aula para a IBM") ou de um modelo que você envie.
- **Widgets** são layouts com nome (`cover`, `cards`, `stats`, `timeline`…), escolhidos
  em cada slide com `<!-- widget: nome -->`.
- **IA opcional**: Anthropic, OpenAI, Google Gemini ou Ollama (local, sem chave).

## Requisitos

- Python 3.9 ou mais novo
- Chrome, Chromium ou Edge, **somente** para o comando `check` (verificação visual)

## Começando

```bash
git clone https://github.com/joaodosdados/Lousa_presentation.git
cd Lousa_presentation

python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 lousa.py instalar        # cria .env e lousa.yaml a partir dos exemplos
```

Teste sem IA e sem chave, com o deck de demonstração:

```bash
python3 lousa.py build v2/decks/demo
# abra v2/output/demo.html no navegador
```

## Gerando uma aula com IA

1. Edite o `.env` e preencha **só** a chave do provedor que for usar
   (para Ollama não precisa de chave).
2. Em `lousa.yaml`, escolha `provedor` e `modelo`.
3. Descreva a aula em linguagem natural. **O visual vem do pedido**: cite a
   organização, o público e o tom, e a IA define cores, fonte e rodapé.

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

O deck fica em `v2/decks/<nome>/slides.md` e o HTML em `v2/output/`:

```bash
python3 lousa.py build v2/decks/<nome>
python3 lousa.py check v2/decks/<nome>   # exige Chrome; detecta texto que estoura o slide
```

Outras opções do `gerar`: `--nome`, `--titulo`, `--slides`, `--estilo`, `--provedor`,
`--sem-imagens-web`, `--forcar` (sobrescreve um deck existente).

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
- Os widgets de cada estilo estão em `v2/styles/<estilo>/widgets.yaml`; veja
  `v2/decks/exemplo-iot-aula-01` para um deck completo.

## Tema (cores, fonte, rodapé) por deck

O estilo `aula` não tem marca: tudo vem do bloco `tema:` no início do `slides.md`.
Só `brand` e `highlight` são necessárias; o resto é derivado.

```yaml
style: aula
tema:
  brand: "#0f62fe"          # cor principal (escura o bastante para texto branco)
  highlight: "#ff832b"      # cor de destaque
  fonte: "IBM Plex Sans"    # opcional; precisa estar instalada em quem abrir o HTML
  rodape: "IBM · Aula 1"    # opcional
```

Os valores são validados (cor `#rrggbb`, nome de fonte e rodapé sem caracteres
especiais), então um tema vindo de uma IA não consegue injetar CSS ou HTML. A logo é
um arquivo em `assets/`, usado no slide de capa com `![logo](logo.svg){: .logo}`.

## Criando um estilo próprio

Para mudar **layouts**, não só cores: copie `v2/styles/aula/` para uma pasta nova,
ajuste `style.yaml`, `theme.css` e `widgets.yaml` e use o caminho em `style:` ou em
`--estilo`. Estilos também podem ser instalados de Git ou de um servidor MCP: veja
`v2/style.py` e `v2/MCP_STYLE_CONTRACT.md`.

## Segurança e privacidade

- As chaves ficam só no `.env` (ignorado pelo Git). Nunca as cole em arquivo versionado.
- O `gerar` envia o **pedido e os arquivos de `--referencia`** ao provedor escolhido. Para
  que nada saia da sua máquina, use `provedor: ollama`.
- A busca de fotos envia só a consulta curta (em inglês) ao Wikimedia Commons; desligue
  com `imagens_web: false` em `lousa.yaml` ou `--sem-imagens-web`.
- Suas aulas em `v2/decks/` e o seu `lousa.yaml` não são versionados.

## Testes

```bash
python3 -m unittest discover -s v2/tests
```

## Licença

Código sob licença MIT (arquivo `LICENSE`). O deck `exemplo-iot-aula-01` mantém as
licenças de cada foto, creditadas no próprio slide (CC BY / CC BY-SA, Wikimedia
Commons). O logo da UniFacimp Wyden e o tema roxo/laranja desse deck pertencem à
instituição e ficam aqui apenas como exemplo; não representam endosso dela. O motor
em si não tem nenhuma marca embutida.
