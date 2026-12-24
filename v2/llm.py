"""Camada mínima de IA da Lousa: um provedor, um modelo, uma chamada.

Provedores: anthropic, openai (aceita `base_url`, então serve a qualquer API
compatível), google e ollama (local, sem chave). Só biblioteca padrão + PyYAML.

As chaves NUNCA ficam em arquivo versionado: vêm do ambiente ou do `.env`,
que o .gitignore bloqueia. Nenhuma chave aparece em mensagem de erro.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROVEDORES = ("anthropic", "openai", "google", "ollama")


class LLMError(Exception):
    """Falha ao configurar ou chamar o modelo (mensagem segura para exibir)."""


def carregar_env(path: Optional[Path] = None) -> None:
    """Lê KEY=VALOR do .env sem sobrescrever o que já está no ambiente."""
    path = path or ROOT / ".env"
    if not path.is_file():
        return
    for linha in path.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.partition("=")
        valor = valor.strip().strip("\"'")
        if valor:
            os.environ.setdefault(chave.strip(), valor)


def carregar_config(root: Optional[Path] = None) -> dict:
    """lousa.yaml do professor; na falta dele, o lousa.example.yaml."""
    root = root or ROOT
    for nome in ("lousa.yaml", "lousa.example.yaml"):
        arquivo = root / nome
        if arquivo.is_file():
            return yaml.safe_load(arquivo.read_text(encoding="utf-8")) or {}
    return {}


def _post(url: str, headers: dict, payload: dict, timeout: int) -> dict:
    requisicao = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detalhe = exc.read().decode("utf-8", errors="replace")[:300]
        raise LLMError(f"o provedor respondeu HTTP {exc.code}: {detalhe}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise LLMError(f"não foi possível falar com o provedor: {exc}") from None


def _chave(cfg: dict) -> str:
    nome = cfg.get("chave_env", "")
    valor = os.environ.get(nome, "") if nome else ""
    if not valor:
        raise LLMError(
            f"chave não encontrada: defina {nome or 'chave_env'} no arquivo .env "
            f"(veja .env.example) ou no ambiente")
    return valor


def gerar(prompt: str, system: str = "", config: Optional[dict] = None,
          provedor: Optional[str] = None, modelo: Optional[str] = None) -> str:
    """Envia o prompt ao modelo configurado e devolve o texto da resposta."""
    config = config if config is not None else carregar_config()
    provedor = provedor or config.get("provedor", "anthropic")
    if provedor not in PROVEDORES:
        raise LLMError(f"provedor `{provedor}` desconhecido; use um de: {', '.join(PROVEDORES)}")
    cfg = (config.get("provedores") or {}).get(provedor, {})
    modelo = modelo or cfg.get("modelo")
    if not modelo:
        raise LLMError(f"defina `modelo` para `{provedor}` em lousa.yaml")
    timeout = int(config.get("timeout_segundos", 300))
    max_tokens = int(config.get("max_tokens", 16000))
    temperatura = config.get("temperatura")

    if provedor == "anthropic":
        carga = {"model": modelo, "max_tokens": max_tokens,
                 "messages": [{"role": "user", "content": prompt}]}
        if system:
            carga["system"] = system
        if temperatura is not None:
            carga["temperature"] = temperatura
        base = cfg.get("base_url", "https://api.anthropic.com").rstrip("/")
        dados = _post(base + "/v1/messages",
                      {"x-api-key": _chave(cfg), "anthropic-version": "2023-06-01"},
                      carga, timeout)
        return "".join(b.get("text", "") for b in dados.get("content", []))

    if provedor == "openai":
        mensagens = ([{"role": "system", "content": system}] if system else []) + \
                    [{"role": "user", "content": prompt}]
        carga = {"model": modelo, "messages": mensagens, "max_completion_tokens": max_tokens}
        if temperatura is not None:
            carga["temperature"] = temperatura
        base = cfg.get("base_url", "https://api.openai.com/v1").rstrip("/")
        dados = _post(base + "/chat/completions",
                      {"Authorization": f"Bearer {_chave(cfg)}"}, carga, timeout)
        return dados["choices"][0]["message"]["content"]

    if provedor == "google":
        carga = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                 "generationConfig": {"maxOutputTokens": max_tokens}}
        if system:
            carga["systemInstruction"] = {"parts": [{"text": system}]}
        if temperatura is not None:
            carga["generationConfig"]["temperature"] = temperatura
        base = cfg.get("base_url", "https://generativelanguage.googleapis.com").rstrip("/")
        dados = _post(f"{base}/v1beta/models/{modelo}:generateContent",
                      {"x-goog-api-key": _chave(cfg)}, carga, timeout)
        return "".join(p.get("text", "") for p in dados["candidates"][0]["content"]["parts"])

    carga = {"model": modelo, "prompt": prompt, "system": system, "stream": False,
             "options": {"num_predict": max_tokens}}
    if temperatura is not None:
        carga["options"]["temperature"] = temperatura
    base = cfg.get("base_url", "http://127.0.0.1:11434").rstrip("/")
    return _post(f"{base}/api/generate", {}, carga, timeout).get("response", "")
