"""Peças compartilhadas: caminhos do projeto, erro do motor e leitura de YAML."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
DADOS = Path(__file__).resolve().parent / "dados"
ESTILOS = RAIZ / "estilos"
ESTILOS_INSTALADOS = ESTILOS / "_instalados"
AULAS = RAIZ / "aulas"
SAIDA = RAIZ / "saida"

SAFE_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$", re.IGNORECASE)


class BuildError(RuntimeError):
    pass


def dentro_de(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def carregar_yaml(path: Path) -> dict:
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError as exc:
        raise BuildError(f"arquivo obrigatório ausente: {path}") from exc
    except yaml.YAMLError as exc:
        raise BuildError(f"YAML inválido em {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise BuildError(f"{path} precisa conter um objeto YAML")
    return value
