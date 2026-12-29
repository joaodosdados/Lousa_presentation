from __future__ import annotations

import base64
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from motor import imagens_ia
from motor.llm import LLMError

JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64
CONFIG = {"imagens_ia": {"ativo": True, "chave_env": "CHAVE_TESTE", "max_por_deck": 2}}
RESPOSTA = {"data": [{"b64_json": base64.b64encode(JPEG).decode()}]}


class ImagensIATests(unittest.TestCase):
    def setUp(self):
        patcher = patch.dict(os.environ, {"CHAVE_TESTE": "segredo-de-teste"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_gera_aplica_direcao_de_arte_e_usa_cache(self):
        chamadas = []

        def falso(url, headers, carga, timeout):
            chamadas.append((url, headers, carga))
            return RESPOSTA

        with tempfile.TemporaryDirectory() as temp, patch.object(imagens_ia, "_post", falso):
            texto = "![bolo](ia:a chocolate cake on a table)"
            saida, avisos = imagens_ia.resolver(texto, Path(temp), CONFIG, "warm editorial light")
            arquivo = saida.split("(")[1].split(")")[0]
            self.assertTrue(arquivo.startswith("ia-") and arquivo.endswith(".jpg"))
            self.assertEqual((Path(temp) / arquivo).read_bytes(), JPEG)
            self.assertIn("Imagem gerada por IA (gpt-image-1)", saida)
            self.assertEqual(avisos, [])
            url, headers, carga = chamadas[0]
            self.assertEqual(url, "https://api.openai.com/v1/images/generations")
            self.assertEqual(headers["Authorization"], "Bearer segredo-de-teste")
            self.assertIn("warm editorial light", carga["prompt"])
            self.assertIn("No text", carga["prompt"])
            self.assertEqual((carga["size"], carga["output_format"]), ("1536x1024", "jpeg"))
            imagens_ia.resolver(texto, Path(temp), CONFIG, "warm editorial light")
            self.assertEqual(len(chamadas), 1)  # segunda vez veio do cache

    def test_resposta_que_nao_e_jpeg_e_descartada(self):
        ruim = {"data": [{"b64_json": base64.b64encode(b"<html>oi</html>").decode()}]}
        with tempfile.TemporaryDirectory() as temp, patch.object(imagens_ia, "_post", lambda *a: ruim):
            texto, avisos = imagens_ia.resolver("![x](ia:cena)", Path(temp), CONFIG)
            self.assertEqual(list(Path(temp).iterdir()), [])
        self.assertEqual(texto.strip(), "")
        self.assertEqual(len(avisos), 1)

    def test_falha_interrompe_as_proximas(self):
        def falha(*a):
            raise LLMError("HTTP 429")

        entrada = "![a](ia:um)\n\n![b](ia:dois)"
        with tempfile.TemporaryDirectory() as temp, patch.object(imagens_ia, "_post", falha):
            texto, avisos = imagens_ia.resolver(entrada, Path(temp), CONFIG)
        self.assertEqual(texto.strip(), "")
        self.assertEqual(len(avisos), 2)

    def test_respeita_o_limite_por_deck(self):
        entrada = "\n\n".join(f"![x](ia:cena {i})" for i in range(3))
        with tempfile.TemporaryDirectory() as temp, patch.object(imagens_ia, "_post", lambda *a: RESPOSTA):
            texto, avisos = imagens_ia.resolver(entrada, Path(temp), CONFIG)
        self.assertEqual(texto.count("<small"), 2)
        self.assertEqual(len(avisos), 1)

    def test_config_invalida_ou_sem_chave_falha_antes_de_gastar(self):
        for ruim in ({"tamanho": "99x99"}, {"qualidade": "ultra"}, {"base_url": "http://x"}):
            with self.assertRaises(LLMError):
                imagens_ia.validar({"imagens_ia": {"chave_env": "CHAVE_TESTE", **ruim}})
        with self.assertRaises(LLMError):
            imagens_ia.validar({"imagens_ia": {"chave_env": "CHAVE_QUE_NAO_EXISTE"}})

    def test_ativo_so_com_config_ou_flag(self):
        self.assertFalse(imagens_ia.ativo({}))
        self.assertFalse(imagens_ia.ativo({"imagens_ia": {"ativo": False}}))
        self.assertTrue(imagens_ia.ativo({}, forcar=True))
        self.assertTrue(imagens_ia.ativo(CONFIG))

    def test_pipeline_gerar_com_imagens_ia(self):
        from motor import cli, gerar
        prompts = []

        def falso(url, headers, carga, timeout):
            prompts.append(carga["prompt"])
            return RESPOSTA

        lista = ([
            'tema:\n  brand: "#5a1f3d"\n  highlight: "#e8896b"\n'
            'direcao_arte: "editorial photography, burgundy and peach palette"\nobservacao: "x"',
            "<!-- widget: cover -->\n\n# Bolos\n\n---\n\n<!-- widget: media -->\n\n## Massa\n\n"
            "![massa](ia:cake batter in a bowl)",
        ])
        respostas = iter(lista)
        config = {"estilo": "aula", "imagens_web": False,
                  "imagens_ia": {"ativo": False, "chave_env": "CHAVE_TESTE"}}
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(gerar, "AULAS", Path(temp)), \
                patch.object(gerar, "completar", lambda *a, **k: next(respostas, lista[-1])), \
                patch.object(gerar, "carregar_env"), \
                patch.object(gerar, "carregar_config", lambda: config), \
                patch.object(gerar, "build", lambda d: Path(d) / "x.html"), \
                patch.object(imagens_ia, "_post", falso), \
                patch.object(sys, "argv", ["lousa.py", "gerar", "Aula de bolos", "--nome", "bolos",
                                           "--imagens-ia", "--sem-revisao"]):
            self.assertEqual(cli.main(), 0)
            texto = (Path(temp) / "bolos" / "slides.md").read_text(encoding="utf-8")
            self.assertIn("direcao_arte: editorial photography, burgundy and peach palette", texto)
            self.assertIn("Imagem gerada por IA", texto)
            self.assertNotIn("(ia:", texto)
            self.assertEqual(len(list((Path(temp) / "bolos" / "assets").glob("ia-*.jpg"))), 1)
        self.assertIn("burgundy and peach palette", prompts[0])


if __name__ == "__main__":
    unittest.main()
