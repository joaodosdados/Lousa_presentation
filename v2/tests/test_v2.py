from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


V2_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V2_DIR))

from build import BuildError, build  # noqa: E402
from style import import_mcp, install  # noqa: E402


class MotorV2Tests(unittest.TestCase):
    def test_demo_build_is_standalone(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "demo.html"
            build(str(V2_DIR / "decks" / "demo"), output=str(output))
            html = output.read_text(encoding="utf-8")
            self.assertIn('data-widget="cover"', html)
            self.assertIn("data:image/jpeg;base64,", html)
            self.assertNotIn('src="http://', html)
            self.assertNotIn('src="https://', html)

    def test_local_style_install(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "styles"
            installed = install(str(V2_DIR / "styles" / "minimal"), destination, False)
            self.assertEqual(installed.name, "minimal")
            self.assertTrue((installed / "style.yaml").is_file())

    def test_mcp_bundle_import(self):
        files = {
            "style.yaml": (
                "schema: 1\nid: mcp-test\nname: MCP Test\n"
                "css: theme.css\nwidgets: widgets.yaml\ndefault_widget: default\n"
            ),
            "widgets.yaml": "widgets:\n  default:\n    descricao: Teste\n",
            "theme.css": ".slide { background: white; color: black; }\n",
        }
        payload = {
            "schema": 1,
            "style_id": "mcp-test",
            "files": [{"path": path, "text": text} for path, text in files.items()],
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bundle = root / "bundle.json"
            bundle.write_text(json.dumps(payload), encoding="utf-8")
            installed = import_mcp(bundle, root / "styles", False)
            self.assertEqual(installed.name, "mcp-test")

    def test_unknown_widget_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "deck"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\ntitulo: Teste\nstyle: minimal\n---\n"
                "<!-- widget: inexistente -->\n\n# Teste\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(BuildError, "widget `inexistente` não existe"):
                build(str(deck), output=str(Path(temp) / "out.html"))

    def test_remote_image_fails_offline_build(self):
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "deck"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\ntitulo: Teste\nstyle: minimal\n---\n"
                "# Teste\n\n![remota](https://example.com/image.png)\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(BuildError, "asset remoto não é permitido"):
                build(str(deck), output=str(Path(temp) / "out.html"))

    @patch("build.urlopen")
    def test_remote_tech_icon_is_fetched_and_embedded_without_disk_cache(self, urlopen):
        response = MagicMock()
        response.read.return_value = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            b'<path fill="#336791" d="M1 1h22v22H1z"/></svg>'
        )
        urlopen.return_value.__enter__.return_value = response

        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "deck"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\ntitulo: Ícones\nstyle: minimal\n---\n"
                "# Stack :tech[postgresql]\n\n"
                "Banco :icon[material-symbols:database]\n",
                encoding="utf-8",
            )
            output = Path(temp) / "out.html"
            build(str(deck), output=str(output))
            html = output.read_text(encoding="utf-8")

            self.assertIn('data-icon="logos:postgresql"', html)
            self.assertIn('data-icon="material-symbols:database"', html)
            self.assertIn('class="remote-icon remote-icon--tech"', html)
            self.assertNotIn("api.iconify.design", html)
            self.assertFalse((deck / "assets").exists())
            self.assertEqual(urlopen.call_count, 2)

    @patch("build.urlopen")
    def test_repeated_icon_is_downloaded_once_per_build(self, urlopen):
        response = MagicMock()
        response.read.return_value = (
            b'<svg viewBox="0 0 24 24"><path d="M0 0h24v24H0z"/></svg>'
        )
        urlopen.return_value.__enter__.return_value = response

        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "deck"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\nstyle: minimal\n---\n# :tech[python] :tech[python]\n",
                encoding="utf-8",
            )
            build(str(deck), output=str(Path(temp) / "out.html"))
            self.assertEqual(urlopen.call_count, 1)

    @patch("build.urlopen")
    def test_icon_syntax_inside_code_is_not_downloaded(self, urlopen):
        with tempfile.TemporaryDirectory() as temp:
            deck = Path(temp) / "deck"
            deck.mkdir()
            (deck / "slides.md").write_text(
                "---\nstyle: minimal\n---\n"
                "# Sintaxe\n\n`:tech[python]`\n\n"
                "```markdown\n:tech[postgresql]\n```\n",
                encoding="utf-8",
            )
            output = Path(temp) / "out.html"
            build(str(deck), output=str(output))
            html = output.read_text(encoding="utf-8")
            self.assertIn(":tech[python]", html)
            self.assertIn(":tech[postgresql]", html)
            urlopen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
