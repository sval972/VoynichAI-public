"""Run the native strict portion of E030 against the distributed corpus."""
import csv
import json
from pathlib import Path

from src.statistics.positional_inventory import EVA_INVENTORY, inventory

ROOT = Path(__file__).resolve().parent
TOTALS = {"IT": (1575, 14251), "ZL": (682, 5682)}
SIGNS = ("m", "r", "n")


def readings(source):
    with (ROOT / "corpus" / (source + ".jsonl")).open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["source_id"] != source:
                raise ValueError("Mixed readings")
            if row["split"] == "train" and row["line_analysis_eligible"]:
                if not row["strict_tokens"]:
                    raise ValueError(f"{source} eligible record lacks strict tokens")
                row["tokens"] = row["strict_tokens"]
                yield row


def calculate(source):
    records = list(readings(source))
    summary, _, _ = inventory(records, "EVA", EVA_INVENTORY)
    return summary


def verify():
    expected = {}
    with (ROOT / "data/positions.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["reading"], row["sign"])
            if key in expected:
                raise ValueError(f"Duplicate reference {key}")
            expected[key] = tuple(int(row[k]) for k in ("total", "token_final", "line_final"))
    required = {(s, u) for s in TOTALS for u in SIGNS}
    if expected.keys() != required:
        raise ValueError(f"Missing or unexpected references {sorted(required ^ expected.keys())}")

    for source, totals in TOTALS.items():
        result = calculate(source)
        if (result["loci"], result["tokens"]) != totals:
            raise ValueError(f"{source} expected {totals} locations and tokens")
        print(source, result["loci"], "locations,", result["tokens"], "tokens")
        for sign in SIGNS:
            matches = [u for u in result["units"] if u["unit"] == sign]
            if len(matches) != 1:
                raise ValueError(f"{source} {sign} expected one unit, found {len(matches)}")
            unit = matches[0]
            observed = (unit["occurrences"], unit["final"], unit["line_final_final_count"])
            if observed != expected[source, sign]:
                raise ValueError(f"{source} {sign} expected {expected[source, sign]}, got {observed}")
            print(" ", sign, "total / word-final / line-final", observed)
    print("PASS  Both sample sizes and all six reference rows agree.")


if __name__ == "__main__":
    verify()
