from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from motor import revisar
from motor.check import ChromeError

SLIDES = (
    "---\ntitulo: T\nstyle: aula\n---\n\n"
    "<!-- widget: cover -->\n\n# Capa\n\n---\n\n"
    "<!-- widget: cards -->\n\n## Direitos\n\n- **A** um texto bem longo e cheio de palavras\n"
    "- **B** outro texto igualmente longo e cheio de palavras\n\n![foto](web-01.jpg)\n\n"
    '<small class="credit">Foto: X</small>\n'
)
ITEM = {"slide": 2, "scrollHeight": 1200, "clientHeight": 900, "scrollWidth": 1600, "clientWidth": 1600}
CURTO = ("<!-- widget: cards -->\n\n## Direitos\n\n- **A** um\n- **B** dois\n\n![foto](web-01.jpg)\n\n"
         '<small class="credit">Foto: X</small>')


def _usar(temp: str, auditorias: list, resposta: str):
    pasta = Path(temp) / "d"
    pasta.mkdir()
    (pasta / "slides.md").write_text(SLIDES, encoding="utf-8")
    fila = iter(auditorias)

    def auditar(_):
        item = next(fila)
        if isinstance(item, Exception):
            raise item
        return {"slides": 2, "overflow": item}

    return pasta, patch.object(revisar, "auditar", auditar), \
        patch.object(revisar, "completar", lambda *a, **k: resposta)


def _corrigir(pasta):
    return revisar.corrigir(pasta, lambda d: Path(d) / "x.html", {}, {"cards": {"descricao": "grade"}},
                            "default")


class RevisarTests(unittest.TestCase):
    def test_divide_e_junta_sem_perder_nada(self):
        cab, blocos = revisar.dividir(SLIDES)
        self.assertEqual(len(blocos), 2)
        self.assertEqual(revisar.dividir(revisar.juntar(cab, blocos)), (cab, blocos))

    def test_encurta_o_slide_que_estoura(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta, p_auditar, p_ia = _usar(temp, [[ITEM], []], CURTO)
            with p_auditar, p_ia:
                self.assertEqual(_corrigir(pasta), [])
            texto = (pasta / "slides.md").read_text(encoding="utf-8")
        self.assertIn("**A** um\n", texto)
        self.assertNotIn("bem longo", texto)
        self.assertIn("# Capa", texto)  # os outros slides ficam como estavam
        self.assertTrue(texto.startswith("---\ntitulo: T"))

    def test_reescrita_que_perde_a_imagem_e_rejeitada(self):
        sem_imagem = "<!-- widget: cards -->\n\n## Direitos\n\n- **A** um"
        with tempfile.TemporaryDirectory() as temp:
            pasta, p_auditar, p_ia = _usar(temp, [[ITEM], [ITEM]], sem_imagem)
            with p_auditar, p_ia:
                avisos = _corrigir(pasta)
            texto = (pasta / "slides.md").read_text(encoding="utf-8")
        self.assertEqual(texto, SLIDES)
        self.assertEqual(len(avisos), 1)
        self.assertIn("slide 2", avisos[0])

    def test_reescrita_maior_ou_com_widget_trocado_e_rejeitada(self):
        antigo = revisar.dividir(SLIDES)[1][1]
        self.assertFalse(revisar.aceitavel(antigo, antigo + " e mais texto", "default"))
        self.assertFalse(revisar.aceitavel(antigo, CURTO.replace("cards", "stats"), "default"))
        self.assertFalse(revisar.aceitavel(antigo, CURTO + "\n\n---\n\n# Outro", "default"))
        self.assertTrue(revisar.aceitavel(antigo, CURTO, "default"))

    def test_sem_chrome_nao_derruba_o_gerar(self):
        with tempfile.TemporaryDirectory() as temp:
            pasta, p_auditar, p_ia = _usar(temp, [ChromeError("Chrome não encontrado")], CURTO)
            with p_auditar, p_ia:
                avisos = _corrigir(pasta)
        self.assertEqual(len(avisos), 1)
        self.assertIn("ignorada", avisos[0])


if __name__ == "__main__":
    unittest.main()
