# Rerun results

Each row is a fresh X86O3CPU simulation. L2 misses and accesses are demand counters; miss rate is recomputed as misses/accesses. MPKI is demand L2 misses per 1,000 simulated instructions (`simInsts`).

| N | Tile | L2 (KiB) | Working set (KiB) | Instructions | L2 accesses | L2 misses | Miss rate (%) | MPKI | Cycles | IPC | Checksum |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 16 | 256 | 96 | 2,287,727 | 7,520 | 3,401 | 45.2261 | 1.4866 | 1,395,200 | 1.63971 | -1 |
| 64 | 16 | 512 | 96 | 2,287,727 | 7,520 | 3,391 | 45.0931 | 1.4823 | 1,394,988 | 1.63996 | -1 |
| 64 | 16 | 1024 | 96 | 2,287,727 | 7,520 | 3,391 | 45.0931 | 1.4823 | 1,394,988 | 1.63996 | -1 |
| 64 | 32 | 256 | 96 | 2,196,487 | 10,629 | 3,401 | 31.9974 | 1.5484 | 1,485,460 | 1.47866 | -1 |
| 64 | 32 | 512 | 96 | 2,196,487 | 10,629 | 3,391 | 31.9033 | 1.5438 | 1,485,286 | 1.47883 | -1 |
| 64 | 32 | 1024 | 96 | 2,196,487 | 10,629 | 3,391 | 31.9033 | 1.5438 | 1,485,286 | 1.47883 | -1 |
| 64 | 64 | 256 | 96 | 2,153,348 | 36,107 | 3,401 | 9.4192 | 1.5794 | 1,784,506 | 1.20669 | -1 |
| 64 | 64 | 512 | 96 | 2,153,348 | 36,107 | 3,391 | 9.3915 | 1.5748 | 1,784,292 | 1.20684 | -1 |
| 64 | 64 | 1024 | 96 | 2,153,348 | 36,107 | 3,391 | 9.3915 | 1.5748 | 1,784,292 | 1.20684 | -1 |
| 128 | 16 | 256 | 384 | 16,759,658 | 137,224 | 22,261 | 16.2224 | 1.3282 | 9,906,044 | 1.69186 | 2 |
| 128 | 16 | 512 | 384 | 16,759,658 | 137,199 | 8,053 | 5.8696 | 0.4805 | 9,018,158 | 1.85843 | 2 |
| 128 | 16 | 1024 | 384 | 16,759,658 | 137,200 | 8,032 | 5.8542 | 0.4792 | 9,016,028 | 1.85887 | 2 |
| 128 | 32 | 256 | 384 | 16,031,226 | 345,031 | 18,092 | 5.2436 | 1.1285 | 10,925,628 | 1.46730 | 2 |
| 128 | 32 | 512 | 384 | 16,031,226 | 345,028 | 8,049 | 2.3329 | 0.5021 | 9,983,458 | 1.60578 | 2 |
| 128 | 32 | 1024 | 384 | 16,031,226 | 345,029 | 8,028 | 2.3268 | 0.5008 | 9,981,162 | 1.60615 | 2 |
| 128 | 64 | 256 | 384 | 15,686,546 | 303,268 | 14,993 | 4.9438 | 0.9558 | 12,469,842 | 1.25796 | 2 |
| 128 | 64 | 512 | 384 | 15,686,546 | 303,264 | 8,047 | 2.6535 | 0.5130 | 11,940,146 | 1.31377 | 2 |
| 128 | 64 | 1024 | 384 | 15,686,546 | 303,265 | 8,026 | 2.6465 | 0.5116 | 11,938,830 | 1.31391 | 2 |
| 256 | 16 | 256 | 1536 | 130,955,101 | 3,475,353 | 173,070 | 4.9799 | 1.3216 | 83,679,980 | 1.56495 | 46 |
| 256 | 16 | 512 | 1536 | 130,955,101 | 3,475,353 | 172,837 | 4.9732 | 1.3198 | 83,693,764 | 1.56469 | 46 |
| 256 | 16 | 1024 | 1536 | 130,955,101 | 3,475,353 | 96,429 | 2.7747 | 0.7364 | 79,456,356 | 1.64814 | 46 |
| 256 | 32 | 256 | 1536 | 125,133,117 | 2,792,707 | 134,906 | 4.8307 | 1.0781 | 81,293,346 | 1.53928 | 46 |
| 256 | 32 | 512 | 1536 | 125,133,117 | 2,792,707 | 107,591 | 3.8526 | 0.8598 | 78,549,594 | 1.59305 | 46 |
| 256 | 32 | 1024 | 1536 | 125,133,117 | 2,792,708 | 90,222 | 3.2306 | 0.7210 | 77,611,710 | 1.61230 | 46 |
| 256 | 64 | 256 | 1536 | 122,377,165 | 2,441,776 | 352,046 | 14.4176 | 2.8767 | 106,180,580 | 1.15254 | 46 |
| 256 | 64 | 512 | 1536 | 122,377,165 | 2,441,775 | 86,666 | 3.5493 | 0.7082 | 94,021,234 | 1.30159 | 46 |
| 256 | 64 | 1024 | 1536 | 122,377,165 | 2,441,775 | 68,592 | 2.8091 | 0.5605 | 92,154,910 | 1.32795 | 46 |

