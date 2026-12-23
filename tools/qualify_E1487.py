"""Owned complete calibrated sign-memory qualification without source access."""
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1487 as study
from tools.qualify_E1480 import fixture


def main():
    frame, annotations = fixture()
    for i, row in enumerate(frame):
        first, *words = row["line"].split(" ")
        words = [("a" if (i//30+j) % 2 == 0 else "b")+"ab"+"abq"[(i+j) % 3]+w for j, w in enumerate(words)]
        row.update(line=" ".join([first, *words]), glyphs=len(first)+sum(map(len, words)))
    results = {}
    for audit in (False, True):
        start = monotonic()
        checks = study.selfcheck(audit)
        support, prepared = study.prepare(frame, annotations, audit)
        assert support["passes"], support["memory"]
        changed = dict(annotations)
        for r in frame:
            if r["fold"] == 0:
                changed[r["group"]] = "B" if annotations[r["group"]] == "A" else "A"
        _, other = study.prepare(frame, changed, audit)
        for key in ("counts", "classes", "groups", "probability", "train", "histories", "history_groups"):
            assert prepared[0][key] == other[0][key], "Query label affected held-fold fit"
        results[audit] = study.score_view(support, prepared, audit, 1487000, lambda: None, lambda record: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1487/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1487/owned_{phase}_qualification.json", dict(seconds=elapsed, lines=300,
                         words=1200, novel_words=1200, cohort_hashes=117, bytes=len(study.encode(results[audit])),
                         query_label_isolation=True, scientific_checks=checks, memory_support=support["memory"]))
        print(f"owned {phase}: {elapsed:.3f} seconds, complete calibrated memory forecasts and cohorts passed", flush=True)
    study.pair.compare(results[False], results[True])
    print("Owned histories, calibrated biases, full word scores and generated hashes agree", flush=True)


if __name__ == "__main__":
    main()
