from __future__ import annotations

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from motor import imagens, tema
from motor.build import build
from motor.comum import BuildError

JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64
THEME_XML = (
    '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:themeElements>'
    '<a:clrScheme name="x"><a:dk2><a:srgbClr val="0F62FE"/></a:dk2>'
    '<a:accent1><a:srgbClr val="FF832B"/></a:accent1></a:clrScheme>'
    '<a:fontScheme name="f"><a:majorFont><a:latin typeface="IBM Plex Sans"/></a:majorFont>'
    '<a:minorFont><a:latin typeface="Arial"/></a:minorFont></a:fontScheme>'
    "</a:themeElements></a:theme>"
)


class TemaTests(unittest.TestCase):
    def test_css_com_cores_fonte_e_rodape(self):
        css = tema.tema_css({"brand": "#0F62FE", "highlight": "#ff832b",
                             "fonte": "IBM Plex Sans", "rodape": "IBM · Aula 1"})
        self.assertIn("--brand: #0f62fe;", css)
        self.assertIn('--font: "IBM Plex Sans"', css)
        self.assertIn('--footer: "IBM · Aula 1";', css)
        self.assertIn("--on-highlight: #1b1b1b;", css)  # laranja claro -> texto escuro

    def test_fonte_do_catalogo_vai_embutida(self):
        css = tema.tema_css({"fonte": "ibm plex sans", "fonte_titulo": "Fraunces",
                             "fonte_mono": "JetBrains Mono"})
        for nome in ("IBM Plex Sans", "Fraunces", "JetBrains Mono"):
            self.assertIn(f'font-family: "{nome}"; font-style: normal', css)
        self.assertEqual(css.count("data:font/woff2;base64,"), 3)
        self.assertIn('--font-title: "Fraunces", Georgia, serif;', css)
        self.assertIn('--mono: "JetBrains Mono", ui-monospace', css)

    def test_fonte_fora_do_catalogo_nao_embute(self):
        css = tema.tema_css({"fonte": "Comic Neue", "fonte_titulo": "Comic Neue"})
        self.assertNotIn("@font-face", css)
        self.assertIn('--font-title: "Comic Neue", var(--font);', css)

    def test_catalogo_tem_arquivo_e_licenca(self):
        from motor import fontes
        for nome, (arquivo, _) in fontes.CATALOGO.items():
            self.assertTrue((fontes.PASTA / f"{arquivo}.woff2").is_file(), nome)
            self.assertTrue((fontes.PASTA / f"{arquivo}.LICENSE").is_file(), nome)

    def test_injecao_de_css_e_rejeitada(self):
        for ruim in ({"brand": "red;} body{display:none"}, {"fonte": 'x"; } *{'},
                     {"cor_inventada": "#000000"}):
            with self.assertRaises(tema.TemaError):
                tema.tema_css(ruim)
        css = tema.tema_css({"rodape": 'a"; } </style><script>x'})
        self.assertNotIn("<", css)
        self.assertNotIn("}; ", css)

    def test_extrai_cores_e_fontes_do_pptx(self):
        with tempfile.TemporaryDirectory() as temp:
            arquivo = Path(temp) / "modelo.pptx"
            with zipfile.ZipFile(arquivo, "w") as zf:
                zf.writestr("ppt/theme/theme1.xml", THEME_XML)
            dados = tema.extrair_pptx(arquivo)
        self.assertEqual(dados["cores"]["accent1"], "#ff832b")
        self.assertEqual(dados["fontes"]["titulos"], "IBM Plex Sans")

    def test_pptx_com_entidades_xml_e_rejeitado(self):
        with tempfile.TemporaryDirectory() as temp:
            arquivo = Path(temp) / "mau.pptx"
            with zipfile.ZipFile(arquivo, "w") as zf:
                zf.writestr("ppt/theme/theme1.xml", '<!DOCTYPE x [<!ENTITY a "b">]><a/>')
            with self.assertRaises(tema.TemaError):
                tema.extrair_pptx(arquivo)

    def test_widget_ficha_existe_e_gera_a_estrutura(self):
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "d"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\nstyle: aula\n---\n\n<!-- widget: ficha kicker=\"RECEITA 1\" -->\n\n## Bolo\n\n"
                "- **180 °C** forno\n- **40 min** tempo\n\n### Ingredientes\n\n- ovos\n\n"
                "### Modo de preparo\n\n1. Misture\n\n> **Atenção:** quente\n", encoding="utf-8")
            saida = Path(temp) / "o.html"
            build(str(deck), output=str(saida))
            html = saida.read_text(encoding="utf-8")
        self.assertIn('data-widget="ficha"', html)
        self.assertIn('data-kicker="RECEITA 1"', html)
        for tag in ("<h3>Ingredientes</h3>", "<ol>", "<blockquote>"):
            self.assertIn(tag, html)

    def test_build_aplica_tema_do_frontmatter(self):
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "d"
            deck.mkdir()
            (deck / "slides.md").write_text(
                '---\ntitulo: T\nstyle: aula\ntema:\n  brand: "#006400"\n  rodape: FUNAI\n---\n\n'
                "<!-- widget: cover -->\n\n# Oi\n", encoding="utf-8")
            saida = Path(temp) / "o.html"
            build(str(deck), output=str(saida))
            html = saida.read_text(encoding="utf-8")
            self.assertIn("--brand: #006400;", html)
            self.assertIn('--footer: "FUNAI";', html)
            (deck / "slides.md").write_text(
                '---\nstyle: aula\ntema:\n  brand: "x;}"\n---\n\n# Oi\n', encoding="utf-8")
            with self.assertRaises(BuildError):
                build(str(deck), output=str(saida))


