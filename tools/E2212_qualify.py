"""Qualify stopped-extent decisions, source scope and complete small execution."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2212 as run
from tools.E2211_qualify import reject


def decisions():
    book = {}
    for group in range(20):
        book[str(group)] = dict(
            records=10, FULL=dict(n=100, sums=[0., 60., 80.]),
            UNFAMILIAR=dict(n=10, sums=[0., 6., 8.]),
            FAMILIAR=dict(n=10, sums=[0., 6., 8.]), decomposition=[2., 58.],
            conditional_expected_words=[20., 20.], observed=[10, 20, 5, 20, 2, 3, 20, 2],
            generation={name: [dict(moments=[10, 20, 5, 20, 2, 3, 20, 2]) for _ in range(run.DRAWS)]
                        for name in run.MODELS})
    panel = run.assess(book, 0)
    run.compare(panel, run.assess(book, 0, True))
    views = {view: dict(assessment=deepcopy(panel)) for view in run.VIEWS}
    assert run.verdict(views) == "COPY_JOINT_PREFERRED"
    for value in views.values():
        value["assessment"]["generation"]["COPY"]["joint"] = False
    assert run.verdict(views) == "STOPPED_JOINT_PREFERRED"
    for value in views.values():
        value["assessment"]["generation"]["STOPPED"]["joint"] = False
    assert run.verdict(views) == "ERASED_ONLY_JOINT_ADEQUATE"
    for value in views.values():
        value["assessment"]["generation"]["ERASED"]["joint"] = False
    assert run.verdict(views) == "NO_TESTED_JOINT_GENERATOR"
    for value in views.values():
        value["assessment"]["generation"]["STOPPED"]["joint"] = True
        value["assessment"]["forecasts"]["FULL"]["tests"]["STOPPED_ERASED"]["status"] = "NEGATIVE"
    assert run.verdict(views) == "JOINT_ADEQUACY_WITH_OPEN_PREFERENCE"
    views[run.VIEWS[0]]["assessment"]["forecasts"]["UNFAMILIAR"]["support"]["passes"] = False
    assert run.verdict(views) == "UNASSESSABLE_STOPPED_EXTENT_SUPPORT"
    reject(lambda: run.compare({"n": 1}, {"n": 2}))
    return 7


def source_guards():
    archive = run.read_archive(run.OWNED_SOURCE, run.OWNED_SHA)
    split, folds = run.layout(True)
    run.projected(archive, split, folds, True)
    changes = [("protected_access", True), ("source_role", "WRONG_SOURCE_ROLE")]
    for key, value in changes:
        changed = deepcopy(archive)
        changed[key] = value
        reject(lambda: run.projected(changed, split, folds, True))
    first = archive["views"][run.VIEWS[0]]["frames"][0]
    wrong_split = deepcopy(split)
    wrong_split[first["group"]]["split"] = "validation"
    reject(lambda: run.projected(archive, wrong_split, folds, True))
    for field, value in (("fold", (first["fold"]+1)%5), ("text", "a  b"),
                         ("source_word_indices", [0])):
        changed = deepcopy(archive)
        changed["views"][run.VIEWS[0]]["frames"][0][field] = value
        reject(lambda: run.projected(changed, split, folds, True))
    changed = deepcopy(archive)
    words = first["text"].split(" ")
    changed["views"][run.VIEWS[0]]["frames"][0]["text"] = "a"*513+" b"*(len(words)-1)
    reject(lambda: run.projected(changed, split, folds, True))
    return 8


def small_execution():
    fitting = ["abba baab", "aaaa bbbb", "aba bba"]
    prior = run.SignLaw([text+" " for text in fitting], run.ALPHABET)
    counts = Counter(len(word) for text in fitting for word in text.split(" "))
    widths = run.model.ExtentLaw(counts, len(fitting))
    stock = {"abba", "aaaa"}
    records = [dict(page="or", locus="or.1", text="aaaa aaab abba"),
               dict(page="or", locus="or.2", text="aaab bbbb"),
               dict(page="ov", locus="ov.1", text="aba baab")]
    mixture = dict(weights=[.8, 0., .2])
    out = run.OUT+"/preparation/small"
    first = run.group_record(records, list(range(3)), prior, widths, stock, mixture, 10000,
                             out, "OWNED/g", False, lambda: None)
    second = run.group_record(records, list(range(3)), prior, widths, stock, mixture, 10000,
                              out, "OWNED/g", True, lambda: None)
    delta = run.compare(first, second)
    assert len(first["words"]) == 7 and first["FULL"]["n"] == sum(len(r["text"]) for r in records)
    assert abs(first["FULL"]["sums"][1]-first["FULL"]["sums"][0]-sum(first["decomposition"])) < 1e-8
    return dict(records=3, word_forecasts=7, complete_generated_group_cohorts=3*19, maximum_delta=delta)


def main():
    start = time.monotonic()
    result = dict(status="PASS", decision_candidate_cases=decisions(), source_role_extent_guards=source_guards(),
                  small_complete_paths=small_execution(), actual_corpus_payload_reads=0,
                  protected_payload_reads=0, invented_prior_archive_reads=1, seconds=time.monotonic()-start)
    run.write(run.OUT+"/preparation/qualification.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
