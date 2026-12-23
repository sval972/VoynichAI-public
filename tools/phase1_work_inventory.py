"""Inventory external controls by work, implementation, and random seed. No target text."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from src.statistics.campaign_books import WORKS, plaintext


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/preparation/phase1"


def read(path):
    return json.loads(path.read_bytes())


def inventory():
    base = ROOT / "results/E2359"
    works = {}
    for name in WORKS:
        words = plaintext(name)
        works[name] = dict(words=len(words), types=len(set(words)),
                           er_ur=sum(len(w) > 2 and w.endswith(("er", "ur")) for w in words))
    stages = {}
    previous = set()
    java_seeds = set()
    for stage in ("reference", "band", "challenge"):
        counts = Counter()
        seeds = defaultdict(set)
        physical_sources = Counter()
        effective = []
        for p in sorted((base / "calibration_v1" / stage).glob("*/generation.json")):
            record = read(p)
            assert record["partition"] == stage
            family = record["family"]
            counts[family] += 1
            seeds[record["seed"]].add(family)
            if family == "timm":
                effective.append(record["provenance"][0]["java_seed"])
            elif family != "grille":
                names = {r["work"] for r in record["provenance"]}
                for name in names:
                    physical_sources[name] += 1
        stages[stage] = dict(books=counts, seeds=len(seeds),
                             seeds_shared_across_6=sum(len(v) == 6 for v in seeds.values()),
                             seeds_already_seen=len(previous.intersection(seeds)),
                             java_seed_collisions=len(effective) - len(set(effective) - java_seeds),
                             books_using_each_work=physical_sources)
        previous.update(seeds)
        java_seeds.update(effective)
    directory = ROOT / "results/feasibility/abbr_direction"
    key = read(directory / "opened_custody_key.json")
    checks = read(directory / "custody_commitment.json")
    assert set(checks["offers"]) == set(key["offers"])
    for ident, digest in checks["offers"].items():
        p = ROOT / "tmp/abbr_direction_blind" / (ident + ".json")
        assert sha256(p.read_bytes()).hexdigest() == digest == key["offers"][ident]["sha256"]
    interventions = {}
    for name, details in key["support"].items():
        interventions[name] = dict(
            groups=len(details["family_tokens"]),
            source_ids=sum(len(v) for v in details["selected_family_documents"].values()),
            tokens=details["collected_tokens"], runs=details["runs"], edges=details["edges"],
            changed=details["sham"]["changed_target"],
            sham_equals_diplomatic=details["sham"].get("sham_equals_diplomatic", 0))
    return dict(works=works, stages=stages, historical_interventions=interventions)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    result = json.dumps(inventory(), indent=2, sort_keys=True) + "\n"
    target = OUT / "work_inventory.json"
    if target.exists() and target.read_text() != result:
        raise ValueError("Previous inventory differs")
    target.write_text(result, encoding="utf-8")
    print(result)