class ImagensTests(unittest.TestCase):
    def _resposta(self, licenca="CC BY-SA 4.0", mime="image/jpeg", largura=2000):
        return json.dumps({"query": {"pages": {"1": {"index": 1, "imageinfo": [{
            "mime": mime, "width": largura, "thumburl": "https://upload.wikimedia.org/x.jpg",
            "extmetadata": {"LicenseShortName": {"value": licenca},
                            "Artist": {"value": '<a href="x">Maria</a>'}}}]}}}}).encode()

    def test_baixa_imagem_livre_com_credito(self):
        def falso(url, timeout=20):
            return self._resposta() if "api.php" in url else JPEG
        with tempfile.TemporaryDirectory() as temp, patch.object(imagens, "_get", falso):
            texto, avisos = imagens.resolver("![aldeia](commons:indigenous village)", Path(temp))
            self.assertTrue((Path(temp) / "web-01.jpg").is_file())
        self.assertIn("![aldeia](web-01.jpg)", texto)
        self.assertIn("Maria · CC BY-SA 4.0 · Wikimedia Commons", texto)
        self.assertEqual(avisos, [])

    def test_licenca_restritiva_nao_e_usada(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(imagens, "_get", lambda url, timeout=20: self._resposta("All rights reserved")):
            texto, avisos = imagens.resolver("![x](commons:algo)", Path(temp))
        self.assertEqual(texto.strip(), "")
        self.assertEqual(len(avisos), 1)

    def test_arquivo_que_nao_e_imagem_e_descartado(self):
        def falso(url, timeout=20):
            return self._resposta() if "api.php" in url else b"<html>nao sou imagem</html>"
        with tempfile.TemporaryDirectory() as temp, patch.object(imagens, "_get", falso):
            self.assertIsNone(imagens.buscar("x", Path(temp), "web-01"))

    def test_host_fora_da_lista_e_bloqueado(self):
        for url in ("https://evil.example/x.jpg", "http://upload.wikimedia.org/x.jpg"):
            with self.assertRaises(ValueError):
                imagens._get(url)

    def test_miniaturas_do_commons_sao_permitidas(self):
        resposta = MagicMock()
        resposta.read.return_value = b"x"
        resposta.__enter__.return_value = resposta
        with patch("urllib.request.urlopen", return_value=resposta):
            self.assertEqual(imagens._get("https://thumb.wikimedia.org/a/b/320px-x.jpg"), b"x")


class GerarTests(unittest.TestCase):
    def test_pipeline_com_ia_simulada(self):
        from motor import cli, gerar
        lista = ([
            'tema:\n  brand: "#006400"\n  highlight: "#c8a415"\n  rodape: "FUNAI"\nobservacao: "verde institucional"',
            "<!-- widget: cover -->\n\n# Povos indígenas\n\n---\n\n<!-- widget: cards -->\n\n## Direitos\n\n- **A** um\n- **B** dois",
        ])
        respostas = iter(lista)
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(gerar, "AULAS", Path(temp)), \
                patch.object(gerar, "completar", lambda *a, **k: next(respostas, lista[-1])), \
                patch.object(gerar, "carregar_env"), \
                patch.object(gerar, "carregar_config", lambda: {"estilo": "aula", "imagens_web": False}), \
                patch.object(gerar, "build", lambda d: Path(d) / "x.html"):
            logo = Path(temp) / "minha-logo.svg"
            logo.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
            with patch.object(sys, "argv", ["lousa.py", "gerar", "Aula para a FUNAI", "--nome", "funai",
                                            "--logo", str(logo), "--sem-revisao"]):
                self.assertEqual(cli.main(), 0)
            texto = (Path(temp) / "funai" / "slides.md").read_text(encoding="utf-8")
            self.assertIn("style: aula", texto)
            self.assertIn("brand: '#006400'", texto)
            self.assertIn("titulo: Povos indígenas", texto)
            self.assertTrue((Path(temp) / "funai" / "assets" / "logo.svg").is_file())

    def test_numero_de_slides_so_e_enviado_se_pedido_pela_opcao(self):
        from motor import cli, gerar
        for extra, esperado in (([], "cerca de 20"), (["--slides", "12"], "Número aproximado de slides: 12")):
            prompts = []

            def falso(prompt, *a, **k):
                prompts.append(prompt)
                return "tema:\n  brand: '#006400'\n" if len(prompts) == 1 else "<!-- widget: cover -->\n\n# Oi"

            with tempfile.TemporaryDirectory() as temp, \
                    patch.object(gerar, "AULAS", Path(temp)), \
                    patch.object(gerar, "completar", falso), \
                    patch.object(gerar, "carregar_env"), \
                    patch.object(gerar, "carregar_config", lambda: {"estilo": "aula", "imagens_web": False}), \
                    patch.object(gerar, "build", lambda d: Path(d) / "x.html"), \
                    patch.object(sys, "argv", ["lousa.py", "gerar", "Aula em 15 slides", "--nome", "x",
                                               "--sem-revisao", *extra]):
                self.assertEqual(cli.main(), 0)
            self.assertIn(esperado, prompts[1])
            self.assertNotIn("Número aproximado de slides: 20", prompts[1])

    def test_nome_do_professor_vai_ao_prompt_e_ao_frontmatter(self):
        from motor import cli, gerar
        for config_extra, nome in (({"professor": "  Prof.  Teste "}, "Prof. Teste"), ({}, None)):
            prompts = []

            def falso(prompt, *a, **k):
                prompts.append(prompt)
                return "tema:\n  brand: '#006400'\n" if len(prompts) == 1 else "<!-- widget: cover -->\n\n# Oi"

            with tempfile.TemporaryDirectory() as temp, \
                    patch.object(gerar, "AULAS", Path(temp)), \
                    patch.object(gerar, "completar", falso), \
                    patch.object(gerar, "carregar_env"), \
                    patch.object(gerar, "carregar_config",
                                 lambda: {"estilo": "aula", "imagens_web": False, **config_extra}), \
                    patch.object(gerar, "build", lambda d: Path(d) / "x.html"), \
                    patch.object(sys, "argv", ["lousa.py", "gerar", "Aula", "--nome", "x", "--sem-revisao"]):
                self.assertEqual(cli.main(), 0)
                texto = (Path(temp) / "x" / "slides.md").read_text(encoding="utf-8")
            if nome:
                self.assertIn(f"autor da aula (coloque este nome na capa, no slide 1): {nome}", prompts[1])
                self.assertIn(f"autor: {nome}", texto)
            else:
                self.assertNotIn("Professor autor da aula", prompts[1])
                self.assertNotIn("autor:", texto)


if __name__ == "__main__":
    unittest.main()
