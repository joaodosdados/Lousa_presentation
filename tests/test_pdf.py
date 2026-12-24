from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from motor import cli, pdf


def _deck(raiz: Path) -> Path:
    deck = raiz / "d"
    deck.mkdir()
    (deck / "slides.md").write_text(
        "---\ntitulo: T\nstyle: aula\n---\n\n<!-- widget: cover -->\n\n# Oi\n", encoding="utf-8")
    return deck


class PdfTests(unittest.TestCase):
    def test_chama_o_chrome_com_outline_e_gera_o_pdf(self):
        with tempfile.TemporaryDirectory() as temp:
            deck, saida = _deck(Path(temp)), Path(temp) / "x" / "aula.pdf"
            chamadas = []

            def falso(comando, **_):
                chamadas.append(comando)
                alvo = next(a for a in comando if a.startswith("--print-to-pdf="))
                Path(alvo.split("=", 1)[1]).write_bytes(b"%PDF-1.4")
                return MagicMock(returncode=0, stderr="")

            with patch.object(pdf, "find_chrome", lambda: "/chrome"), \
                    patch("motor.build.SAIDA", Path(temp) / "saida"), \
                    patch.object(pdf.subprocess, "run", falso):
                self.assertEqual(pdf.exportar(str(deck), saida=str(saida)), 0)
            self.assertTrue(saida.is_file())
            comando = chamadas[0]
            self.assertIn("--generate-pdf-document-outline", comando)
            self.assertIn("--export-tagged-pdf", comando)
            self.assertNotIn("--no-sandbox", comando)  # o Chrome mantém o próprio isolamento

    def test_sem_chrome_falha_com_mensagem(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(pdf, "find_chrome", lambda: None):
            self.assertEqual(pdf.exportar(str(_deck(Path(temp)))), 1)

    def test_falha_do_chrome_devolve_erro(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(pdf, "find_chrome", lambda: "/chrome"), \
                patch("motor.build.SAIDA", Path(temp) / "saida"), \
                patch.object(pdf, "SAIDA", Path(temp) / "saida"), \
                patch.object(pdf.subprocess, "run", lambda *a, **k: MagicMock(returncode=1, stderr="boom")):
            self.assertEqual(pdf.exportar(str(_deck(Path(temp)))), 1)

    def test_comando_pdf_existe_no_cli(self):
        with patch.object(cli, "exportar", lambda *a: 0), \
                patch.object(sys, "argv", ["lousa.py", "pdf", "aulas/x", "--saida", "o.pdf"]):
            self.assertEqual(cli.main(), 0)


if __name__ == "__main__":
    unittest.main()
