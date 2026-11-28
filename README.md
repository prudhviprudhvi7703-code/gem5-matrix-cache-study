# L2 Cache Capacity and Tiled Matrix Multiplication in gem5

This repository contains a source-based rerun of a cache and matrix-multiplication study. It uses a deterministic double-precision C matrix kernel, one simulated X86 O3CPU, private L1 instruction/data caches, a shared L2, and a timing DDR4 memory model. It evaluates cache locality in a general-purpose CPU simulation; it does not run a neural network or make an edge-AI performance claim.

## Experiment

The sweep is a full factorial design with 27 runs:

| Variable | Values |
| --- | --- |
| L2 capacity | 256, 512, 1024 KiB |
| Matrix dimension N | 64, 128, 256 |
| Tile dimension | 16, 32, 64 |

Each tile divides each matrix dimension. All runs use the same compiler options and binary. The modeled CPU is gem5's `X86O3CPU`, an out-of-order core model; it is not a cycle-calibrated model of a named commercial processor. The cache configuration is 32 KiB 2-way L1I, 32 KiB 4-way L1D, and an 8-way L2 with 64-byte lines; all use LRU replacement. The memory system is one `DDR4_2400_4x16` channel with a 4 GiB address range matching the modeled DRAM device capacity. The configured CPU and system clocks are 2 GHz and 1 GHz.

The matrix arrays occupy `3 × N² × 8` bytes: 96 KiB for N=64, 384 KiB for N=128, and 1,536 KiB for N=256. This makes N=128 cross the 256 KiB L2 capacity and N=256 exceed every tested L2. These are nominal array footprints; effective cache behavior also depends on reuse, associativity, line size, instruction traffic, and replacement.

## Build and run

The local gem5 checkout used for this rerun is pinned to commit `e97d8fbfbe4ff549b2c90183956f719ada856756` (`v26.0.0.0-2-ge97d8fbfbe4`). Build the X86 target from that checkout with one build job:

```bash
scons build/X86/gem5.opt -j1
```

Build the statically linked workload binary:

```bash
./scripts/build_workload.sh
```

Run the complete sweep. The runner defaults to `~/gem5`; set `GEM5_ROOT` or pass `--gem5-root` if the checkout is elsewhere.

```bash
python3 scripts/run_sweep.py --gem5-root "$HOME/gem5" --jobs 2
python3 scripts/analyze_results.py
python3 scripts/write_gem5_manifest.py --gem5-root "$HOME/gem5"
```

The runner invokes gem5's deprecated `configs/deprecated/example/se.py` compatibility script, which is present at the pinned revision. Each run stores its full argument vector and shell-escaped command in `run.meta.json` and `run.command.txt`. `--jobs 2` runs independent configurations concurrently; use `--jobs 1` to run serially.

`bin/gem5.opt` is a stripped copy of the simulator build, included for convenience. The simulations used the original build; its exact SHA-256 is recorded in each run's metadata and in `gem5_build_manifest.json`. The stripped copy retains the executable code but has a different checksum.

To run one configuration while developing the environment, use `--only N TILE L2_KIB`; the full analyzer intentionally requires all 27 runs.

## Reported metrics

`summary.csv` and `results.md` report simulated instructions, CPU cycles, IPC, absolute L2 demand accesses, absolute L2 demand misses, miss rate, and MPKI. Miss rate is `100 × misses / accesses`; MPKI is `1,000 × misses / committed simulated instructions`. Raw gem5 statistics are preserved unchanged in each run directory. `config.ini` records the instantiated model, including memory-controller timing parameters.

## Reproducibility limits

This is a gem5 simulation, not a physical-device measurement. The gem5 O3 model and DDR4 timing model do not establish power, energy, area, or the performance of a particular processor. This rerun uses X86 because that is the target available in the existing gem5 build; the original project's older outputs used `TimingSimpleCPU` and are not mixed into this O3 sweep. No AI inference claim is made.
