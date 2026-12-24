# Lousa

Motor de slides para aulas. Você escreve (ou pede para uma IA escrever) um
`slides.md` e recebe **um único arquivo HTML**, que abre em qualquer navegador,
funciona offline e traz notas do professor.

- **Markdown** guarda o conteúdo, sem conhecer a marca.
- **Style packs** definem a aparência (`v2/styles/`): `minimal` e `unifacimp-wyden`.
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
2. Em `lousa.yaml`, escolha `provedor`, o `modelo` e o `estilo`.
3. Gere:

```bash
python3 lousa.py gerar "Introdução a redes de computadores" --slides 20 --publico "graduação, 1º semestre"
```

O comando cria `v2/decks/<nome-do-tema>/slides.md` e já gera o HTML em
`v2/output/`. Revise e edite o Markdown à vontade e rode `build` de novo:

```bash
python3 lousa.py build v2/decks/introducao-a-redes
python3 lousa.py check v2/decks/introducao-a-redes   # exige Chrome; detecta texto que estoura o slide
```

Outras opções do `gerar`: `--nome`, `--estilo`, `--provedor`, `--forcar`
(sobrescreve um deck existente).

## Formato do `slides.md`

```markdown
---
titulo: Minha aula
style: minimal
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

## Criando um estilo próprio

Copie `v2/styles/minimal/` para uma pasta nova, ajuste `style.yaml`, `theme.css`
e `widgets.yaml` e use o caminho em `style:` ou em `--estilo`. Estilos também
podem ser instalados de Git ou de um servidor MCP: veja `v2/style.py` e
`v2/MCP_STYLE_CONTRACT.md`.

## Segurança e privacidade

- As chaves ficam só no `.env` (ignorado pelo Git). Nunca as cole em arquivo versionado.
- O `gerar` envia o **tema e as instruções** ao provedor escolhido. Para que nada saia
  da sua máquina, use `provedor: ollama`.
- Suas aulas em `v2/decks/` e o seu `lousa.yaml` não são versionados.

## Testes

```bash
python3 -m unittest discover -s v2/tests
```

## Licença

Código sob licença MIT (arquivo `LICENSE`). O deck `exemplo-iot-aula-01` mantém as
licenças de cada foto, creditadas no próprio slide (CC BY / CC BY-SA, Wikimedia
Commons). O logo e o estilo `unifacimp-wyden` pertencem à instituição e são
mantidos aqui apenas como exemplo; não representam endosso dela.
