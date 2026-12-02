"""Mine both datasets with Spark and record counts by number of events."""
import argparse
import csv
from pathlib import Path
from pyspark.ml.fpm import PrefixSpan
from pyspark.sql import SparkSession

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datasets", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    spark = (SparkSession.builder.master("local[4]").appName("VerifyPatternCounts")
             .config("spark.ui.enabled", "false").config("spark.driver.memory", "4g").getOrCreate())
    try:
        with (args.output / "spark.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["dataset", "minimum_support", "total", "singletons", "multi_event"])
            for dataset, levels in {"MSNBC": [.05, .01, .005], "kosarak": [.01, .005, .001]}.items():
                lines = spark.read.text(str(args.datasets / f"{dataset}.txt")).where("trim(value) <> ''")
                sequences = lines.selectExpr(
                    r"transform(split(trim(value), r'\s+'), x -> array(-cast(x as int))) as sequence"
                ).cache()
                stats = sequences.selectExpr("count(*) as n", "max(size(sequence)) as longest",
                                             "min(array_min(flatten(sequence))) as smallest").first()
                if stats.smallest <= 0:
                    raise ValueError("Expected one negative event token per itemset")
                for support in levels:
                    miner = PrefixSpan(minSupport=support, maxPatternLength=stats.longest,
                                       maxLocalProjDBSize=4000000)
                    patterns = miner.findFrequentSequentialPatterns(sequences)
                    counts = patterns.selectExpr("count(*)", "count_if(size(flatten(sequence)) = 1)",
                                                 "count_if(size(flatten(sequence)) >= 2)").first()
                    writer.writerow([dataset, support, *counts])
                    handle.flush()
                sequences.unpersist()
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
