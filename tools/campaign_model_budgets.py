"""Sum the elapsed times actually recorded for the frozen known-book budget."""

from collections import Counter, defaultdict
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "results/E2359"


def summarize():
    costs = defaultdict(Counter)
    for path in sorted((BASE / "calibration_v1").glob("*/*/generation.json")):
        book = path.parent
        record = json.loads(path.read_bytes())
        tally = costs[record["family"]]
        tally[record["partition"]] += 1
        tally["generation_seconds"] += record["seconds"]
        tally["compressed_sample_bytes"] += (book / "known_book.json.gz").stat().st_size
        for witness in ("ZL", "IT"):
            features = json.loads((book / (witness + ".json")).read_bytes())
            tally[witness + "_measured_seconds"] += sum(features["seconds"].values())
    assert len(costs) == 6
    for tally in costs.values():
        assert (tally["reference"], tally["band"], tally["challenge"]) == (4, 6, 10)
    return dict(definition="Elapsed process seconds summed across books, including concurrent work. "
                "Witness times cover core, order and prediction stages. They exclude uninstrumented "
                "projections, group deletions and orchestration. One setting per family.",
                families=costs)


if __name__ == "__main__":
    (BASE / "model_budgets.json").write_bytes(
        (json.dumps(summarize(), sort_keys=True, indent=2) + "\n").encode())
