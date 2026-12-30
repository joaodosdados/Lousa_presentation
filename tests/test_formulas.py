from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from motor import formulas
from motor.build import build


def _ciclo(texto: str):
    protegido, achadas = formulas.proteger(texto)
    return protegido, achadas


class FormulasTests(unittest.TestCase):
    def test_inline_e_bloco(self):
        _, achadas = _ciclo("A energia é $E = mc^2$ e a soma:\n\n$$\\sum_{i=1}^{n} x_i$$\n")
        self.assertEqual(achadas, [("\\sum_{i=1}^{n} x_i", True), ("E = mc^2", False)])

    def test_delimitadores_latex_puros(self):
        _, achadas = _ciclo(r"Veja \(a^2 + b^2\) e \[ c = \sqrt{a^2+b^2} \]")
        self.assertEqual([t for t, _ in achadas], [r"c = \sqrt{a^2+b^2}", "a^2 + b^2"])

    def test_dinheiro_nao_vira_formula(self):
        texto = "Custa US$ 5 ou R$ 10; com US$1,5 e US$2 também; $ solto $ nada."
        protegido, achadas = _ciclo(texto)
        self.assertEqual(achadas, [])
        self.assertEqual(protegido, texto)

    def test_cifrao_escapado_e_codigo_ficam_como_texto(self):
        protegido, achadas = _ciclo("Preço \\$5 e `$x$` e\n```\n$$y$$\n```\n")
        self.assertEqual(achadas, [])
        self.assertIn("&#36;5", protegido)
        self.assertIn("`$x$`", protegido)
        self.assertIn("$$y$$", protegido)

    def test_latim_vira_italico_e_neutraliza_especiais(self):
        _, achadas = _ciclo("Lema: :latim[Per aspera ad astra] e :latim[100% a_b]")
        self.assertEqual(achadas[0], (r"\textit{Per aspera ad astra}", False))
        self.assertEqual(achadas[1], (r"\textit{100\% a\_b}", False))

    def test_sem_formula_nao_embute_katex(self):
        self.assertEqual(formulas.css_e_script(False), ("", ""))

    def test_katex_embutido_offline(self):
        css, script = formulas.css_e_script(True)
        self.assertIn("data:font/woff2;base64,", css)
        self.assertNotIn("url(fonts/", css)
        self.assertIn("katex", script)
        self.assertNotIn("http", css.replace("http://www.w3.org", ""))


class BuildFormulasTests(unittest.TestCase):
    def _html(self, md: str) -> str:
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "d"
            deck.mkdir()
            (deck / "slides.md").write_text(f"---\ntitulo: T\nstyle: minimal\n---\n\n{md}", encoding="utf-8")
            return build(str(deck), output=str(Path(temp) / "o.html")).read_text(encoding="utf-8")

    def test_formula_sobrevive_ao_markdown_e_katex_e_embutido(self):
        html = self._html("# Física\n\nO *total* é $x_1 * y_2$ e\n\n$$\\frac{a_1}{b_2}$$\n")
        self.assertIn('class="math" data-display="0" data-tex="x_1 * y_2"', html)
        self.assertIn('data-display="1" data-tex="\\frac{a_1}{b_2}"', html)
        self.assertNotIn("<em>", html.split('class="math"')[1][:60])
        self.assertIn("katex.render", html)

    def test_deck_sem_formula_fica_leve(self):
        html = self._html("# Oi\n\nCusta US$ 5 e R$ 10.\n")
        self.assertNotIn("katex", html)
        self.assertIn("US$ 5", html)

    def test_tex_malicioso_e_escapado_no_atributo(self):
        html = self._html('# X\n\n$"><script>alert(1)</script>$\n')
        self.assertNotIn("<script>alert(1)</script>", html)


if __name__ == "__main__":
    unittest.main()
