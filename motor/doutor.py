"""`lousa.py doutor`: confere o ambiente e diz, em português simples, o que falta.

Nunca imprime o valor de uma chave; só diz se ela existe.
"""
from __future__ import annotations

import os
import shutil
import socket
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse

import yaml

from .check import find_chrome
from .comum import DADOS, RAIZ
from .llm import PROVEDORES, carregar_env

OK, AVISO, ERRO = "ok", "aviso", "erro"
SIMBOLO = {OK: "✓", AVISO: "!", ERRO: "✗"}
HOSTS_PADRAO = {
    "anthropic": "https://api.anthropic.com",
    "openai": "https://api.openai.com/v1",
    "google": "https://generativelanguage.googleapis.com",
    "ollama": "http://127.0.0.1:11434",
}
HOST_FOTOS = "commons.wikimedia.org"


@dataclass
class Resultado:
    nivel: str
    titulo: str
    dica: str = ""


def _conectar(host: str, porta: int) -> bool:
    try:
        with socket.create_connection((host, porta), timeout=5):
            return True
    except OSError:
        return False


def _host_e_porta(url: str) -> tuple[str, int]:
    u = urlparse(url)
    return u.hostname or "", u.port or (443 if u.scheme == "https" else 80)


def _chaves_do_env(env: Path) -> set[str]:
    """Nomes das variáveis do .env que têm valor (o valor nunca é lido para fora)."""
    nomes: set[str] = set()
    if env.is_file():
        for linha in env.read_text(encoding="utf-8").splitlines():
            nome, _, valor = linha.strip().partition("=")
            if nome and not nome.startswith("#") and valor.strip().strip("\"'"):
                nomes.add(nome.strip())
    return nomes


def verificar_ambiente(root: Path = RAIZ, rede: bool = True,
                       conectar: Callable[[str, int], bool] = _conectar,
                       chrome: Optional[Callable[[], Optional[str]]] = None) -> list[Resultado]:
    achados: list[Resultado] = []

    def checar(passou: bool, ok: str, falha: str, dica: str, nivel_falha: str = ERRO) -> None:
        achados.append(Resultado(OK, ok) if passou else Resultado(nivel_falha, falha, dica))

    versao = ".".join(map(str, sys.version_info[:3]))
    checar(sys.version_info >= (3, 9), f"Python {versao}", f"Python {versao} é antigo demais",
           "Instale o Python 3.9 ou mais novo (python.org).")
    for modulo, pacote in (("yaml", "PyYAML"), ("markdown", "Markdown")):
        try:
            __import__(modulo)
            instalado = True
        except ImportError:
            instalado = False
        checar(instalado, f"Pacote {pacote} instalado", f"Pacote {pacote} não instalado",
               "Rode: pip install -r requirements.txt")
    checar((DADOS / "katex" / "katex.min.js").is_file(), "Motor de fórmulas LaTeX (KaTeX) presente",
           "Motor de fórmulas LaTeX (KaTeX) ausente", "Baixe o projeto de novo: faltam arquivos em motor/dados/katex.")

    # Sem um lousa.yaml legível, os testes que dependem dele são pulados (um erro só, sem cascata).
    config: dict = {}
    config_ok = False
    arquivo = root / "lousa.yaml"
    if not arquivo.is_file():
        checar(False, "", "Arquivo lousa.yaml não existe", "Rode: python3 lousa.py instalar")
    else:
        try:
            lido = yaml.safe_load(arquivo.read_text(encoding="utf-8")) or {}
            config_ok = isinstance(lido, dict)
            config = lido if config_ok else {}
            checar(config_ok, "Arquivo lousa.yaml encontrado", "lousa.yaml não é uma lista de opções",
                   "Compare com o lousa.example.yaml.")
        except yaml.YAMLError:
            checar(False, "", "lousa.yaml tem um erro de escrita (YAML)",
                   "Compare com o lousa.example.yaml; atenção aos espaços do começo das linhas.")

    provedor = config.get("provedor", "anthropic")
    provedores = config.get("provedores")
    cfg = (provedores.get(provedor) or {}) if isinstance(provedores, dict) else {}
    valido = config_ok and provedor in PROVEDORES
    if config_ok:
        checar(valido, f"Provedor de IA: {provedor}", f"Provedor de IA `{provedor}` não existe",
               f"Em lousa.yaml use um destes: {', '.join(PROVEDORES)}.")
    if valido:
        checar(bool(cfg.get("modelo")), f"Modelo de IA: {cfg.get('modelo')}", "Modelo de IA não definido",
               f"Em lousa.yaml, preencha `modelo` em provedores > {provedor}.")

    professor = str(config.get("professor") or "").strip()
    if config_ok:
        checar(bool(professor), f"Nome do professor: {professor}", "Nome do professor não definido",
               "Em lousa.yaml, escreva `professor: Seu nome` para constar na capa.", AVISO)

    if valido and provedor != "ollama":
        nome = cfg.get("chave_env", "")
        tem = bool(nome) and (nome in _chaves_do_env(root / ".env") or bool(os.environ.get(nome)))
        checar(tem, f"Chave de API ({nome}) preenchida", f"Chave de API ({nome or 'chave_env'}) não encontrada",
               f"Abra o arquivo .env e preencha {nome or 'a chave'}= com a sua chave. Ela nunca vai para o GitHub.")

    checar(bool((chrome or find_chrome)()), "Chrome/Chromium/Edge encontrado (check e pdf funcionam)",
           "Chrome/Chromium/Edge não encontrado",
           "Sem ele não há `check` nem `pdf`; instale o Google Chrome. `build` e `servir` funcionam.", AVISO)
    checar(shutil.which("gs") is not None, "Ghostscript (gs) encontrado: dá para conferir o PDF olhando",
           "Ghostscript (gs) não encontrado",
           "Opcional: só serve para transformar o PDF em imagens e conferir (docs/fluxo-de-trabalho.md).", AVISO)

    if rede and valido:
        host, porta = _host_e_porta(cfg.get("base_url", HOSTS_PADRAO[provedor]))
        checar(conectar(host, porta), f"Rede até o provedor de IA ({host})", f"Sem conexão com o provedor de IA ({host})",
               "Abra o Ollama (`ollama serve`)." if provedor == "ollama" else "Confira a internet, a VPN ou o proxy.")
    if rede and config_ok and config.get("imagens_web", True):
        checar(conectar(HOST_FOTOS, 443), f"Rede até as fotos livres ({HOST_FOTOS})", f"Sem acesso a {HOST_FOTOS}",
               "As aulas saem sem fotos do Commons; ou escreva `imagens_web: false` em lousa.yaml.", AVISO)
    return achados


def executar(_args=None) -> int:
    carregar_env()
    achados = verificar_ambiente()
    for a in achados:
        print(f"{SIMBOLO[a.nivel]} {a.titulo}")
        if a.dica:
            print(f"    → {a.dica}")
    erros = sum(a.nivel == ERRO for a in achados)
    avisos = sum(a.nivel == AVISO for a in achados)
    if erros:
        print(f"\n{erros} problema(s) a resolver antes de usar a IA; {avisos} aviso(s).")
    else:
        print(f"\nTudo certo para trabalhar ({avisos} aviso(s) opcional(is)).")
    return 1 if erros else 0
