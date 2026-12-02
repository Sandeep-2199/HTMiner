"""Compare saved MSNBC patterns after restoring the original event labels."""
import argparse
from collections import Counter
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("pattern_lists", type=Path)
    args = parser.parse_args()
    supports = Counter()
    n = 0
    with args.dataset.open() as handle:
        for line in handle:
            tokens = line.split()
            if tokens:
                n += 1
                supports.update({abs(int(token)) for token in tokens})
    frequent = sorted(item for item, count in supports.items() if count * 100 >= n * 5)
    labels = dict(enumerate(frequent, start=1))
    patterns = json.loads(args.pattern_lists.read_text())
    decoded = {tuple(labels[abs(i)] for i in p) for p in patterns["LargeHTMiner"] if len(p) >= 2}
    reference = {tuple(group[0] for group in p) for p in patterns["Spark PrefixSpan"] if len(p) >= 2}
    print("MSNBC sequences:", n)
    print("Compact ID to original ID:", labels)
    print("Distinct multi-event patterns:", len(decoded), "LargeHTMiner /", len(reference), "Spark")
    print("Only in LargeHTMiner:", sorted(decoded - reference))
    print("Only in Spark:", sorted(reference - decoded))
    if decoded != reference or len(reference) != 13:
        raise SystemExit("Pattern identity check failed")

if __name__ == "__main__":
    main()