## Working-set interpretation

The three matrix arrays A, B, and C occupy 3 × N² × 8 bytes because this workload uses double precision. These nominal data footprints exclude code and stack.

| N | Working set (KiB) | /256 KiB L2 | /512 KiB L2 | /1024 KiB L2 |
|---:|---:|---:|---:|---:|
| 64 | 96 | 0.375× | 0.188× | 0.094× |
| 128 | 384 | 1.500× | 0.750× | 0.375× |
| 256 | 1536 | 6.000× | 3.000× | 1.500× |

At N=64 the arrays occupy less than every tested L2. At N=128 they exceed 256 KiB but fit within 512 KiB and 1 MiB nominal capacity. At N=256 they exceed even the 1 MiB L2. The ratios identify capacity pressure; actual misses also depend on loop reuse, associativity, line size, instruction traffic, and replacement behavior.

Every run exited normally and printed a completion line. The checksum is invariant across all 27 configurations for a given N: −1 at N=64, 2 at N=128, and 46 at N=256.

## Capacity effects

The values below average the three tile-size runs at each matrix size and L2 capacity. They are descriptive summaries; use the full table above for individual configurations.

| N | L2 (KiB) | Mean accesses | Mean misses | Mean miss rate (%) | Mean MPKI | Mean cycles |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 256 | 18,085 | 3,401 | 28.8809 | 1.5381 | 1,555,055 |
| 64 | 512 | 18,085 | 3,391 | 28.7960 | 1.5336 | 1,554,855 |
| 64 | 1024 | 18,085 | 3,391 | 28.7960 | 1.5336 | 1,554,855 |
| 128 | 256 | 261,841 | 18,449 | 8.8033 | 1.1375 | 11,100,505 |
| 128 | 512 | 261,830 | 8,050 | 3.6186 | 0.4985 | 10,313,921 |
| 128 | 1024 | 261,831 | 8,029 | 3.6092 | 0.4972 | 10,312,007 |
| 256 | 256 | 2,903,279 | 220,007 | 8.0761 | 1.7588 | 90,384,635 |
| 256 | 512 | 2,903,278 | 122,365 | 4.1250 | 0.9626 | 85,421,531 |
| 256 | 1024 | 2,903,279 | 85,081 | 2.9381 | 0.6726 | 83,074,325 |

## Tile-size effects

These averages span the three L2 capacities at each matrix dimension.

| N | Tile | Mean L2 accesses | Mean L2 misses | Mean miss rate (%) | Mean MPKI |
|---:|---:|---:|---:|---:|---:|
| 64 | 16 | 7,520 | 3,394 | 45.1374 | 1.4837 |
| 64 | 32 | 10,629 | 3,394 | 31.9346 | 1.5453 |
| 64 | 64 | 36,107 | 3,394 | 9.4008 | 1.5763 |
| 128 | 16 | 137,208 | 12,782 | 9.3154 | 0.7627 |
| 128 | 32 | 345,029 | 11,390 | 3.3011 | 0.7105 |
| 128 | 64 | 303,266 | 10,355 | 3.4146 | 0.6601 |
| 256 | 16 | 3,475,353 | 147,445 | 4.2426 | 1.1259 |
| 256 | 32 | 2,792,707 | 110,906 | 3.9713 | 0.8863 |
| 256 | 64 | 2,441,775 | 169,101 | 6.9253 | 1.3818 |

Miss rate must be read with its denominator: tile sizes can produce different numbers of L2 requests. The report therefore includes absolute demand accesses, absolute misses, and MPKI. MPKI normalizes misses by the simulated instruction count; it does not account for latency or out-of-order overlap. Simulated cycles are specific to this gem5 model and are not measured latency on a physical processor.

## Per-run archive

Every results/N*_T*_L2*KiB directory contains the exact command, metadata and checksums, generated config.ini, raw stats.txt, and simulator stdout/stderr. The executable is in bin/.
