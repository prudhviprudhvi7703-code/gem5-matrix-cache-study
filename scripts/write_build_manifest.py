#!/usr/bin/env python3
"""Record the compiler and hashes for the archived workload executable."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/matrix.c"
BINARY = ROOT / "bin/matrix"
FLAGS = ["-O2", "-fno-tree-vectorize", "-static", "-Wall", "-Wextra", "-Werror"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiler", default="gcc")
    compiler = parser.parse_args().compiler
    version = subprocess.run(
        [compiler, "--version"], check=True, capture_output=True, text=True
    ).stdout.splitlines()[0]
    target = subprocess.run(
        [compiler, "-dumpmachine"], check=True, capture_output=True, text=True
    ).stdout.strip()
    manifest = {
        "source": "src/matrix.c",
        "source_sha256": sha256(SOURCE),
        "binary": "bin/matrix",
        "binary_sha256": sha256(BINARY),
        "compiler": compiler,
        "compiler_version": version,
        "compiler_target": target,
        "compiler_flags": FLAGS,
        "build_command": (
            f"{compiler} -O2 -fno-tree-vectorize -static -Wall -Wextra -Werror "
            "-o bin/matrix src/matrix.c"
        ),
    }
    (ROOT / "build_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {ROOT / 'build_manifest.json'}")


if __name__ == "__main__":
    main()
