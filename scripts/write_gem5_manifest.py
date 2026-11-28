#!/usr/bin/env python3
"""Record the pinned gem5 source revision and simulator binary checksum."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gem5-root", required=True, type=Path)
    parser.add_argument("--gem5-bin", type=Path)
    args = parser.parse_args()
    root = args.gem5_root.expanduser().resolve()
    binary = (args.gem5_bin or (root / "build/X86/gem5.opt")).expanduser().resolve()
    manifest = {
        "source_repository": "https://github.com/gem5/gem5",
        "source_revision": git(root, "rev-parse", "HEAD"),
        "source_describe": git(root, "describe", "--always", "--tags"),
        "simulator_target": "X86",
        "simulator_binary_path_at_run_time": "build/X86/gem5.opt",
        "simulator_binary_sha256": sha256(binary),
        "build_command": "scons build/X86/gem5.opt -j1",
        "configuration_script": "configs/deprecated/example/se.py",
    }
    destination = Path(__file__).resolve().parents[1] / "gem5_build_manifest.json"
    archived_binary = destination.parent / "bin/gem5.opt"
    if archived_binary.is_file():
        manifest["included_simulator_binary"] = "bin/gem5.opt"
        manifest["included_simulator_binary_sha256"] = sha256(archived_binary)
        manifest["included_simulator_binary_note"] = (
            "Stripped copy of the run-time binary; debug and unneeded symbols removed. "
            "The exact run-time binary checksum is simulator_binary_sha256."
        )
    destination.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {destination}")


if __name__ == "__main__":
    main()
