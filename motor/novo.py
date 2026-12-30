"""`lousa.py novo`: assistente de aula. Faz 5 perguntas, monta o pedido do `gerar` e, sem IA, cria o esqueleto.

O pedido sempre exige a estrutura que o projeto considera mínima: pergunta de abertura, caso condutor,
verificação com gabarito, atividade, fechamento que retoma a pergunta e referências com [S#].
"""
from __future__ import annotations

import re
import unicodedata
from typing import Callable, Optional

import yaml

PERGUNTAS = (
    ("tema", "1/5 Qual é o tema da aula? ", True),
    ("publico", "2/5 Para quem? (curso, semestre, nível da turma) ", True),
    ("duracao", "3/5 Quantos minutos tem a aula? [100] ", False),
    ("caso", "4/5 Qual caso ou situação-problema vai conduzir a aula? (Enter = a IA escolhe) ", False),
    ("objetivo", "5/5 Ao final, o aluno consegue... ", True),
)
DURACAO_PADRAO = 100
TEMA_PADRAO = {"brand": "#1f3a5f", "highlight": "#f2a900"}


class RespostaInvalida(ValueError):
    """Resposta vazia ou fora do esperado (mensagem segura para exibir)."""


def _limpar(texto: Optional[str]) -> str:
    return " ".join(str(texto or "").split())[:300]


def validar(respostas: dict) -> dict:
    """Normaliza as respostas (uma linha cada) e confere as obrigatórias e a duração."""
    r = {chave: _limpar(respostas.get(chave)) for chave, _, _ in PERGUNTAS}
    for chave, _, obrigatoria in PERGUNTAS:
        if obrigatoria and not r[chave]:
            raise RespostaInvalida(f"falta responder: {chave}")
    try:
        minutos = int(r["duracao"] or DURACAO_PADRAO)
    except ValueError:
        raise RespostaInvalida("a duração deve ser um número de minutos") from None
    if not 10 <= minutos <= 400:
        raise RespostaInvalida("a duração deve ficar entre 10 e 400 minutos")
    r["duracao"] = str(minutos)
    return r


def perguntar(respostas: dict, entrada: Callable[[str], str] = input) -> dict:
    """Pergunta só o que não veio pelas opções; as obrigatórias repetem até serem respondidas."""
    saida = dict(respostas)
    for chave, texto, obrigatoria in PERGUNTAS:
        while not _limpar(saida.get(chave)):
            resposta = _limpar(entrada(texto))
            if resposta or not obrigatoria:
                saida[chave] = resposta
                break
            print("    (esta resposta é obrigatória)")
    return saida


def nome_da_pasta(tema: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", tema).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")[:50] or "aula"


def montar_pedido(r: dict) -> str:
    minutos = int(r["duracao"])
    caso = (f"Caso condutor (volta em todos os blocos da aula): {r['caso']}\n" if r["caso"] else
            "Caso condutor: escolha um cenário concreto e realista, marque-o como fictício e use-o do início ao fim.\n")
    return (
        f"Aula: {r['tema']}\n"
        f"Público: {r['publico']}\n"
        f"Objetivo: ao final, o aluno consegue {r['objetivo']}\n"
        f"Duração: {minutos} minutos (cerca de {max(8, round(minutos / 2.5))} slides)\n"
        f"{caso}"
        "Estrutura obrigatória: capa; pergunta de abertura logo após a capa; caso condutor; blocos de conteúdo, "
        "cada um com exemplo resolvido e com números; um slide de Verificação (alternativas A a D, gabarito e "
        "motivo de cada distrator nas notas) ao fim de cada bloco; atividade com níveis e gabarito nas notas; "
        "fechamento que responde à pergunta de abertura; slides finais de Referências com código [S#], "
        "endereço, o que a fonte sustenta e o limite dela. Fórmulas em LaTeX e frases em latim com :latim[...]."
    )


