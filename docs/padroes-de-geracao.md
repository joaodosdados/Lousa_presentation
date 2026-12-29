# Padrões obrigatórios de geração (P1–P11)

Todo deck gerado (`lousa.py gerar`) ou escrito à mão deve cumprir estes padrões. O comando
`python3 lousa.py padroes aulas/<nome>` audita o deck sem IA e sem rede e sai com código 1 se houver erro.
No `gerar`, a IA recebe as regras no prompt, o deck é auditado e a IA corrige até 2 vezes (só aceita se a nota melhora).

| Regra | Exigência | Gravidade |
|---|---|---|
| **P1** | A capa leva a logo da instituição (`![logo](logo.svg){: .logo}`). Sem `--logo`, o sistema infere a da instituição. | erro |
| **P2** | Imagens: mínimo `max(5, n/4)` para `n` slides; alvo de 50% a 75% dos slides. | erro / aviso |
| **P3** | Conceito, método ou literatura leva diagrama ou fluxograma; mínimo `max(2, n/6)` diagramas (slides do widget `flow` contam como fluxograma). | erro / aviso |
| **P4** | Citações e fontes (`Fonte:`, `(Autor, ano)`, `et al.`, `RFC`, `ISO/IEC`) em pelo menos 1 a cada 3 slides, mais o slide `Referências`. | erro |
| **P5** | Com 20 slides ou mais, ao menos 1 cenário real (`kicker="Cenário real"`) que termina em pergunta de análise (`?`). | erro |
| **P6** | Pouco texto, hierarquia forte: mínimo de 120 caracteres de apoio (50 no widget `visual`) e no máximo 90 palavras visíveis (isentos do máximo: `code`, `default` e `activity`). Isentos do mínimo: capa, capítulo, hero, citação e agenda. | aviso |
| **P7** | Tecnologias, produtos, patentes e organizações citados trazem logotipo ou imagem; mínimo `max(3, n/5)` logotipos. A lista de citados sem logotipo é heurística. | erro / aviso |
| **P8** | Cada slide fecha um raciocínio: título-afirmação de 6 palavras ou mais e notas do professor de 250 caracteres ou mais. | aviso |
| **P9** | Com 12 slides ou mais, ao menos `n/10` slides de exemplo com 2 números ou mais (`Exemplo resolvido`). | erro |
| **P10** | Com 15 slides ou mais: um bloco ou slide de `Erro comum` e uma pergunta de verificação (kicker `Verificação`, com `?` e alternativas `A) … B) …`). | erro |
| **P11** | Atividade (widget `activity` ou título com "atividade", "análise em grupo", "desafio"): traz Pré-requisitos, Dados, Critérios e Gabarito nas notas (erro) e os Níveis 1 a 3 (aviso). | erro / aviso |

P8 a P11 vêm da pesquisa em `docs/didatica-de-slides.md`.

## Convenção de arquivos em `assets/`

- `logo.*`: logo da instituição.
- `marca-*.svg`: logotipos de tecnologias e organizações.
- `diag-*.svg`: diagramas e fluxogramas.
- qualquer outro arquivo: foto.

## Marcadores que o `gerar` resolve

- `![alt](logo:Nome)` vira `assets/marca-<nome>.svg`. A busca é no Iconify, com SVG saneado por allowlist. Se não houver logotipo, cria um selo SVG com o nome.
- `![alt](diagrama:tipo; descrição)` pede à IA um SVG, valida por allowlist e grava `diag-NN.svg`.
- `![alt](commons:consulta)` busca foto livre na Wikimedia Commons, com crédito.

Para logos em cartões (widget `cards`), use `![Nome](marca-nome.svg){: .marca}`: o logo aparece inteiro sobre fundo branco, sem corte.

## Escrevendo à mão

Baixe os logotipos para `assets/marca-*.svg` (por exemplo com `motor.marcas.obter`), escreva os diagramas em SVG e rode
`padroes`, `check` e `pdf` até a auditoria passar sem erros.
