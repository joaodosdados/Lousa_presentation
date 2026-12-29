from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from motor import diagramas, marcas, padroes

SVG_OK = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><rect width='5' height='5'/></svg>"
APOIO = "Texto de apoio com contexto suficiente para explicar o conceito apresentado neste slide aos alunos. " * 2


def _deck(temp: str, corpo: str) -> Path:
    arq = Path(temp) / "slides.md"
    arq.write_text("---\ntitulo: T\n---\n\n" + corpo, encoding="utf-8")
    return arq


def _regras(violacoes, gravidade="erro"):
    return {v.regra for v in violacoes if v.gravidade == gravidade}


class PadroesTests(unittest.TestCase):
    def test_metas_crescem_com_o_numero_de_slides(self):
        self.assertEqual(padroes.metas(20)["imagens_min"], 5)
        self.assertGreater(padroes.metas(40)["imagens_min"], padroes.metas(20)["imagens_min"])

    def test_texto_do_prompt_cita_todas_as_regras(self):
        texto = padroes.texto_do_prompt()
        for regra in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11"):
            self.assertIn(regra, texto)
        for classe in ("{: .def}", "{: .ex}", "{: .erro}"):
            self.assertIn(classe, texto)

    def test_deck_longo_sem_exemplo_erro_comum_e_verificacao_falha(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)"]
        slides += [f"<!-- widget: default -->\n\n## Um título completo sobre o assunto {i}\n\n{APOIO}" for i in range(15)]
        with tempfile.TemporaryDirectory() as temp:
            arq = _deck(temp, "\n\n---\n\n".join(slides))
            erros = _regras(padroes.auditar(arq, "default"))
        self.assertTrue({"P9", "P10"} <= erros)

    def test_deck_longo_com_exemplo_erro_comum_e_verificacao_passa_p9_e_p10(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)"]
        slides += [f"<!-- widget: default -->\n\n## Um título completo sobre o assunto {i}\n\n{APOIO}" for i in range(13)]
        slides.append("<!-- widget: blocos cols=2 -->\n\n## Um exemplo resolvido mostra a conta passo a passo\n\n"
                      "> **Exemplo resolvido**\n>\n> 12 000 sensores × 60 mensagens = 720 000 mensagens por hora.\n> {: .ex}\n\n"
                      "> **Erro comum**\n>\n> Esquecer que a conta é por mês.\n> {: .erro}")
        slides.append('<!-- widget: cards kicker="Verificação · Kahoot" -->\n\n## Qual camada decide sem esperar a nuvem?\n\n'
                      "A) Aplicação\nB) Borda\nC) Nuvem\nD) Rede")
        with tempfile.TemporaryDirectory() as temp:
            arq = _deck(temp, "\n\n---\n\n".join(slides))
            erros = _regras(padroes.auditar(arq, "default"))
        self.assertFalse({"P9", "P10"} & erros, erros)

    def test_atividade_sem_dados_criterios_e_gabarito_falha(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)",
                  "<!-- widget: activity -->\n\n## Em 14 minutos, sua equipe desenha a solução\n\n"
                  "1. **Desenhem** · 3 min\n\n<!-- notes -->\nApenas lembretes de tempo.\n<!-- /notes -->"]
        with tempfile.TemporaryDirectory() as temp:
            violacoes = padroes.auditar(_deck(temp, "\n\n---\n\n".join(slides)), "default")
        p11 = [v for v in violacoes if v.regra == "P11" and v.gravidade == "erro"]
        self.assertEqual(len(p11), 1)
        for faltou in ("pré-requisitos", "dados", "critérios", "gabarito"):
            self.assertIn(faltou, p11[0].mensagem)

    def test_atividade_calibrada_passa_p11(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)",
                  "<!-- widget: activity -->\n\n## Em 14 minutos, sua equipe aplica o que aprendeu nos slides anteriores\n\n"
                  "1. **Nível 1 guiado** · complete as lacunas\n2. **Nível 2 adaptado** · dados novos\n"
                  "3. **Nível 3 autônomo** · decida e justifique\n\n"
                  "> **Pré-requisitos**\n>\n> Slides 5 a 9. **Dados:** 300 sensores. **Critérios:** 4 pontos.\n\n"
                  "<!-- notes -->\n**Gabarito:** 18 000 mensagens por hora.\n<!-- /notes -->"]
        with tempfile.TemporaryDirectory() as temp:
            violacoes = padroes.auditar(_deck(temp, "\n\n---\n\n".join(slides)), "default")
        self.assertEqual([v for v in violacoes if v.regra == "P11"], [])

    def test_titulo_curto_e_notas_curtas_avisam(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)",
                  "<!-- widget: default -->\n\n## Camadas\n\n" + APOIO]
        with tempfile.TemporaryDirectory() as temp:
            violacoes = padroes.auditar(_deck(temp, "\n\n---\n\n".join(slides)), "default")
        avisos = [v for v in violacoes if v.regra == "P8"]
        self.assertEqual(len(avisos), 2)
        self.assertTrue(all(v.gravidade == "aviso" for v in avisos))

    def test_texto_demais_avisa_e_slide_enxuto_nao(self):
        longo = "palavra " * 100
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)",
                  f"<!-- widget: blocos -->\n\n## Um título completo sobre o assunto do slide\n\n{longo}",
                  "<!-- widget: blocos -->\n\n## Um título completo sobre o assunto do slide\n\n" + APOIO]
        with tempfile.TemporaryDirectory() as temp:
            violacoes = padroes.auditar(_deck(temp, "\n\n---\n\n".join(slides)), "default")
        demais = [v for v in violacoes if v.regra == "P6" and "texto demais" in v.mensagem]
        self.assertEqual([v.slide for v in demais], [2])

    def test_flow_conta_como_diagrama(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)",
                  "<!-- widget: flow cols=2 -->\n\n## O fluxo de camadas mostra o caminho do dado até o painel\n\n"
                  "1. **Sensor** mede\n2. **Painel** mostra"]
        with tempfile.TemporaryDirectory() as temp:
            violacoes = padroes.auditar(_deck(temp, "\n\n---\n\n".join(slides)), "default")
        self.assertFalse([v for v in violacoes if v.regra == "P3" and v.gravidade == "aviso"],
                         padroes.resumo(violacoes))

    def test_deck_vazio_de_requisitos_falha(self):
        with tempfile.TemporaryDirectory() as temp:
            arq = _deck(temp, "<!-- widget: cover -->\n\n# Capa\n\n---\n\n<!-- widget: cards -->\n\n## A\n\n- **x** y\n")
            erros = _regras(padroes.auditar(arq, "default"))
        self.assertTrue({"P1", "P2", "P7"} <= erros)

    def test_deck_conforme_nao_tem_erros(self):
        slides = ["<!-- widget: cover -->\n\n# Capa\n\n![logo](logo.svg)"]
        for i in range(1, 6):
            slides.append(
                f"<!-- widget: media -->\n\n## Conceito {i}: modelo de camadas\n\n{APOIO}\n\n"
                f"![foto](foto-{i}.jpg)\n![marca](marca-m{i}.svg)\n![diagrama](diag-0{i}.svg)\n\n"
                "Segundo SANTOS et al. (2016), a norma ISO/IEC 20922 define o protocolo (https://exemplo.org).\n")
        slides.append("<!-- widget: default -->\n\n## Cenário real\n\n" + APOIO +
                      "\n\nQual decisão você tomaria nesse caso?\n\n## Referências\n\nSANTOS (2016).")
        with tempfile.TemporaryDirectory() as temp:
            arq = _deck(temp, "\n\n---\n\n".join(slides))
            violacoes = padroes.auditar(arq, "default")
        self.assertEqual(_regras(violacoes) - {"P4"}, set(), padroes.resumo(violacoes))


