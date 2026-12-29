"""Imagens por contexto: busca no Wikimedia Commons só com licenças livres.

O autor do slide (a IA) escreve `![descrição](commons:consulta em inglês)`. Aqui
cada consulta vira um arquivo em `assets/` e uma linha de crédito; se nada
adequado for encontrado, o marcador é removido. Só biblioteca padrão.

Segurança: só falamos com commons.wikimedia.org e baixamos de
upload.wikimedia.org, por HTTPS, com limite de tamanho, e o arquivo só é salvo se
os primeiros bytes forem mesmo de JPEG ou PNG.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Optional

API = "https://commons.wikimedia.org/w/api.php"
HOST_DOWNLOAD = "upload.wikimedia.org"
HOST_MINIATURAS = "thumb.wikimedia.org"
USER_AGENT = "Lousa-slides/1.0 (https://github.com/joaodosdados/Lousa_presentation)"
MAX_BYTES = 6 * 1024 * 1024
LICENCAS_OK = re.compile(r"^(CC BY(-SA)?( \d\.\d)?|CC0.*|Public domain|PD.*)$", re.IGNORECASE)
MARCADOR = re.compile(r"^[ \t]*!\[([^\]]*)\]\(commons:([^)\n]+)\)[ \t]*$", re.MULTILINE)


def _get(url: str, timeout: int = 20) -> bytes:
    partes = urllib.parse.urlparse(url)
    if partes.scheme != "https" or partes.hostname not in ("commons.wikimedia.org", HOST_DOWNLOAD, HOST_MINIATURAS):
        raise ValueError("endereço fora da lista permitida")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dados = resp.read(MAX_BYTES + 1)
    if len(dados) > MAX_BYTES:
        raise ValueError("arquivo grande demais")
    return dados


def _texto(valor: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", valor or ""))).strip()


def buscar(consulta: str, destino: Path, nome: str) -> Optional[tuple[str, str]]:
    """Baixa a melhor imagem livre; devolve (nome_do_arquivo, crédito) ou None."""
    params = urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{consulta} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 10,
        "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata", "iiurlwidth": 1600,
    })
    try:
        dados = json.loads(_get(f"{API}?{params}"))
    except (OSError, ValueError):
        return None
    paginas = sorted((dados.get("query") or {}).get("pages", {}).values(),
                     key=lambda p: p.get("index", 0))
    for pagina in paginas:
        info = (pagina.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        licenca = _texto((meta.get("LicenseShortName") or {}).get("value", ""))
        if (info.get("mime") not in ("image/jpeg", "image/png") or info.get("width", 0) < 1000
                or not LICENCAS_OK.match(licenca) or not info.get("thumburl")):
            continue
        try:
            conteudo = _get(info["thumburl"])
        except (OSError, ValueError):
            continue
        if conteudo.startswith(b"\xff\xd8\xff"):
            ext = "jpg"
        elif conteudo.startswith(b"\x89PNG\r\n\x1a\n"):
            ext = "png"
        else:
            continue
        arquivo = f"{nome}.{ext}"
        destino.mkdir(parents=True, exist_ok=True)
        (destino / arquivo).write_bytes(conteudo)
        autor = _texto((meta.get("Artist") or {}).get("value", "")) or "autor desconhecido"
        return arquivo, f"Foto: {autor[:80]} · {licenca} · Wikimedia Commons"
    return None


def resolver(texto: str, assets: Path) -> tuple[str, list[str]]:
    """Troca cada `![..](commons:consulta)` por imagem + crédito. Devolve (texto, avisos)."""
    avisos: list[str] = []
    contador = 0

    def troca(m: re.Match) -> str:
        nonlocal contador
        contador += 1
        consulta = m.group(2).strip()[:120]
        achou = buscar(consulta, assets, f"web-{contador:02d}")
        if not achou:
            avisos.append(f"sem imagem livre para: {consulta}")
            return ""
        arquivo, credito = achou
        return f"![{m.group(1)}]({arquivo})\n\n<small class=\"credit\">{html.escape(credito)}</small>"

    return MARCADOR.sub(troca, texto), avisos
