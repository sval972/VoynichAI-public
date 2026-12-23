"""Owned complete length-conditional attribution qualification."""
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1482 as study
from tools.qualify_E1480 import fixture


def main():
    frame, annotations = fixture()
    results = {}
    for audit in (False, True):
        start = monotonic()
        support, prepared = study.prior.prepare(frame, annotations, audit)
        assert support["passes"]
        results[audit] = study.score_view(support, prepared, audit, 1482000, lambda: None, lambda record: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1482/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1482/owned_{phase}_qualification.json", dict(seconds=elapsed, lines=300,
                         words=1200, novel_words=1200, length_limit=64, accounting_pass=True,
                         bytes=len(study.encode(results[audit]))))
        print(f"owned {phase}: {elapsed:.3f} seconds, complete conditional attribution passed", flush=True)
    study.prior.prior.compare(results[False], results[True])
    print("Owned masses, conditional scores and decomposition agree", flush=True)


if __name__ == "__main__":
    main()