class MarcasTests(unittest.TestCase):
    def test_svg_seguro_rejeita_script_e_remove_eventos(self):
        self.assertIsNone(marcas.svg_seguro(
            "<svg xmlns='http://www.w3.org/2000/svg'><script>x()</script><rect width='1'/></svg>"))
        limpo = marcas.svg_seguro("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1 1'><rect onclick='x()' width='1'/></svg>")
        self.assertIsNotNone(limpo)
        self.assertNotIn("onclick", limpo)

    def test_nome_invalido_e_recusado(self):
        with tempfile.TemporaryDirectory() as temp, self.assertRaises(ValueError):
            marcas.obter("<img src=x>", Path(temp), "marca-x.svg")

    def test_resolver_usa_logotipo_encontrado(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(marcas, "buscar_logo", lambda nome: SVG_OK):
            texto, avisos = marcas.resolver("![IEEE](logo:IEEE)\n", Path(temp))
            self.assertTrue((Path(temp) / "marca-ieee.svg").is_file())
        self.assertIn("![IEEE](marca-ieee.svg)", texto)
        self.assertEqual(avisos, [])

    def test_resolver_cai_para_selo_sem_logotipo(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(marcas, "buscar_logo", lambda nome: None):
            texto, avisos = marcas.resolver("![x](logo:Empresa Rara)\n", Path(temp))
            conteudo = (Path(temp) / "marca-empresa-rara.svg").read_text(encoding="utf-8")
        self.assertIn("marca-empresa-rara.svg", texto)
        self.assertIn("Empresa Rara", conteudo)
        self.assertEqual(len(avisos), 1)


class DiagramasTests(unittest.TestCase):
    def test_svg_com_script_e_rejeitado(self):
        self.assertIsNone(diagramas.svg_seguro("<svg xmlns='http://www.w3.org/2000/svg'><script/></svg>"))

    def test_resolver_grava_diagrama(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(diagramas, "completar", lambda *a, **k: f"```svg\n{SVG_OK}\n```"):
            texto, avisos = diagramas.resolver("![Camadas](diagrama:pilha; quatro camadas)\n", Path(temp), {})
            self.assertTrue((Path(temp) / "diag-01.svg").is_file())
        self.assertIn("![Camadas](diag-01.svg)", texto)
        self.assertEqual(avisos, [])

    def test_resolver_avisa_quando_svg_invalido(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(diagramas, "completar", lambda *a, **k: "não é svg"):
            texto, avisos = diagramas.resolver("![x](diagrama:fluxo; a)\n", Path(temp), {})
        self.assertEqual(texto.strip(), "")
        self.assertEqual(len(avisos), 1)


if __name__ == "__main__":
    unittest.main()
