"""Audit the prospective rule on released numeric records, without reading grades or keys."""
from hashlib import sha256
import json
from math import isfinite, log
from pathlib import Path


ROOT = Path("results/preparation/phase1")
SWITCH = ROOT / "paired_grade_switch"
VIEWS = ("IT", "ZL")
CUTOFF = log(20)


def sealed(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == path.with_suffix(".sha256").read_text().strip()
    return json.loads(raw)


def passes_original(views):
    assert all(v["reason"] == "graded" and v["events"] == 134 for v in views.values())
    for v in views.values():
        margins = [v["model"] - q for q in v["rivals"]]
        assert len(margins) == 4 and all(map(isfinite, margins))
        assert margins == v["ratios"] and v["pass20"] == (min(margins) >= CUTOFF)
    return views["IT"]["call"] == views["ZL"]["call"] in ("F", "L") and all(
        v["pass20"] for v in views.values())


def main():
    authentic = sealed(ROOT/"paired_key_mixture/forecast.json")
    roster = sealed(SWITCH/"prepare.json")["cases"]
    assert len({c["label"] for c in roster}) == len(roster) == 8
    for case in roster:
        rows = json.loads((SWITCH/(case["label"]+".json")).read_bytes())
        base = authentic[case["handle"]]
        qualified = passes_original(base)
        assert rows["eligible"] == len(rows["rows"]) == len(case["eligible"])
        assert len(rows["rows"]) + rows["excluded"] == 325
        pairs = [tuple(r["swap"]) for r in rows["rows"]]
        assert len(set(pairs)) == len(pairs) and all(0 <= x < y < 26 for x,y in pairs)
        gaps = []
        survivors = []
        for r, assigned in zip(rows["rows"], case["eligible"], strict=True):
            assert all(r[k] == assigned[k] for k in ("swap", "changed"))
            assert all(29 <= r["changed"][w] <= 134 for w in VIEWS)
            altered = r["views"]
            assert all(altered[w]["call"] == base[w]["call"] for w in VIEWS)
            assert passes_original(altered) == r["joint"]
            delta = [base[w]["model"] - altered[w]["model"] for w in VIEWS]
            reciprocal = [altered[w]["model"] - base[w]["model"] for w in VIEWS]
            assert reciprocal == [-d for d in delta]
            gaps.append(delta)
            if r["joint"]:
                survivors.append((r["swap"], reciprocal))
        minima = list(map(min,zip(*gaps))) if gaps else []
        certified = qualified and bool(gaps) and min(minima) >= CUTOFF
        print(case["label"], len(gaps), qualified, minima, certified, survivors)


if __name__ == "__main__":
    main()
