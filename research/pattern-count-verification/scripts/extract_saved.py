"""Extract the original effspm run records and the saved MSNBC pattern lists."""
import argparse
import ast
import csv
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("effspm", type=Path, help="Checkout containing the large-variant notebook and checkpoints")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    notebook = json.loads((args.effspm / "effspm_large_prefixspan_work.ipynb.ipynb").read_text())
    outputs = [out for cell in notebook["cells"] for out in cell.get("outputs", [])]
    rows = []
    for out in outputs:
        table = "".join(out.get("data", {}).get("text/html", []))
        if "<th>HTMiner</th>" in table:
            for tr in ET.fromstring(table[table.index("<table"):table.index("</table>") + 8]).findall(".//tbody/tr"):
                ds, p, _, h, b, proj, _ = [td.text for td in tr.findall("td")]
                for name, count in zip(["HTMiner", "BTMiner", "PrefixProjection"], [h, b, proj]):
                    rows.append([Path(ds).stem, float(p), name, int(count), "saved notebook"])
    for path in sorted(args.effspm.glob("large_variant_*_checkpoint.csv")):
        with path.open() as handle:
            for row in csv.DictReader(handle):
                if row["status"] != "completed" or row["error"]:
                    raise ValueError(f"Incomplete record in {path.name}")
                rows.append([Path(row["dataset"]).stem, float(row["minsup"]), row["algorithm"],
                             int(row["pattern_count"]), path.name])
    if len(rows) != 36 or len({tuple(row[:3]) for row in rows}) != 36:
        raise ValueError("Expected 36 distinct model runs")
    with (args.output / "effspm.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["dataset", "minimum_support", "model", "patterns", "source"])
        writer.writerows(rows)
    text = "\n".join("".join(out.get("text", [])) for out in outputs)
    large = [ast.literal_eval(x) for x in re.findall(r"^\[-[\d ,\-]+\]$", text, re.M)]
    spark = [ast.literal_eval(x) for x in re.findall(r"^(\[\[.*?\]\]) frequency =", text, re.M)]
    if len(large) != 13 or len(spark) != 26:
        raise ValueError("Unexpected size of MSNBC pattern lists")
    (args.output / "msnbc-patterns.json").write_text(json.dumps(
        {"LargeHTMiner": large, "Spark PrefixSpan": spark}, indent=2) + "\n")

if __name__ == "__main__":
    main()
