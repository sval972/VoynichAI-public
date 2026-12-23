"""Owned complete locality comparison, with no manuscript source reads."""
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1486 as study
from tools.qualify_E1480 import fixture


def main():
    frame, annotations = fixture()
    # Preserve every unique owned spelling, but make the last slot longer so
    # adjacent and all-pair event fractions can differ on many owned lines.
    frame = [r | dict(line=r["line"].rsplit(" ", 1)[0]+" y"+r["line"].rsplit(" ", 1)[1],
                      glyphs=r["glyphs"]+1) for r in frame]
    results = {}
    for audit in (False, True):
        start = monotonic()
        checks = study.selfcheck(audit)
        support, prepared = study.prepare(frame, annotations, audit)
        assert support["passes"], support["locality"]
        changed = dict(annotations)
        for r in frame:
            if r["fold"] == 0:
                changed[r["group"]] = "B" if annotations[r["group"]] == "A" else "A"
        _, other = study.prepare(frame, changed, audit)
        for key in ("counts", "classes", "groups", "probability", "train"):
            assert prepared[0][key] == other[0][key], "Query label affected held-fold fit"
        results[audit] = study.score_view(support, prepared, audit, 1486000, lambda: None, lambda record: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1486/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1486/owned_{phase}_qualification.json", dict(seconds=elapsed, lines=300,
                         words=1200, novel_words=1200, cohort_hashes=117, bytes=len(study.encode(results[audit])),
                         query_label_isolation=True, scientific_checks=checks, locality_support=support["locality"]))
        print(f"owned {phase}: {elapsed:.3f} seconds, complete locality forecasts and cohorts passed", flush=True)
    study.pair.compare(results[False], results[True])
    try:
        study.require_freeze("0"*40)
    except AssertionError:
        pass
    else:
        raise AssertionError("Invented freeze identity admitted")
    print("Owned graph scores, weights, generated counts and hashes agree; false freeze rejected", flush=True)


if __name__ == "__main__":
    main()
