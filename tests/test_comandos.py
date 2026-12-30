from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import patch

from motor import build as build_mod
from motor import cli, doutor, gerar, novo, servir

YAML_OK = """provedor: anthropic
professor: Prof. Teste
provedores:
  anthropic:
    modelo: claude-x
    chave_env: ANTHROPIC_API_KEY
"""


class DoutorTests(unittest.TestCase):
    def _rodar(self, yaml_texto=None, env_texto=None, rede=True, conecta=True, chrome="/x/chrome"):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=True):
            root = Path(temp)
            if yaml_texto is not None:
                (root / "lousa.yaml").write_text(yaml_texto, encoding="utf-8")
            if env_texto is not None:
                (root / ".env").write_text(env_texto, encoding="utf-8")
            return doutor.verificar_ambiente(root, rede, lambda h, p: conecta, lambda: chrome)

    def _niveis(self, achados):
        return {a.titulo.split(" (")[0].split(":")[0]: a.nivel for a in achados}

    def test_tudo_certo(self):
        achados = self._rodar(YAML_OK, "ANTHROPIC_API_KEY=segredo")
        self.assertFalse([a for a in achados if a.nivel == doutor.ERRO], achados)
        self.assertNotIn("segredo", " ".join(a.titulo + a.dica for a in achados))

    def test_sem_lousa_yaml_nao_cascateia(self):
        achados = self._rodar(None, None)
        erros = [a.titulo for a in achados if a.nivel == doutor.ERRO]
        self.assertEqual(erros, ["Arquivo lousa.yaml não existe"])

    def test_chave_ausente_e_vazia_sao_erro(self):
        for env in (None, "ANTHROPIC_API_KEY=\n"):
            achados = self._rodar(YAML_OK, env)
            self.assertTrue(any("Chave de API" in a.titulo and a.nivel == doutor.ERRO for a in achados))

    def test_chrome_ausente_e_so_aviso(self):
        achados = self._rodar(YAML_OK, "ANTHROPIC_API_KEY=k", chrome=None)
        chrome = [a for a in achados if "Chrome" in a.titulo][0]
        self.assertEqual(chrome.nivel, doutor.AVISO)

    def test_sem_rede_e_erro_para_o_provedor_e_aviso_para_as_fotos(self):
        achados = self._rodar(YAML_OK, "ANTHROPIC_API_KEY=k", conecta=False)
        self.assertTrue(any("provedor de IA" in a.titulo and a.nivel == doutor.ERRO for a in achados))
        self.assertTrue(any("commons" in a.titulo and a.nivel == doutor.AVISO for a in achados))

    def test_provedor_invalido_e_yaml_quebrado(self):
        self.assertTrue(any("não existe" in a.titulo and a.nivel == doutor.ERRO
                            for a in self._rodar("provedor: xyz\n", None)))
        self.assertTrue(any("YAML" in a.titulo for a in self._rodar("provedor: [\n", None)))