def esqueleto(r: dict, professor: str = "") -> str:
    """slides.md pronto para preencher à mão, com a estrutura mínima de uma boa aula."""
    meta = {"titulo": r["tema"], "lang": "pt-BR", "style": "aula",
            "tema": {**TEMA_PADRAO, "rodape": r["tema"][:60]}}
    if professor:
        meta["autor"] = professor
    front = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
    caso = r["caso"] or "[descreva o caso condutor: quem, onde, qual problema]"
    autor = f" · {professor}" if professor else ""
    return f"""---
{front}---

<!-- widget: cover -->

# {r['tema']}

### {r['publico']}

{r['duracao']} minutos{autor}

---

<!-- widget: quote -->

> [Escreva a pergunta de abertura: uma situação que a turma ainda não sabe resolver]
>
> Anote a resposta de vocês: voltamos a ela no fim da aula.

<!-- notes -->
Pergunte, espere 1 minuto e anote as respostas no quadro. No fechamento, compare com o que a turma aprendeu.
<!-- /notes -->

---

<!-- widget: default origem="ficticio" kicker="Caso condutor" -->

## [Afirmação que apresenta o caso e o problema a resolver]

{caso}

<!-- notes -->
Se o caso é inventado, mantenha origem="ficticio" no comentário do widget (aparece a etiqueta CASO FICTÍCIO).
Dados reais levam [S#] e entram na tabela de referências.
<!-- /notes -->

---

<!-- widget: default kicker="Objetivo" -->

## Ao final da aula você consegue {r['objetivo']}

- [Primeiro passo que leva ao objetivo]
- [Segundo passo]
- [Terceiro passo]

---

<!-- widget: blocos cols=3 kicker="Bloco 1" -->

## [Afirmação completa do primeiro bloco, com pelo menos 6 palavras]

[Uma frase de abertura. Fórmulas entram em LaTeX, por exemplo $E = mc^2$.]

> **Definição**
>
> [Defina o conceito em uma frase.]
{{: .def}}

> **Exemplo resolvido**
>
> [Conta com 2 ou mais números, passo a passo.]
{{: .ex}}

> **Erro comum**
>
> [O erro que a turma costuma cometer, com um exemplo real.]
{{: .erro}}

<!-- notes -->
[Roteiro do professor: o que falar, quanto tempo, a pergunta para a turma e a resposta esperada.]
<!-- /notes -->

---

<!-- widget: default kicker="Verificação · Votação rápida" -->

## [Pergunta de verificação do bloco 1?]

[Contexto em uma frase. Vote em 30 segundos e discuta com a dupla.]

- **A)** [Alternativa]
- **B)** [Alternativa]
- **C)** [Alternativa]
- **D)** [Alternativa]

<!-- notes -->
Gabarito: [letra]. Explique por que cada alternativa errada é tentadora (o motivo de cada distrator).
<!-- /notes -->

---

<!-- widget: activity origem="ficticio" kicker="Atividade em grupo" -->

## [Afirmação que diz o que a equipe vai produzir em N minutos]

1. **Nível 1 · guiado**
   [Tarefa com apoio.]
2. **Nível 2 · adaptado**
   [Tarefa com cálculo.]
3. **Nível 3 · autônomo**
   [Tarefa aberta, com justificativa.]

> **Pré-requisitos**
>
> Slides [números dos slides onde cada coisa foi ensinada].
>
> **Dados**
>
> [Os números que a equipe usa.]
>
> **Critérios**
>
> [Pontos de cada nível, somando 10.]
>
> **Entrega**
>
> [O que entregar e em que formato.]

<!-- notes -->
Gabarito: Nível 1: [...]. Nível 2: [conta completa]. Nível 3: [resposta esperada]. Erros esperados: [...].
<!-- /notes -->

---

<!-- widget: quote -->

> Voltando à pergunta do começo: [o que a turma sabe agora que não sabia].

---

<!-- widget: default density=tight kicker="Referências (1/1)" -->

## [Fontes que sustentam os números e as afirmações da aula]

| Cód. | Fonte e endereço | Sustenta | Limite |
|---|---|---|---|
| **S1** | [Autor, título, ano · endereço] | [o que a fonte prova] | [o que ela não prova] |

<!-- notes -->
Cada número real do deck leva [S#] no texto e uma linha nesta tabela.
<!-- /notes -->
"""
