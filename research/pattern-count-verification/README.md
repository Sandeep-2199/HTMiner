# Sequential pattern count verification

This project checks whether the sequential pattern miners return the same number of frequent patterns on MSNBC and Kosarak when a pattern must contain at least two events.

**All eight implementations agree at all six settings.** Every fresh effspm count also matched its historical record. Spark returned 759,400 patterns on Kosarak at 0.1% support. Removing 1,259 singletons leaves 758,141 multi-event patterns.

| Dataset | Minimum support | Multi-event patterns in each implementation |
| --- | ---: | ---: |
| MSNBC | 5% | 13 |
| MSNBC | 1% | 254 |
| MSNBC | 0.5% | 828 |
| Kosarak | 1% | 329 |
| Kosarak | 0.5% | 1,462 |
| Kosarak | 0.1% | 758,141 |

## Read the results

| Open | What it shows |
| --- | --- |
| [Verification notebook](notebooks/pattern-count-verification.ipynb) | Six benchmark settings, the effect of removing singletons, and the MSNBC event-label check |
| [Model-by-model results](results/pattern-counts.csv) | One column per implementation, plus the published counts where the paper used the same threshold |
| [Evidence](results/evidence) | Saved effspm records, standalone C++ logs, Spark output, and the event-label comparison |
| [Scripts](scripts) | Commands for reproducing the runs and rebuilding the comparison |

## How the comparison works

The unit of comparison is one dataset at one minimum support threshold. The original notebook records three effspm implementations. Its checkpoint files record the three large variants. The file `effspm-rerun.csv` records all 36 fresh effspm counts. The verification also adds fresh runs of the standalone HTMiner executable and Apache Spark PrefixSpan. Each miner processes the same underlying sequences. In these two files, every itemset contains exactly one event.

Spark returns single-event patterns. We count its output twice, once across all patterns and once across patterns containing at least two events. The second count is compared with each effspm implementation and the standalone executable. The input's longest sequence supplies Spark's maximum pattern length to avoid truncating longer patterns.

Table 3 on page 20 of *Memory-Efficient Sequential Pattern Mining with Hybrid Tries* reports four settings in this grid. The two blank paper cells correspond to MSNBC at 5% and 0.5%. [Published paper](https://www.jmlr.org/papers/v25/22-0125.html)

## Rebuild the results

From this directory, Python 3 can rebuild the comparison using the committed evidence.

```sh
python3 scripts/compare.py results/evidence results/pattern-counts.csv
```

To repeat the six effspm models at one setting, use a Python environment with this project's effspm extension installed. The command prints one count per model and checks the length of every returned pattern.

```sh
python3 scripts/run_effspm.py "$DATASETS/MSNBC.txt" 0.05
```

To repeat the standalone and Spark mining, use a separate output directory. Set `DATASETS` to the directory containing the two text files and `HTMINER_BIN` to the compiled standalone executable. The Spark run used PySpark 3.5.4, Java 17, four local worker threads, and a 4 GB driver heap. The final Kosarak case takes considerably longer than the first five.

```sh
python3 scripts/run_native.py "$HTMINER_BIN" "$DATASETS" rerun
python3 scripts/run_spark.py "$DATASETS" rerun
python3 scripts/check_pattern_ids.py "$DATASETS/MSNBC.txt" results/evidence/msnbc-patterns.json
```

To re-extract the historical records, set `EFFSPM_CHECKOUT` to the directory containing the original large-variant notebook and the six checkpoint CSV files. The evidence file identifies the source checkpoint for each large-variant run. Copying the bundled evidence into a new analysis is sufficient if those historical files are unavailable.

```sh
python3 scripts/extract_saved.py "$EFFSPM_CHECKOUT" rerun
python3 scripts/compare.py rerun rerun/pattern-counts.csv
```

## Dataset provenance

| Dataset | Sequences | SHA-256 of input file |
| --- | ---: | --- |
| MSNBC | 989,818 | `1dc1f2506aede5d85d73379d6a99369ef4c3588ded5b7d942f9a210bbe8ce3d3` |
| Kosarak | 990,002 | `05794018190d1f4f0619d32ada5927453a6ed3d8201c2aaf6b282bc351578581` |

Both local dataset copies had identical content. The historical notebook was `effspm_large_prefixspan_work.ipynb.ipynb`. The local effspm checkout was based on `b0709a9`, and the HTMiner checkout on `10e0d12`. The native runs used the existing local executable. Its SHA-256 was `70bdb52d74f3715c53e5e6b8f08b3803c2a06dd355b920d88a5d7d1c40ee3234`. The local checkout contained source edits.

## Next research step

The professor asked for count agreement. A separate follow-up is to compare pattern identities at each remaining threshold. Start with MSNBC at 1%. Reconstruct the event-label mapping for that run, compare the two sets, and record examples from either set difference. The saved 5% MSNBC example demonstrates the method.
