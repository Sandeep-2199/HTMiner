"""Run standalone HTMiner and capture its reported count and execution log."""
import argparse
import csv
from pathlib import Path
import re
import subprocess

GRID = {"MSNBC": (0.05, 0.01, 0.005), "kosarak": (0.01, 0.005, 0.001)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("datasets", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "native.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["dataset", "minimum_support", "patterns"])
        for dataset, levels in GRID.items():
            for support in levels:
                command = [str(args.binary.resolve()), "-folder", str(args.datasets.resolve()) + "/",
                           "-file", dataset, "-thr", str(support)]
                run = subprocess.run(command, capture_output=True, text=True, check=True)
                log = run.stdout + run.stderr
                (args.output / f"native-{dataset}-{support}.log").write_text(log)
                match = re.search(r"Found a total of (\d+) patterns", log)
                if not match or "TIME LIMIT REACHED" in log:
                    raise RuntimeError(f"Incomplete run for {dataset} at {support}")
                writer.writerow([dataset, support, int(match[1])])
                handle.flush()

if __name__ == "__main__":
    main()
