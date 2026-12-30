# Como pedir uma aula

O `gerar` recebe **um texto livre** e decide sozinho o visual (cores, fonte, rodapé), o roteiro,
os layouts de cada slide e as imagens. Quanto mais claro o pedido, melhor o resultado.

```bash
python3 lousa.py gerar "<seu pedido>"
```

**Sem saber o que escrever?** Rode `python3 lousa.py novo`: ele pergunta tema, público, duração,
caso condutor e objetivo, monta o pedido (já exigindo pergunta de abertura, verificação, atividade
e referências) e chama o `gerar`. Use `--mostrar-pedido` para ver o texto sem gastar a IA e
`--sem-ia` para só criar o esqueleto do `slides.md`.

## O que a IA entende do pedido

| Se você disser… | O sistema usa para… |
|---|---|
| **A organização** (IBM, FUNAI, sua faculdade) | escolher cores, fonte e rodapé da marca. Confira o resultado: a IA pode errar uma cor. |
| **O público e o nível** (calouros, servidores, técnicos) | vocabulário, profundidade e exemplos |
| **O objetivo** ("ao final, o aluno sabe…") | o roteiro e as atividades |
| **O tom** (técnico, acolhedor, descontraído) | o jeito de escrever os textos |
| **Quantos slides** | o tamanho. Sem número, a IA usa cerca de 20. |
| **Matemática ou latim** ("com fórmulas", "citações em latim") | fórmulas em LaTeX (`$...$`, `$$...$$`) e `:latim[...]` |
| **Os tópicos, em ordem** | o roteiro, nessa sequência |
| **O tipo de slide** ("uma linha do tempo", "uma ficha por receita") | a escolha do layout (widget) |
| **Cores, estilo, o que evitar** | o tema e o conteúdo |

Layouts que a IA conhece e que você pode citar pelo nome: `cover` (capa), `hero` (foto em tela
cheia com afirmação), `chapter` (abertura de bloco), `visual` (uma imagem grande), `media` (foto +
texto), `cards`, `stats` (números grandes), `flow` (passos com setas), `timeline` (linha do tempo),
`compare` (dois painéis), `activity` (atividade com entrega), `quote`, `agenda`, `ficha`
(receita, exercício, procedimento), `code` e `default` (lista).

## Modelo de pedido (copie e preencha)

```
Aula: <assunto>
Para: <organização> · Público: <quem assiste e o nível deles>
Objetivo: ao final, a turma consegue <o que deve saber ou fazer>
Tamanho: <N> slides (~<X> minutos)
Tom: <técnico | acolhedor | descontraído | formal>
Roteiro: 1) <tópico> 2) <tópico> 3) <tópico>
Incluir: <exemplos reais, uma atividade prática, um quiz final…>
Evitar: <jargão, assuntos fora do escopo…>
Visual: <opcional: cores, estilo, "usar fotos reais" ou "ilustrações">
```

Você não precisa preencher tudo. **Público, objetivo e organização** são os que mais mudam o resultado.

## Exemplos

### Aula técnica para uma empresa

```bash
python3 lousa.py gerar "Aula de introdução a redes para novos analistas da IBM, nível iniciante.
Objetivo: ao final, entender endereço IP, DNS e o caminho de um pacote.
20 slides, tom técnico mas leve. Incluir um exemplo do dia a dia, uma atividade em dupla
com 'traceroute' e um slide final de resumo. Evitar jargão sem explicação."
```

### Oficina para um órgão público

```bash
python3 lousa.py gerar "Oficina sobre direitos dos povos indígenas para servidores da FUNAI,
15 slides, tom respeitoso e acolhedor. Começar com um marco histórico em linha do tempo,
usar um comparativo entre direitos e deveres do Estado e fechar com perguntas para debate." \
  --logo logo-funai.svg
```

### Conteúdo em fichas (receitas, exercícios, procedimentos)

```bash
python3 lousa.py gerar "Caderno de 8 receitas de bolo caseiro para iniciantes, cada receita em
uma ficha (temperatura, tempo no forno e rendimento, ingredientes e modo de preparo numerado).
Visual caloroso, tons de vinho e pêssego, títulos em fonte serifada." --imagens-ia
```

```bash
python3 lousa.py gerar "Aula de 6 exercícios de mobilidade para dor lombar leve, em fichas:
séries, repetições e descanso, atenção à execução e passo a passo. Incluir em cada ficha um
aviso para parar se houver dor forte. Tom acolhedor, para adultos sedentários."
```

> Conteúdo de **saúde, jurídico ou segurança** deve ser revisado por um profissional antes de ir para a
> sala. A IA pode errar.

### Seguindo o modelo de PowerPoint da empresa

```bash
python3 lousa.py gerar "Treinamento de segurança da informação para toda a empresa, 12 slides" \
  --referencia modelo-empresa.pptx --logo logo.svg
```

## Dicas

- **Seja específico no público.** "Alunos do 1º semestre de TI" funciona melhor que "estudantes".
- **Peça uma atividade** e um **fechamento** (resumo, quiz ou perguntas): a IA tende a esquecer.
- **Cite o tipo de slide** quando importa ("linha do tempo", "comparativo", "ficha").
- **Imagens.** Por padrão a IA pede fotos livres do Wikimedia Commons, com crédito. Use `--imagens ./pasta`
  para suas próprias fotos e `--imagens-ia` para ilustrações geradas (cobradas pelo provedor).
  Descreva o estilo no pedido se tiver preferência ("fotografia editorial", "ilustração plana").
- **Não coloque dados pessoais ou sigilosos no pedido.** Ele é enviado ao provedor de IA escolhido.
  Para nada sair da máquina, use `provedor: ollama`.
- **Número de slides.** Diga no pedido ou use `--slides 12`. Evite os dois com valores diferentes:
  a IA recebe as duas informações.

## Depois de gerar

1. Leia o tema que o comando imprimiu e confira cores e fonte.
2. Abra o HTML em `saida/` e passe os slides. Ajuste o texto direto em `aulas/<nome>/slides.md`.
3. Rode `python3 lousa.py build aulas/<nome>` para regerar e `python3 lousa.py pdf aulas/<nome>` para
   o PDF.
4. Se um slide ficou ruim, reescreva só ele no `slides.md`. Para refazer tudo com um pedido melhor,
   use `--forcar`.

## Pedido fraco × pedido bom

| Fraco | Bom |
|---|---|
| "Faz uma aula de redes" | "Aula de redes para calouros de TI da UniFacimp, 18 slides, tom descontraído, com uma atividade prática e quiz final" |
| "Slides sobre bolo" | "6 receitas de bolo para iniciantes, uma ficha por receita, visual caloroso, fotos geradas por IA" |
| "Apresentação da empresa" | "Apresentação institucional para novos funcionários da empresa X, 10 slides, com linha do tempo e números-chave. Modelo de cores no .pptx anexo" |
