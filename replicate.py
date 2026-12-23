"""Run the native strict portion of E030 against the distributed corpus."""
import json
from pathlib import Path

from src.statistics.positional_inventory import EVA_INVENTORY, inventory

ROOT = Path(__file__).resolve().parent


def readings(source):
    with (ROOT / "corpus" / (source + ".jsonl")).open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["source_id"] != source:
                raise ValueError("Mixed readings")
            if row["split"] == "train" and row["line_analysis_eligible"]:
                row["tokens"] = row["strict_tokens"]
                yield row


def calculate(source):
    records = list(readings(source))
    summary, _, _ = inventory(records, "EVA", EVA_INVENTORY)
    return summary


if __name__ == "__main__":
    import csv

    with (ROOT / "data/positions.csv").open(encoding="utf-8") as f:
        reference = list(csv.DictReader(f))
    for source in ["IT", "ZL"]:
        result = calculate(source)
        print(source, result["loci"], "locations,", result["tokens"], "tokens")
        for unit in result["units"]:
            if unit["unit"] not in ("m", "r", "n"):
                continue
            observed = (unit["occurrences"], unit["final"], unit["line_final_final_count"])
            print(" ", unit["unit"], "total / word-final / line-final", observed)
            for ref in reference:
                if (ref["reading"], ref["sign"]) == (source, unit["unit"]):
                    if observed != tuple(int(ref[k]) for k in ("total", "token_final", "line_final")):
                        raise ValueError("Does not reproduce the archived count")
