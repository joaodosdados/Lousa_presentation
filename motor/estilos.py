"""Style packs: carregar os embutidos, instalar de pasta/Git e importar bundle MCP.

Um style pack é uma pasta com style.yaml, theme.css e widgets.yaml (+ assets/).
Os embutidos ficam em `estilos/`; os instalados, em `estilos/_instalados/`.
Contrato do bundle MCP: docs/estilos-mcp.md.
"""
from __future__ import annotations

import base64
import json
import shutil
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

from .comum import (ESTILOS, ESTILOS_INSTALADOS, SAFE_NAME_RE, BuildError,
                    carregar_yaml, dentro_de)


def load_style(style_dir: Path) -> dict:
    style_dir = style_dir.resolve()
    manifest = carregar_yaml(style_dir / "style.yaml")
    if manifest.get("schema") != 1:
        raise BuildError(f"{style_dir}/style.yaml: `schema` precisa ser 1")

    style_id = str(manifest.get("id", "")).strip()
    if not SAFE_NAME_RE.match(style_id):
        raise BuildError("style.yaml: `id` precisa usar letras, números, _ ou -")

    css_path = (style_dir / str(manifest.get("css", "theme.css"))).resolve()
    widgets_path = (style_dir / str(manifest.get("widgets", "widgets.yaml"))).resolve()
    if not dentro_de(css_path, style_dir) or not dentro_de(widgets_path, style_dir):
        raise BuildError("style.yaml não pode apontar para fora do style pack")
    if not css_path.is_file():
        raise BuildError(f"CSS do estilo não encontrado: {css_path}")

    widgets_doc = carregar_yaml(widgets_path)
    widgets = widgets_doc.get("widgets")
    if not isinstance(widgets, dict) or not widgets:
        raise BuildError("widgets.yaml precisa declarar `widgets:` com ao menos um item")
    invalid = [name for name in widgets if not SAFE_NAME_RE.match(str(name))]
    if invalid:
        raise BuildError(f"nomes de widget inválidos: {', '.join(map(str, invalid))}")

    default_widget = str(manifest.get("default_widget", "default"))
    if default_widget not in widgets:
        raise BuildError(f"default_widget `{default_widget}` não existe em widgets.yaml")

    return {
        "dir": style_dir,
        "id": style_id,
        "name": str(manifest.get("name", manifest.get("nome", style_id))),
        "manifest": manifest,
        "css_path": css_path,
        "widgets": widgets,
        "default_widget": default_widget,
    }


def resolve_style(value: str, deck_dir: Path) -> Path:
    raw = Path(value).expanduser()
    candidates = []
    if raw.is_absolute():
        candidates.append(raw)
    else:
        candidates.extend([
            (deck_dir / raw),
            (Path.cwd() / raw),
            (ESTILOS / value),
            (ESTILOS_INSTALADOS / value),
        ])
    for candidate in candidates:
        if (candidate / "style.yaml").is_file():
            return candidate.resolve()
    looked = "\n  - ".join(str(p) for p in candidates)
    raise BuildError(f"estilo `{value}` não encontrado. Procurei em:\n  - {looked}")


MAX_FILES = 2000
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024


def _reject_symlinks(root: Path) -> None:
    links = [path for path in root.rglob("*") if path.is_symlink()]
    if links:
        raise BuildError(f"style pack não pode conter symlinks: {links[0]}")


def _install_dir(source: Path, destination_root: Path, force: bool) -> Path:
    _reject_symlinks(source)
    style = load_style(source)
    destination = destination_root / style["id"]
    if destination.exists():
        if not force:
            raise BuildError(f"{style['id']} já está instalado; use --force para substituir")
        shutil.rmtree(destination)
    destination_root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        source,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"),
    )
    load_style(destination)
    print(f"✓ estilo {style['id']} instalado em {destination}")
    return destination


def install(source_value: str, destination_root: Path, force: bool) -> Path:
    source = Path(source_value).expanduser()
    if source.is_dir():
        return _install_dir(source.resolve(), destination_root, force)
    if "://" not in source_value and not source_value.endswith(".git"):
        raise BuildError(f"diretório ou repositório Git não encontrado: {source_value}")
    with tempfile.TemporaryDirectory(prefix="slides-style-") as temp:
        checkout = Path(temp) / "repo"
        subprocess.run(
            ["git", "clone", "--depth", "1", source_value, str(checkout)],
            check=True,
        )
        return _install_dir(checkout, destination_root, force)


def import_mcp(bundle_path: Path, destination_root: Path, force: bool) -> Path:
    payload = json.loads(bundle_path.read_text(encoding="utf-8"))
    if payload.get("schema") != 1:
        raise BuildError("bundle MCP: `schema` precisa ser 1")
    files = payload.get("files")
    if not isinstance(files, list) or not files or len(files) > MAX_FILES:
        raise BuildError(f"bundle MCP precisa ter entre 1 e {MAX_FILES} arquivos")

    with tempfile.TemporaryDirectory(prefix="slides-mcp-style-") as temp:
        root = Path(temp) / "style"
        root.mkdir()
        total = 0
        for item in files:
            relative = PurePosixPath(str(item.get("path", "")))
            if relative.is_absolute() or ".." in relative.parts or not relative.parts:
                raise BuildError(f"caminho inseguro no bundle MCP: {relative}")
            if "text" in item:
                data = str(item["text"]).encode("utf-8")
            elif "base64" in item:
                try:
                    data = base64.b64decode(item["base64"], validate=True)
                except ValueError as exc:
                    raise BuildError(f"base64 inválido em {relative}") from exc
            else:
                raise BuildError(f"arquivo {relative} não contém `text` nem `base64`")
            if len(data) > MAX_FILE_BYTES:
                raise BuildError(f"arquivo excede 20 MiB: {relative}")
            total += len(data)
            if total > MAX_TOTAL_BYTES:
                raise BuildError("bundle MCP excede 100 MiB")
            target = root.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

        declared = str(payload.get("style_id", ""))
        actual = load_style(root)["id"]
        if declared and declared != actual:
            raise BuildError(f"bundle declara `{declared}`, mas style.yaml declara `{actual}`")
        return _install_dir(root, destination_root, force)


def listar(destination_root: Path = ESTILOS_INSTALADOS) -> list[tuple[str, str]]:
    """(id, nome) dos estilos instalados em `destination_root`."""
    if not destination_root.exists():
        return []
    return [(s["id"], s["name"]) for s in
            (load_style(p) for p in sorted(destination_root.iterdir()) if (p / "style.yaml").is_file())]
