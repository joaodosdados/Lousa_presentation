"""Imagens geradas por IA (opcional, desligado por padrão).

O autor do slide (a IA) escreve `![descrição](ia:cena em inglês)`. Cada marcador vira
um JPEG em `assets/` e uma linha de crédito "Imagem gerada por IA". Todas as imagens do
deck recebem a mesma *direção de arte* (estilo, luz, paleta) definida pelo agente de
arte, o que mantém o conjunto coerente.

Usa a API de imagens da OpenAI (`POST {base_url}/images/generations`, modelo
`gpt-image-1` por padrão); `base_url` aceita APIs compatíveis. A chave vem do ambiente
(`chave_env`), nunca de arquivo versionado.

Segurança e custo: HTTPS obrigatório; tamanho e qualidade vêm de listas de permissão;
o arquivo só é salvo se for mesmo um JPEG dentro do limite de bytes; há um teto de
imagens por deck e cache por hash (o mesmo pedido não é cobrado duas vezes).
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import html
import re
from pathlib import Path
from urllib.parse import urlparse

from .llm import LLMError, _chave, _post

MARCADOR = re.compile(r"^[ \t]*!\[([^\]]*)\]\(ia:([^)\n]+)\)[ \t]*$", re.MULTILINE)
TAMANHOS = ("1536x1024", "1024x1536", "1024x1024")
QUALIDADES = ("low", "medium", "high")
MAX_CENA = 400
MAX_DIRECAO = 300
MAX_BYTES = 8 * 1024 * 1024
PADRAO_MAX_POR_DECK = 8
SUFIXO = "No text, no letters, no logos, no watermarks."


def limpar(texto: object, limite: int) -> str:
    """Texto de uma linha, sem caracteres de controle, no tamanho máximo."""
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", str(texto or ""))).strip()[:limite]


def ativo(config: dict, forcar: bool = False) -> bool:
    cfg = config.get("imagens_ia")
    return bool(forcar or (isinstance(cfg, dict) and cfg.get("ativo")))


def _cfg(config: dict) -> dict:
    cfg = config.get("imagens_ia")
    cfg = cfg if isinstance(cfg, dict) else {}
    tamanho = str(cfg.get("tamanho", TAMANHOS[0]))
    qualidade = str(cfg.get("qualidade", "medium"))
    if tamanho not in TAMANHOS:
        raise LLMError(f"imagens_ia.tamanho inválido; use um de: {', '.join(TAMANHOS)}")
    if qualidade not in QUALIDADES:
        raise LLMError(f"imagens_ia.qualidade inválida; use uma de: {', '.join(QUALIDADES)}")
    base = str(cfg.get("base_url", "https://api.openai.com/v1")).rstrip("/")
    if urlparse(base).scheme != "https":
        raise LLMError("imagens_ia.base_url precisa usar https")
    return {**cfg, "tamanho": tamanho, "qualidade": qualidade, "base_url": base,
            "modelo": str(cfg.get("modelo", "gpt-image-1")),
            "chave_env": cfg.get("chave_env", "OPENAI_API_KEY"),
            "max_por_deck": int(cfg.get("max_por_deck", PADRAO_MAX_POR_DECK))}


def gerar(cena: str, direcao: str, destino: Path, cfg: dict, timeout: int = 180) -> str:
    """Gera (ou reaproveita do cache) a imagem e devolve o nome do arquivo em `destino`."""
    prompt = " ".join(p for p in (limpar(cena, MAX_CENA), limpar(direcao, MAX_DIRECAO), SUFIXO) if p)
    chave_cache = f"{cfg['modelo']}|{cfg['tamanho']}|{cfg['qualidade']}|{prompt}"
    arquivo = "ia-" + hashlib.sha256(chave_cache.encode("utf-8")).hexdigest()[:10] + ".jpg"
    if (destino / arquivo).is_file():
        return arquivo
    carga = {"model": cfg["modelo"], "prompt": prompt, "size": cfg["tamanho"],
             "quality": cfg["qualidade"], "n": 1, "output_format": "jpeg", "output_compression": 85}
    dados = _post(cfg["base_url"] + "/images/generations",
                  {"Authorization": f"Bearer {_chave(cfg)}"}, carga, timeout)
    try:
        bruto = base64.b64decode(dados["data"][0]["b64_json"], validate=True)
    except (KeyError, IndexError, TypeError, binascii.Error):
        raise LLMError("o provedor não devolveu uma imagem") from None
    if len(bruto) > MAX_BYTES or not bruto.startswith(b"\xff\xd8\xff"):
        raise LLMError("a imagem devolvida não é um JPEG válido ou é grande demais")
    destino.mkdir(parents=True, exist_ok=True)
    (destino / arquivo).write_bytes(bruto)
    return arquivo


def resolver(texto: str, assets: Path, config: dict, direcao: str = "") -> tuple[str, list[str]]:
    """Troca cada `![..](ia:cena)` por imagem + crédito. Devolve (texto, avisos).

    Falha de configuração ou de chave levanta LLMError antes de gastar qualquer chamada;
    se uma chamada falhar, as imagens restantes são descartadas com um aviso.
    """
    cfg = _cfg(config)
    marcadores = MARCADOR.findall(texto)
    if marcadores:
        _chave(cfg)
    avisos: list[str] = []
    estado = {"n": 0, "parar": False}

    def troca(m: re.Match) -> str:
        cena = limpar(m.group(2), MAX_CENA)
        if estado["parar"]:
            avisos.append(f"imagem não gerada (houve falha antes): {cena}")
            return ""
        if estado["n"] >= cfg["max_por_deck"]:
            avisos.append(f"limite de {cfg['max_por_deck']} imagens por deck atingido: {cena}")
            return ""
        estado["n"] += 1
        print(f"    gerando imagem {estado['n']}/{min(len(marcadores), cfg['max_por_deck'])}: {cena[:60]}…")
        try:
            arquivo = gerar(cena, direcao, assets, cfg)
        except LLMError as exc:
            estado["parar"] = True
            avisos.append(f"falha ao gerar imagem ({exc}); as próximas foram descartadas")
            return ""
        alt = re.sub(r"[\[\]\n]", " ", m.group(1))
        credito = html.escape(f"Imagem gerada por IA ({cfg['modelo']})")
        return f'![{alt}]({arquivo})\n\n<small class="credit">{credito}</small>'

    return MARCADOR.sub(troca, texto), avisos


def validar(config: dict) -> None:
    """Falha cedo (antes de qualquer chamada paga) se a configuração ou a chave estão erradas."""
    _chave(_cfg(config))


def instrucao(config: dict) -> str:
    """Linha para o prompt do autor de slides explicando o marcador `ia:`."""
    cfg = _cfg(config)
    return ("- Para uma ilustração ORIGINAL que não existe como foto livre, escreva em uma linha "
            "própria `![descrição](ia:cena concreta em inglês)`. Descreva só a cena e os objetos; "
            "o estilo visual é aplicado pelo sistema. Nunca peça texto dentro da imagem. "
            f"Use no máximo {cfg['max_por_deck']} no deck, só onde a imagem ajuda a entender.")
