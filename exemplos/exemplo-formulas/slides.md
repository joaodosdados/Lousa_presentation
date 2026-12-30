---
titulo: Fórmulas e latim em LaTeX
lang: pt-BR
style: aula
tema:
  brand: "#1f3a5f"
  highlight: "#f2a900"
  rodape: "Exemplo · Fórmulas em LaTeX"
---

<!-- widget: cover -->

# Fórmulas e latim, em LaTeX

Escreva a matemática como no papel: `$...$` no meio do texto e `$$...$$` em destaque.

<!-- notes -->
Este deck mostra a sintaxe. As fórmulas são desenhadas pelo KaTeX, que vai dentro do HTML (funciona offline e no PDF).
<!-- /notes -->

---

<!-- widget: blocos cols=3 kicker="Álgebra · Equação do 2º grau" -->

## A equação do segundo grau tem duas raízes

Para $ax^2 + bx + c = 0$ com $a \neq 0$, as raízes saem de uma única expressão.

> **Definição**
>
> $$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$
>
> com discriminante $\Delta = b^2 - 4ac$.
{: .def}

> **Exemplo resolvido**
>
> Em $x^2 - 5x + 6 = 0$: $\Delta = 25 - 24 = 1$, logo $x = \frac{5 \pm 1}{2}$, ou seja, $x = 3$ ou $x = 2$.
{: .ex}

> **Erro comum**
>
> Esquecer o sinal de $-b$: com $b = -5$, o numerador começa em $+5$, não em $-5$.
{: .erro}

---

<!-- widget: quote -->

> :latim[Per aspera ad astra]
>
> Pelas dificuldades, até as estrelas. Sêneca (atribuída)

<!-- notes -->
`:latim[...]` escreve a frase em itálico de LaTeX. Caracteres como % & _ são tratados sozinhos.
<!-- /notes -->

---

<!-- widget: default -->

## Somas, limites e integrais

- Soma dos $n$ primeiros inteiros: $\sum_{k=1}^{n} k = \frac{n(n+1)}{2}$
- Limite fundamental: $\lim_{x \to 0} \frac{\sin x}{x} = 1$
- Área sob a parábola: $\int_0^1 x^2\,dx = \frac{1}{3}$
- Em IoT, a amostragem exige $f_s \geq 2 f_{\max}$ (Nyquist)

---

<!-- widget: default -->

## Matrizes e demonstrações

$$A = \begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}, \qquad \det A = 1 \cdot 4 - 2 \cdot 3 = -2$$

$$\text{Se } n \text{ é par, então } n^2 \text{ é par.} \qquad \textit{Quod erat demonstrandum}$$

Dinheiro continua texto comum: US$ 5, R$ 10 ou US$1,5.