class NovoTests(unittest.TestCase):
    RESP = {"tema": "Equações do 2º grau", "publico": "Engenharia", "duracao": "", "caso": "", "objetivo": "resolver Bhaskara"}

    def test_validar_normaliza_e_exige(self):
        r = novo.validar({**self.RESP, "tema": "  Cálculo \n 1 "})
        self.assertEqual((r["tema"], r["duracao"]), ("Cálculo 1", "100"))
        for ruim in ({"tema": ""}, {"duracao": "abc"}, {"duracao": "5"}, {"duracao": "999"}):
            with self.assertRaises(novo.RespostaInvalida):
                novo.validar({**self.RESP, **ruim})

    def test_perguntar_so_o_que_falta_e_repete_obrigatoria(self):
        respostas = iter(["", "Medicina", "90", "Plantão", "calcular dose"])
        feito = novo.perguntar({"tema": "Dose"}, lambda _: next(respostas))
        self.assertEqual((feito["tema"], feito["publico"], feito["duracao"]), ("Dose", "Medicina", "90"))

    def test_pedido_tem_estrutura_obrigatoria(self):
        pedido = novo.montar_pedido(novo.validar({**self.RESP, "duracao": "100", "caso": "Ponte caiu"}))
        for trecho in ("Caso condutor (volta em todos os blocos da aula): Ponte caiu", "pergunta de abertura",
                       "Verificação", "[S#]", "40 slides", ":latim[...]"):
            self.assertIn(trecho, pedido)

    def test_esqueleto_compila_e_tem_a_estrutura(self):
        md = novo.esqueleto(novo.validar(self.RESP), "Prof. Teste")
        with tempfile.TemporaryDirectory() as temp, patch.object(build_mod, "SAIDA", Path(temp)):
            deck = Path(temp) / "d"
            deck.mkdir()
            (deck / "slides.md").write_text(md, encoding="utf-8")
            html = build_mod.build(str(deck)).read_text(encoding="utf-8")
        for trecho in ("autor: Prof. Teste", "pergunta de abertura", "Verificação", "Referências", "katex.render"):
            self.assertTrue(trecho in md or trecho in html, trecho)

    def test_cli_sem_ia_cria_a_pasta_e_nao_sobrescreve(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(cli, "AULAS", Path(temp)), \
                patch.object(cli, "carregar_config", lambda: {"professor": "Prof. Teste"}), \
                patch.object(sys, "argv", ["lousa.py", "novo", "--tema", "Física 1", "--publico", "Eng",
                                           "--objetivo", "usar F = ma", "--sem-ia"]):
            self.assertEqual(cli.main(), 0)
            texto = (Path(temp) / "fisica-1" / "slides.md").read_text(encoding="utf-8")
            self.assertIn("autor: Prof. Teste", texto)
            self.assertEqual(cli.main(), 1)  # já existe

    def test_cli_chama_o_gerar_com_o_pedido(self):
        chamado = {}
        with patch.object(cli, "gerar_deck", lambda a: chamado.update(pedido=a.pedido, nome=a.nome) or 0), \
                patch.object(sys, "argv", ["lousa.py", "novo", "--tema", "Redes", "--publico", "TI",
                                           "--objetivo", "montar uma LAN"]):
            self.assertEqual(cli.main(), 0)
        self.assertIn("Aula: Redes", chamado["pedido"])
        self.assertEqual(chamado["nome"], "redes")


class ServirTests(unittest.TestCase):
    def _get(self, servidor, caminho):
        url = f"http://127.0.0.1:{servidor.server_address[1]}{caminho}"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=10) as r:
            return r.read().decode("utf-8")

    def test_serve_em_loopback_recarrega_ao_editar_e_mostra_erro(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(build_mod, "SAIDA", Path(temp)):
            deck = Path(temp) / "d"
            deck.mkdir()
            slides = deck / "slides.md"
            slides.write_text("---\ntitulo: T\nstyle: minimal\n---\n\n# Primeiro\n", encoding="utf-8")
            try:
                servidor = servir.criar_servidor(deck, None, 0)
            except PermissionError:
                self.skipTest("o ambiente não permite abrir uma porta local")
            try:
                self.assertEqual(servidor.server_address[0], "127.0.0.1")
                threading.Thread(target=servidor.serve_forever, daemon=True).start()
                self.assertIn("Primeiro", self._get(servidor, "/"))
                self.assertIn("/__versao", self._get(servidor, "/"))
                v1 = self._get(servidor, "/__versao")
                self.assertEqual(v1, self._get(servidor, "/__versao"))
                time.sleep(0.05)
                slides.write_text("---\ntitulo: T\nstyle: minimal\n---\n\n# Segundo\n", encoding="utf-8")
                self.assertNotEqual(v1, self._get(servidor, "/__versao"))
                self.assertIn("Segundo", self._get(servidor, "/"))
                slides.write_text("---\ntitulo: T\nstyle: minimal\n---\n\n<!-- widget: inexistente -->\n\n# X\n", encoding="utf-8")
                self.assertIn("Erro ao montar o deck", self._get(servidor, "/"))
                with self.assertRaises(Exception):
                    self._get(servidor, "/../../etc/passwd")
            finally:
                servidor.shutdown()
                servidor.server_close()


if __name__ == "__main__":
    unittest.main()
