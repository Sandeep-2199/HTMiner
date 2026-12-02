"""Build a six-row comparison from the saved run records."""
import argparse
import csv
from pathlib import Path

MODELS = ["HTMiner", "BTMiner", "PrefixProjection", "LargeHTMiner", "LargeBTMiner", "LargePrefixProjection"]
GRID = [(ds, p) for ds, levels in [("MSNBC", [.05, .01, .005]), ("kosarak", [.01, .005, .001])] for p in levels]
PAPER = {("MSNBC", .01): 254, ("kosarak", .01): 329, ("kosarak", .005): 1462, ("kosarak", .001): 758141}

def index_records(path, by_model=False):
    records = {}
    with path.open() as handle:
        for row in csv.DictReader(handle):
            key = (row["dataset"], float(row["minimum_support"]))
            if by_model:
                key += (row["model"],)
            if key in records:
                raise ValueError(f"Duplicate record {key} in {path}")
            records[key] = row
    return records

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    saved = index_records(args.evidence / "effspm.csv", by_model=True)
    native = index_records(args.evidence / "native.csv")
    spark = index_records(args.evidence / "spark.csv")
    rows = []
    for key in GRID:
        ds, support = key
        counts = {model: int(saved[(*key, model)]["patterns"]) for model in MODELS}
        counts["native_HTMiner"] = int(native[key]["patterns"])
        row = dict(dataset=ds, minimum_support=support, **counts)
        if key not in spark:
            rows.append(dict(**row, spark_total=None, spark_singletons=None, spark_multi_event=None,
                             count_agreement="Spark pending", paper_table_3=PAPER.get(key, "")))
            continue
        total, singles, longer = (int(spark[key][field]) for field in ["total", "singletons", "multi_event"])
        if singles + longer != total:
            raise ValueError(f"Spark counts do not add up for {key}")
        status = "Match" if all(v == longer for v in counts.values()) else "Mismatch"
        rows.append(dict(**row, spark_total=total,
                         spark_singletons=singles, spark_multi_event=longer, count_agreement=status,
                         paper_table_3=PAPER.get(key, "")))
    with args.output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
