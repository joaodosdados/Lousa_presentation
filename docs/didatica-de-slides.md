# Didática de slides: o que o motor exige e por quê

Resultado de uma pesquisa sobre como as melhores aulas técnicas ensinam. As regras viram os
padrões **P8 a P11** (`motor/padroes.py`): o `gerar` as recebe no prompt e o `padroes` as audita.

## O slide que fecha um raciocínio sozinho (P8)

Quem lê só aquele slide entende a ideia. A receita (Alley, *assertion-evidence*; Mayer, princípios
de coerência, contiguidade e sinalização; Duarte, *Slidedocs*):

| Parte | Conteúdo | Tamanho |
|---|---|---|
| Título-afirmação | a conclusão do slide, com verbo | 8 a 16 palavras, até 2 linhas |
| Evidência | diagrama rotulado, tabela até 5×4 ou número em destaque | 1 elemento principal |
| Explicação | por que a evidência sustenta o título | 1 a 3 frases |
| Exemplo com números | caso mínimo com valores e unidades | 1 bloco |
| Ponte | "então…", liga ao próximo slide | 1 frase |

Texto visível: 25 a 60 palavras (nunca mais de 90). Notas do professor: 80 a 200 palavras (o que dizer, a pergunta a
fazer e a resposta esperada). Todo termo novo é definido no slide em que aparece pela primeira vez.

## Exemplo concreto, erro comum e verificação (P9, P10)

- **Concreto antes do abstrato** (Bruner; *Made to Stick*): todo conceito tem um exemplo com 2 ou mais
  números e unidades.
- **Exemplo resolvido antes do exercício** (Sweller): resolva passo a passo, depois peça o parecido.
- **Contraexemplo**: um bloco `Erro comum` mostra o equívoco típico.
- **Verificação** (*Peer Instruction*, Mazur): pergunta de múltipla escolha com distratores plausíveis
  a cada bloco de conceito (no máximo 20 minutos de exposição seguidos). Acerto de 30% a 70% é a
  faixa em que a discussão rende.

## Atividade que não cobra o que não foi ensinado (P11)

Vygotsky (zona de desenvolvimento proximal) e *scaffolding*: o desafio fica um passo além do que o aluno
domina, com apoio que diminui. Cada atividade traz:

1. **Pré-requisitos**: onde cada coisa foi ensinada (nº dos slides).
2. **Dados**: todos os valores, tabelas e fórmulas estão no enunciado.
3. **Critérios** com pontos.
4. **Três níveis**: 1 guiado (exemplo parecido resolvido, 2 a 3 lacunas), 2 adaptado (mesma estrutura,
   dados novos e uma variação), 3 autônomo (decidir e justificar).
5. **Gabarito** nas notas (valor ou lista curta) e os erros esperados.

Checklist: uma dificuldade nova por vez; a atividade se resolve com pelo menos 70% do que foi ensinado;
nunca pedir para escolher entre opções que a aula não apresentou.

Modelos de 10 a 15 minutos: tabela de decisão pontuada, diagnóstico de caso com pistas e
dimensionamento com contas (POGIL: modelo → perguntas guiadas → aplicação).

## Roteiro de 105 minutos

| Min | Bloco | Slides |
|---|---|---|
| 0–10 | gancho com caso real e número surpreendente; objetivos; recuperação do que veio antes | 4 a 5 |
| 10–45 | conceito 1: definição → diagrama → exemplo resolvido → erro comum → verificação | 10 a 12 |
| 45–60 | prática guiada (lacunas), depois conceito 2 | 6 a 8 |
| 60–85 | conceito 3 e verificação | 6 a 8 |
| 85–100 | prática em grupo (Níveis 1 a 3) e debriefing com a resposta esperada | 4 a 5 |
| 100–105 | ticket de saída, fechamento que retoma o gancho, próxima aula | 2 a 3 |

Meta: cerca de 1 slide a cada 2,5 minutos (aula de 105 min ≈ 40 slides). Sem pedido de quantidade, o
`gerar` usa esta regra quando o pedido cita a duração.

## Cor e tipografia

Tema claro. O texto usa a cor de texto da marca (`ink`) e os blocos usam só o **vinho** (`brand`, `#88005b`) e o
**laranja** (`highlight`, `#ffa21c`) do `tema:` do deck, em tons claros e fortes. Cada bloco tem rótulo textual
(a cor nunca é a única pista, WCAG 1.4.1).

| Bloco | Classe | Fundo | Traço |
|---|---|---|---|
| Definição | `{: .def}` | vinho 10% | vinho |
| Exemplo resolvido | `{: .ex}` | laranja 16% | laranja |
| Atenção ou pergunta | `{: .atencao}` | laranja 34% | laranja escuro |
| Erro comum | `{: .erro}` | vinho 20% | vinho médio |
| Ponte | `{: .ponte}` | vinho 4% | vinho 55% |

Sem classe, os blocos seguem o ciclo definição, exemplo, atenção, erro comum e ponte. Máximo de 3 tons por
slide. Os widgets `explica` (diagrama + explicação + blocos) e `blocos` (blocos lado a lado) foram feitos para isso:

```markdown
<!-- widget: explica -->

## O gateway decide na hora e a nuvem só recebe o aviso

![Borda, névoa e nuvem](diag-borda-nevoa-nuvem.svg)

Parágrafo de explicação.

> **Definição**
>
> Borda é o processamento perto de onde o dado nasce.
{: .def}

> **Exemplo resolvido**
>
> 12 000 sensores × 1 mensagem/min = 17,3 milhões de mensagens por dia.
{: .ex}
```

## Fontes da pesquisa

- Alley, *assertion-evidence*: http://writing.engr.psu.edu/eye_presenting.pdf
- Mayer, princípios multimídia: https://onlinelibrary.wiley.com/doi/full/10.1111/jcal.12197
- Duarte, *Slidedocs*: https://www.duarte.com/resources/guides-tools/how-to-improve-dense-slides-with-slidedocs
- Duarte, *Sparkline*: https://www.alphanome.ai/post/the-secret-rhythm-of-great-speeches-how-to-captivate-any-audience-with-nancy-duarte-s-sparkline
- Reynolds, *Presentation Zen*: https://www.garrreynolds.com/design-tips
- Gagné, nove eventos da instrução: https://www.heflo.com/guides/change-management/people-and-change/gagne-nine-events
- Exemplo resolvido e *expertise reversal*: https://en.wikipedia.org/wiki/Expertise_reversal_effect
- Zona de desenvolvimento proximal e *scaffolding*: https://en.cognitivepsychology.com/Zone_of_Proximal_Development
- *Peer Instruction*, Mazur: https://mazur.harvard.edu/files/mazur/files/rep_634.pdf
- POGIL em computação: https://cspogil.org/research/2018/kussmaul-2018-teaching
- Taxonomia de Bloom revisada: https://www.teachthought.com/learning-posts/what-is-blooms-revised-taxonomy
- Kurose & Ross, slides de redes: https://www-net.cs.umass.edu/kurose-ross-ppt-6e
- MIT 6.033: https://ocw.mit.edu/courses/6-033-computer-system-engineering-spring-2018/pages/week-6

Os números de palavras por slide são uma síntese das fontes, não valores publicados por elas.
