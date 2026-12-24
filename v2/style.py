#!/usr/bin/env python3
"""Instala style packs de diretório, Git ou bundle normalizado por MCP."""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from build import BuildError, INSTALLED_STYLES_DIR, load_style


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--styles-dir", type=Path, default=INSTALLED_STYLES_DIR)
    sub = parser.add_subparsers(dest="command", required=True)
    install_parser = sub.add_parser("install")
    install_parser.add_argument("source")
    install_parser.add_argument("--force", action="store_true")
    mcp_parser = sub.add_parser("import-mcp")
    mcp_parser.add_argument("bundle", type=Path)
    mcp_parser.add_argument("--force", action="store_true")
    sub.add_parser("list")
    args = parser.parse_args()

    try:
        if args.command == "install":
            install(args.source, args.styles_dir.resolve(), args.force)
        elif args.command == "import-mcp":
            import_mcp(args.bundle.resolve(), args.styles_dir.resolve(), args.force)
        else:
            if not args.styles_dir.exists():
                return 0
            for path in sorted(args.styles_dir.iterdir()):
                if (path / "style.yaml").is_file():
                    style = load_style(path)
                    print(f"{style['id']}\t{style['name']}")
        return 0
    except (BuildError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
