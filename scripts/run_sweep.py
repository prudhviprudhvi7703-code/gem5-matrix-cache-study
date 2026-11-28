#!/usr/bin/env python3
"""Run the full L2 x matrix-size x tile-size gem5 sweep."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys


L2_KIB = (256, 512, 1024)
MATRIX_SIZES = (64, 128, 256)
TILE_SIZES = (16, 32, 64)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_revision(root: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=True,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gem5-root",
        type=Path,
        default=Path(os.environ.get("GEM5_ROOT", str(Path.home() / "gem5"))),
    )
    parser.add_argument(
        "--gem5-bin",
        type=Path,
        help="defaults to GEM5_ROOT/build/X86/gem5.opt",
    )
    parser.add_argument(
        "--binary",
        type=Path,
        help="defaults to this repository's bin/matrix",
    )
    parser.add_argument(
        "--only",
        nargs=3,
        metavar=("N", "TILE", "L2_KIB"),
        type=int,
        help="run one configuration instead of the full 27-run factorial sweep",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=1,
        help="number of independent gem5 simulations to run concurrently (default: 1)",
    )
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")

    repo = Path(__file__).resolve().parents[1]
    gem5_root = args.gem5_root.expanduser().resolve()
    gem5_bin = (args.gem5_bin or (gem5_root / "build/X86/gem5.opt")).expanduser().resolve()
    binary = (args.binary or (repo / "bin/matrix")).expanduser().resolve()
    config = gem5_root / "configs/deprecated/example/se.py"

    for required in (gem5_bin, binary, config):
        if not required.is_file():
            parser.error(f"required file not found: {required}")

    revision = git_revision(gem5_root)
    binary_hash = sha256(binary)
    gem5_hash = sha256(gem5_bin)
    cases = [tuple(args.only)] if args.only else [
        (n, tile, l2) for n in MATRIX_SIZES for tile in TILE_SIZES for l2 in L2_KIB
    ]

    (repo / "results").mkdir(exist_ok=True)

    def run_case(index: int, case: tuple[int, int, int]) -> tuple[Path, int]:
        n, tile, l2 = case
        if n <= 0 or tile <= 0 or l2 <= 0:
            raise ValueError("N, TILE and L2_KIB must be positive")
        run_dir = repo / "results" / f"N{n}_T{tile}_L2{l2}KiB"
        if run_dir.exists():
            parser.error(f"refusing to overwrite existing run directory: {run_dir}")
        run_dir.mkdir(parents=True)

        command = [
            str(gem5_bin),
            f"--outdir={run_dir}",
            str(config),
            "--cpu-type=X86O3CPU",
            "--caches",
            "--l2cache",
            "--l1i_size=32KiB",
            "--l1d_size=32KiB",
            "--l1i_assoc=2",
            "--l1d_assoc=4",
            f"--l2_size={l2}KiB",
            "--l2_assoc=8",
            "--cacheline_size=64",
            "--mem-type=DDR4_2400_4x16",
            "--mem-channels=1",
            "--mem-size=4GiB",
            "--sys-clock=1GHz",
            "--cpu-clock=2GHz",
            f"--cmd={binary}",
            f"--options={n} {tile}",
        ]
        (run_dir / "run.command.txt").write_text(shlex.join(command) + "\n", encoding="utf-8")
        metadata = {
            "matrix_n": n,
            "tile_size": tile,
            "l2_kib": l2,
            "gem5_revision": revision,
            "gem5_binary_sha256": gem5_hash,
            "workload_binary_sha256": binary_hash,
            "command_argv": command,
        }
        (run_dir / "run.meta.json").write_text(
            json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
        )

        print(f"[{index}/{len(cases)}] N={n} tile={tile} L2={l2} KiB", flush=True)
        with (run_dir / "gem5.stdout.txt").open("w", encoding="utf-8") as stdout, (
            run_dir / "gem5.stderr.txt"
        ).open("w", encoding="utf-8") as stderr:
            completed = subprocess.run(
                command,
                cwd=gem5_root,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )
        if completed.returncode != 0:
            print(f"gem5 failed with status {completed.returncode}; see {run_dir}", file=sys.stderr)
            return run_dir, completed.returncode or 1
        if not (run_dir / "config.ini").is_file() or not (run_dir / "stats.txt").is_file():
            print(f"gem5 did not emit config.ini and stats.txt; see {run_dir}", file=sys.stderr)
            return run_dir, 1
        return run_dir, 0

    failures: list[tuple[Path, int]] = []
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures = [executor.submit(run_case, index, case) for index, case in enumerate(cases, 1)]
        for future in as_completed(futures):
            run_dir, status = future.result()
            if status:
                failures.append((run_dir, status))

    if failures:
        print(f"{len(failures)} simulation(s) failed; see their run directories.", file=sys.stderr)
        return 1

    print(f"Completed {len(cases)} simulation(s). Run scripts/analyze_results.py next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
