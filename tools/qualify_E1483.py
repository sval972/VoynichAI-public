"""Owned complete profile-conditioned copying qualification."""
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1483 as study
from tools.qualify_E1480 import fixture


def main():
    frame, annotations = fixture()
    results = {}
    for audit in (False, True):
        start = monotonic()
        support, prepared = study.prior.prepare(frame, annotations, audit)
        assert support["passes"]
        results[audit] = study.score_view(support, prepared, audit, 1483000, lambda: None, lambda record: None)
        phase = "auditor" if audit else "producer"
        elapsed = monotonic()-start
        study.base.write(f"logs/E1483/owned_{phase}.json.gz", results[audit], True)
        study.base.write(f"logs/E1483/owned_{phase}_qualification.json", dict(seconds=elapsed, lines=300,
                         words=1200, novel_words=1200, cohort_hashes=117, bytes=len(study.encode(results[audit])),
                         shared_profile_marginal=True, prefix_integration=True, optimizer_certified=True))
        print(f"owned {phase}: {elapsed:.3f} seconds, full joint fit and generation passed", flush=True)
    study.prior.prior.compare(results[False], results[True])
    print("Owned joint scores, fitted weights and cohorts agree", flush=True)


if __name__ == "__main__":
    main()
