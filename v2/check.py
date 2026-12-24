#!/usr/bin/env python3
"""Build e valida a V2 no Chrome headless."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

from build import BuildError, build


AUDIT_RE = re.compile(r'data-slide-audit="([^"]+)"')


def find_chrome() -> Optional[str]:
    names = ["google-chrome", "chromium", "chromium-browser", "chrome", "msedge"]
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    return next((path for path in paths if Path(path).is_file()), None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck")
    parser.add_argument("--style")
    args = parser.parse_args()
    try:
        output = build(args.deck, args.style)
    except BuildError as exc:
        print(f"FALHA build: {exc}", file=sys.stderr)
        return 1

    chrome = find_chrome()
    if not chrome:
        print("FALHA: Chrome, Chromium ou Edge não encontrado", file=sys.stderr)
        return 1
    command = [
        chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--allow-file-access-from-files", "--dump-dom", output.as_uri(),
    ]
    result = subprocess.run(command, text=True, capture_output=True, timeout=45)
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        return result.returncode
    match = AUDIT_RE.search(result.stdout)
    if not match:
        print("FALHA: página não publicou a auditoria de layout", file=sys.stderr)
        return 1
    audit = json.loads(html.unescape(match.group(1)))
    if audit["overflow"]:
        print(f"FALHA: overflow: {audit['overflow']}", file=sys.stderr)
        return 1
    print(f"✓ check: {audit['slides']} slides, sem overflow")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
