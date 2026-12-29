# Fluxo de trabalho: de uma ideia de aula ao PDF conferido

Este guia reúne o que foi aprendido ao produzir a Aula 1 de
[`exemplos/exemplo-iot-aula-01`](../exemplos/exemplo-iot-aula-01/slides.md), o deck de
referência do projeto. Siga a ordem; cada etapa tem um comando que prova que ela terminou.

## 1. Estrutura de uma boa aula

| Elemento | Como aparece no deck de referência |
|---|---|
| **Pergunta de abertura** | Slide `quote` logo após a capa; é respondida no debriefing. |
| **Caso condutor** | Um cenário que volta em todos os blocos (ex.: Edifício Tocantins). A cena, o "hoje × com IoT" e a ficha do desafio são slides próprios. |
| **Dados reais datados** | Cada número real leva `[S#]` no texto e uma linha na tabela de referências. |
| **Exemplo resolvido** | Pelo menos 3, cada um com 2 ou mais números (padrão P9). |
| **Erro comum** | Bloco `> **Erro comum**` com `{: .erro}` e um exemplo real (padrão P10). |
| **Verificação** | Slide com kicker `Verificação`, pergunta com `?` e alternativas `A) … B) …`. O gabarito e o motivo de cada distrator ficam nas notas. |
| **Atividade** | Pré-requisitos, Dados, Critérios, Níveis 1 a 3 e Gabarito nas notas (padrão P11). |
| **Referências** | Slides finais com código `[S#]`, endereço, o que a fonte sustenta e o limite dela. |

Os padrões P1 a P11 estão em [`padroes-de-geracao.md`](padroes-de-geracao.md) e a didática por
trás deles em [`didatica-de-slides.md`](didatica-de-slides.md).

## 2. Marcar o que é inventado

Quando o caso é fictício (a empresa, o prédio, os horários e os números do caso), marque o
slide com a opção `origem="ficticio"`. O tema `aula` desenha uma etiqueta laranja
**CASO FICTÍCIO** no canto superior direito. Dados reais não recebem etiqueta.

```markdown
<!-- widget: visual origem="ficticio" kicker="Cenário · A cena" -->
```

Regra prática: número com fonte pública vai com `[S#]`; número do caso vai com `origem`.

## 3. Comandos, na ordem

```bash
python3 lousa.py padroes aulas/<nome>   # audita P1–P11; sem IA e sem rede
python3 lousa.py build   aulas/<nome>   # gera o HTML
python3 lousa.py check   aulas/<nome>   # abre no Chrome e acusa slide que estoura a altura
python3 lousa.py pdf     aulas/<nome>   # gera saida/<nome>.pdf
python3 -m unittest                     # testes do motor
```

`check` e `pdf` precisam do Chrome. Em ambientes isolados (sandbox) o Chrome não abre; rode
esses dois comandos no terminal normal.

## 4. Conferir o PDF olhando, não só o `check`

O `check` só detecta estouro de altura. Texto cortado, coisa em cima de coisa e caixa vazia
só aparecem olhando. Renderize o PDF e monte folhas de contato:

```bash
mkdir -p /tmp/qa && gs -q -dNOPAUSE -dBATCH -sDEVICE=png16m -r55 -sOutputFile=/tmp/qa/s%02d.png saida/<nome>.pdf
python3 - <<'EOF'
from PIL import Image
import glob
fs = sorted(glob.glob("/tmp/qa/s*.png"))
w, h = Image.open(fs[0]).size
for k in range(0, len(fs), 4):
    folha = Image.new("RGB", (w * 2 + 10, h * 2 + 10), "#222")
    for i, f in enumerate(fs[k:k + 4]):
        folha.paste(Image.open(f), ((i % 2) * (w + 10), (i // 2) * (h + 10)))
    folha.save(f"/tmp/qa/folha{k // 4 + 1:02d}.png")
EOF
```

Para diagramas SVG isolados: `rsvg-convert -w 1000 assets/diag-x.svg -o /tmp/qa/x.png`.

## 5. Diagramas próprios

Diagramas desenhados à mão ficam melhores que figuras copiadas e não têm problema de direitos.
O exemplo traz o gerador:

```bash
python3 exemplos/exemplo-iot-aula-01/gerar_diagramas.py
```

Regras que evitaram retrabalho:

- Texto com 22 px ou mais, paleta do deck (vinho e laranja) e largura de cerca de 1360.
- Deixe folga lateral: confira que a última caixa e o último texto cabem dentro do `viewBox`.
- Frases curtas dentro das caixas (cerca de 20 caracteres a 22 px em caixa de 236 px).
- Rótulo sobre linha ou curva: use contorno claro (`stroke` com `paint-order="stroke"`) ou
  mude de lugar.
- Nunca copie diagrama protegido; redesenhe a ideia e cite a fonte.

## 6. Armadilhas de layout (CSS) que apareceram

- **Especificidade.** Uma regra como `[data-cols="5"] > ol > li { min-height: 520px }` vence
  uma regra mais genérica escrita depois. Para sobrescrever, repita o mesmo seletor.
- **`cards` e `blocos` esticam até o rodapé.** Texto curto deixa caixa vazia. Aumente a fonte
  (`density=big`) ou use poucas colunas.
- **`blocos` sem parágrafo de abertura** bagunça as linhas da grade: sempre escreva uma frase
  entre o título e os blocos.
- **`flow`** precisa de margem entre o parágrafo de abertura e os selos numerados.
- **Palavras compridas** (`hipervolumétricos`) estouram cartões estreitos; reduza a fonte.
- **Créditos de fonte** longos quebram em 3 linhas: encurte o texto.
- **Verificação (A–D)** no widget `default` com kicker `Verificação` vira 4 cartões 2 × 2.

## 7. Fontes, imagens e rede

- Pesquise cada número em fonte primária e anote o limite dela (o que ela **não** prova).
- Fotos livres vêm do Wikimedia Commons com crédito. O motor só fala com
  `commons.wikimedia.org`, `upload.wikimedia.org` e `thumb.wikimedia.org`. Em sandbox esses
  endereços podem estar bloqueados: libere-os ou coloque a foto em `assets/` e cite a licença.
- Logotipos: `![nome](logo:nome)` busca no Iconify; sem achar, o motor cria um selo de texto.
  O selo **não** é o logotipo oficial.
- Links que respondem 403 ao robô (como alguns da ISO) devem ser avisados nas notas.

## 8. Replicar para outra aula

1. Copie `exemplos/exemplo-iot-aula-01` para `aulas/<unidade>/<aula>` e troque o conteúdo.
2. Mantenha o front matter (`style: aula`, cores e rodapé) ou ajuste em `tema:`.
3. Defina o caso condutor e escreva a pergunta de abertura antes dos slides técnicos.
4. Rode a sequência da seção 3 e confira o PDF pela seção 4.
