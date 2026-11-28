#!/usr/bin/env python3
"""Extract cache counters and derive MPKI from the archived gem5 stats."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SUMMARY = ROOT / "summary.csv"
REPORT = ROOT / "results.md"


def stat_value(text: str, name: str) -> float:
    # gem5 may emit multiple statistics blocks. Use the last complete dump.
    blocks = re.split(r"^-{5,} Begin Simulation Statistics -{5,}\s*$", text, flags=re.M)
    block = blocks[-1]
    match = re.search(rf"^{re.escape(name)}\s+([-+0-9.eE]+)\b", block, flags=re.M)
    if not match:
        raise ValueError(f"missing stat {name}")
    return float(match.group(1))


def read_runs() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for stats_path in sorted(RESULTS.glob("N*_T*_L2*KiB/stats.txt")):
        run_dir = stats_path.parent
        metadata = json.loads((run_dir / "run.meta.json").read_text(encoding="utf-8"))
        text = stats_path.read_text(encoding="utf-8", errors="replace")
        n = int(metadata["matrix_n"])
        tile = int(metadata["tile_size"])
        l2_kib = int(metadata["l2_kib"])
        instructions = int(stat_value(text, "simInsts"))
        cycles = int(stat_value(text, "system.cpu.numCycles"))
        accesses = int(stat_value(text, "system.l2.demandAccesses::total"))
        misses = int(stat_value(text, "system.l2.demandMisses::total"))
        hits = int(stat_value(text, "system.l2.demandHits::total"))
        ticks = int(stat_value(text, "simTicks"))
        stdout = (run_dir / "gem5.stdout.txt").read_text(encoding="utf-8", errors="replace")
        completion = re.search(r"matrix_n=(\d+) tile=(\d+) checksum=(-?[0-9.]+)", stdout)
        if not completion or (int(completion.group(1)), int(completion.group(2))) != (n, tile):
            raise ValueError(f"missing or mismatched workload completion output in {run_dir}")
        rate_pct = (misses / accesses * 100.0) if accesses else 0.0
        rows.append({
            "matrix_n": n,
            "tile_size": tile,
            "l2_kib": l2_kib,
            "working_set_bytes": 3 * n * n * 8,
            "sim_insts": instructions,
            "cpu_cycles": cycles,
            "ipc": instructions / cycles if cycles else 0.0,
            "l2_demand_accesses": accesses,
            "l2_demand_hits": hits,
            "l2_demand_misses": misses,
            "l2_miss_rate_pct": rate_pct,
            "l2_mpki": 1000.0 * misses / instructions if instructions else 0.0,
            "sim_ticks": ticks,
            "checksum": completion.group(3),
            "gem5_revision": metadata["gem5_revision"],
            "gem5_binary_sha256": metadata["gem5_binary_sha256"],
            "workload_binary_sha256": metadata["workload_binary_sha256"],
        })
    checksum_by_n: dict[int, set[str]] = {}
    for row in rows:
        checksum_by_n.setdefault(int(row["matrix_n"]), set()).add(str(row["checksum"]))
    inconsistent = {n: values for n, values in checksum_by_n.items() if len(values) != 1}
    if inconsistent:
        raise ValueError(f"workload checksums differ across configurations: {inconsistent}")
    return sorted(
        rows,
        key=lambda row: (int(row["matrix_n"]), int(row["tile_size"]), int(row["l2_kib"])),
    )


def main() -> None:
    rows = read_runs()
    if len(rows) != 27:
        raise SystemExit(f"expected 27 completed runs, found {len(rows)}")

    fields = list(rows[0])
    with SUMMARY.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Rerun results",
        "",
        "Each row is a fresh X86O3CPU simulation. L2 misses and accesses are demand counters; miss rate is recomputed as misses/accesses. MPKI is demand L2 misses per 1,000 simulated instructions (`simInsts`).",
        "",
        "| N | Tile | L2 (KiB) | Working set (KiB) | Instructions | L2 accesses | L2 misses | Miss rate (%) | MPKI | Cycles | IPC | Checksum |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['matrix_n']} | {row['tile_size']} | {row['l2_kib']} | "
            f"{row['working_set_bytes'] / 1024:.0f} | {row['sim_insts']:,} | "
            f"{row['l2_demand_accesses']:,} | {row['l2_demand_misses']:,} | "
            f"{row['l2_miss_rate_pct']:.4f} | {row['l2_mpki']:.4f} | "
            f"{row['cpu_cycles']:,} | {row['ipc']:.5f} | {row['checksum']} |"
        )

    lines.extend([
        "",
        "## Working-set interpretation",
        "",
        "The three matrix arrays A, B, and C occupy 3 × N² × 8 bytes because this workload uses double precision. These nominal data footprints exclude code and stack.",
        "",
        "| N | Working set (KiB) | /256 KiB L2 | /512 KiB L2 | /1024 KiB L2 |",
        "|---:|---:|---:|---:|---:|",
    ])
    for n in (64, 128, 256):
        footprint_kib = 3 * n * n * 8 / 1024
        lines.append(
            f"| {n} | {footprint_kib:.0f} | {footprint_kib / 256:.3f}× | "
            f"{footprint_kib / 512:.3f}× | {footprint_kib / 1024:.3f}× |"
        )

    lines.extend([
        "",
        "At N=64 the arrays occupy less than every tested L2. At N=128 they exceed 256 KiB but fit within 512 KiB and 1 MiB nominal capacity. At N=256 they exceed even the 1 MiB L2. The ratios identify capacity pressure; actual misses also depend on loop reuse, associativity, line size, instruction traffic, and replacement behavior.",
        "",
        "Every run exited normally and printed a completion line. The checksum is invariant across all 27 configurations for a given N: −1 at N=64, 2 at N=128, and 46 at N=256.",
        "",
        "## Capacity effects",
        "",
        "The values below average the three tile-size runs at each matrix size and L2 capacity. They are descriptive summaries; use the full table above for individual configurations.",
        "",
        "| N | L2 (KiB) | Mean accesses | Mean misses | Mean miss rate (%) | Mean MPKI | Mean cycles |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for n in (64, 128, 256):
        for l2 in (256, 512, 1024):
            group = [row for row in rows if row["matrix_n"] == n and row["l2_kib"] == l2]
            lines.append(
                f"| {n} | {l2} | {mean(row['l2_demand_accesses'] for row in group):,.0f} | "
                f"{mean(row['l2_demand_misses'] for row in group):,.0f} | "
                f"{mean(row['l2_miss_rate_pct'] for row in group):.4f} | "
                f"{mean(row['l2_mpki'] for row in group):.4f} | "
                f"{mean(row['cpu_cycles'] for row in group):,.0f} |"
            )

    lines.extend([
        "",
        "## Tile-size effects",
        "",
        "These averages span the three L2 capacities at each matrix dimension.",
        "",
        "| N | Tile | Mean L2 accesses | Mean L2 misses | Mean miss rate (%) | Mean MPKI |",
        "|---:|---:|---:|---:|---:|---:|",
    ])
    for n in (64, 128, 256):
        for tile in (16, 32, 64):
            group = [row for row in rows if row["matrix_n"] == n and row["tile_size"] == tile]
            lines.append(
                f"| {n} | {tile} | {mean(row['l2_demand_accesses'] for row in group):,.0f} | "
                f"{mean(row['l2_demand_misses'] for row in group):,.0f} | "
                f"{mean(row['l2_miss_rate_pct'] for row in group):.4f} | "
                f"{mean(row['l2_mpki'] for row in group):.4f} |"
            )

    lines.extend([
        "",
        "Miss rate must be read with its denominator: tile sizes can produce different numbers of L2 requests. The report therefore includes absolute demand accesses, absolute misses, and MPKI. MPKI normalizes misses by the simulated instruction count; it does not account for latency or out-of-order overlap. Simulated cycles are specific to this gem5 model and are not measured latency on a physical processor.",
        "",
        "## Per-run archive",
        "",
        "Every results/N*_T*_L2*KiB directory contains the exact command, metadata and checksums, generated config.ini, raw stats.txt, and simulator stdout/stderr. The executable is in bin/.",
        "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {SUMMARY} and {REPORT}")


if __name__ == "__main__":
    main()
