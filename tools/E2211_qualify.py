"""Qualify complete decisions, original source guards and generated moment accounting."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2211 as run


def reject(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError("Invalid owned case was accepted")


def decision_checks():
    book = {}
    for group in range(20):
        book[str(group)] = dict(
            records=10, FULL=dict(n=100, sums=[0., 20., 10., 60.]),
            UNFAMILIAR=dict(n=10, sums=[0., 2., 1., 6.]),
            FAMILIAR=dict(n=10, sums=[0., 2., 1., 6.]),
            observed=[10, 20, 5, 20, 2, 3, 20, 2],
            generation={name: [dict(moments=[10, 20, 5, 20, 2, 3, 20, 2]) for _ in range(run.DRAWS)]
                        for name in run.model.MODELS},
        )
    panel = run.assess(book, 0)
    independent = run.assess(book, 0, True)
    run.compare(panel, independent)
    assert run.predictive_pass(panel)
    views = {view: dict(assessment=deepcopy(panel)) for view in run.VIEWS}
    assert run.verdict(views) == "TWO_SCALE_JOINT_PREDICTIVE"
    for value in views.values():
        value["assessment"]["generation"]["TWO_SCALE"]["joint"] = False
    assert run.verdict(views) == "TWO_SCALE_PREDICTIVE_ONLY"
    for value in views.values():
        value["assessment"]["forecasts"]["FULL"]["tests"]["TWO_WORD"]["status"] = "NEGATIVE"
        for name in run.model.MODELS:
            value["assessment"]["generation"][name]["joint"] = False
    assert run.verdict(views) == "NO_TESTED_JOINT_GENERATOR"
    for value in views.values():
        value["assessment"]["generation"]["WORD"]["joint"] = True
    assert run.verdict(views) == "SINGLE_SCALE_ADEQUACY_WITH_OPEN_PREDICTION"
    for value in views.values():
        value["assessment"]["generation"]["TWO_SCALE"]["joint"] = True
    assert run.verdict(views) == "OPEN_OR_MIXED"
    views[run.VIEWS[0]]["assessment"]["forecasts"]["UNFAMILIAR"]["support"]["passes"] = False
    assert run.verdict(views) == "UNASSESSABLE_TWO_SCALE_SUPPORT"
    assert run.estimate({str(i): -.2 for i in range(20)}, 1, .005)["status"] == "NEGATIVE"
    assert run.estimate({str(i): 0. for i in range(20)}, 1, .005)["status"] == "EQUIVALENT"
    return 8


def source_guards():
    archive = run.read_archive(run.OWNED_SOURCE, run.OWNED_SHA)
    split, folds = run.layout(True)
    run.projected(archive, split, folds, True)
    checks = 1
    changed = deepcopy(archive)
    changed["protected_access"] = True
    reject(lambda: run.projected(changed, split, folds, True))
    checks += 1
    changed = deepcopy(archive)
    changed["source_role"] = "OTHER_ROLE"
    reject(lambda: run.projected(changed, split, folds, True))
    checks += 1
    first = archive["views"][run.VIEWS[0]]["frames"][0]
    changed_split = deepcopy(split)
    changed_split[first["group"]]["split"] = "validation"
    reject(lambda: run.projected(archive, changed_split, folds, True))
    checks += 1
    for key, value in (("fold", (first["fold"]+1)%5), ("text", "a  b"), ("text", "a!b"),
                       ("source_word_indices", [0])):
        changed = deepcopy(archive)
        changed["views"][run.VIEWS[0]]["frames"][0][key] = value
        reject(lambda: run.projected(changed, split, folds, True))
        checks += 1
    changed = deepcopy(archive)
    changed["views"][run.VIEWS[0]]["frames"][1] = changed["views"][run.VIEWS[0]]["frames"][0]
    reject(lambda: run.projected(changed, split, folds, True))
    checks += 1
    return checks


def moments_checks():
    records = [dict(page="p", text="aaa aaa aab"), dict(page="p", text="aaa bbb"),
               dict(page="q", text="aab bbb")]
    texts = [record["text"] for record in records]
    first = run.moments(records, texts, {"aaa"})
    second = run.moments(records, texts, {"aaa"}, True)
    assert first == second == [3, 7, 4, 5, 1, 2, 6, 2], first
    assert np.isfinite(run.rates(first)).all()
    reject(lambda: run.compare({"n": 3}, {"n": 4}))
    reject(lambda: run.compare({"x": 1.}, {"x": 1.1}))
    return 4


def main():
    start = time.monotonic()
    result = dict(status="PASS", decision_support_and_signed_cases=decision_checks(),
                  owned_source_projection_guards=source_guards(), moment_and_candidate_refusals=moments_checks(),
                  actual_corpus_payload_reads=0, protected_payload_reads=0, invented_prior_archive_reads=1,
                  seconds=time.monotonic()-start)
    run.write(run.OUT+"/preparation/qualification.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
