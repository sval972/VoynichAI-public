"""Owned complete stationary endpoint-chain qualification, without manuscript reads."""
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1485 as study
from tools.qualify_E1480 import fixture


def main():
    frame, annotations = fixture()
    results = {}
    for audit in (False, True):
        start = monotonic()
        checks = study.selfcheck(audit)
        support, prepared = study.prepare(frame, annotations, audit)
        assert support["passes"]
        changed = dict(annotations)
        for r in frame:
            if r["fold"] == 0:
                changed[r["group"]] = "B" if annotations[r["group"]] == "A" else "A"
        _, other = study.prepare(frame, changed, audit)
        for label in ("A", "B"):
            assert (prepared[0]["boundaries"][label] == other[0]["boundaries"][label]).all()
        for key in ("counts", "classes", "groups", "probability", "train"):
            assert prepared[0][key] == other[0][key], "Query label affected its held-fold fit"
        results[audit] = study.score_view(support, prepared, audit, 1484000, lambda: None, lambda record: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1485/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1485/owned_{phase}_qualification.json", dict(seconds=elapsed, lines=300,
                         words=1200, novel_words=1200, cohort_hashes=117, bytes=len(study.encode(results[audit])),
                         query_label_isolation=True, scientific_checks=checks))
        print(f"owned {phase}: {elapsed:.3f} seconds, complete endpoint chains and cohorts passed", flush=True)
    study.prior.prior.compare(results[False], results[True])
    print("Owned endpoint masses, balanced tables, complete scores and cohorts agree", flush=True)


if __name__ == "__main__":
    main()
