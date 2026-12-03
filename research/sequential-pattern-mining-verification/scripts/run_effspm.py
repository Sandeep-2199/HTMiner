"""Repeat the six effspm runs for one dataset and support threshold."""
import argparse
import csv
from pathlib import Path
import sys
import effspm

MODELS = ("HTMiner", "BTMiner", "PrefixProjection", "LargeHTMiner", "LargeBTMiner", "LargePrefixProjection")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("support", type=float)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["dataset", "minimum_support", "model", "patterns"])
    for model in MODELS:
        mine = getattr(effspm, model)
        if model.startswith("Large"):
            result = mine(str(args.dataset), minsup=args.support, time_limit=36000,
                          preproc=False, use_dic=False, verbose=False, out_file="")
        else:
            result = mine(str(args.dataset), args.support)
        patterns = result["patterns"] if isinstance(result, dict) else result
        if any(len(pattern) < 2 for pattern in patterns):
            raise ValueError(f"Unexpected singleton in {model} output")
        writer.writerow([args.dataset.stem, args.support, model, len(patterns)])
        sys.stdout.flush()
        del patterns, result

if __name__ == "__main__":
    main()
