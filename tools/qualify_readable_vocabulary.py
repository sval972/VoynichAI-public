"""Decision, paired-accounting and target-leakage checks using invented records."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import readable_vocabulary as study
from tools import readable_vocabulary_assessment as analysis
from tools.E2211 import compare


def book(observed, expected):
    result = {}
    for index in range(30):
        result[str(index)] = dict(forms={
            form: dict(words=40, observed_unfamiliar=observed[j],
                       expected_unfamiliar=40*expected[j])
            for j, form in enumerate(analysis.FORMS)},
            same_width=dict(words=40, expanded_minus_written_residual_sum=
                observed[1]-40*expected[1]-observed[0]+40*expected[0]))
    return result


def main():
    start = time.monotonic()
    cases = [
        (book([30,30],[.25,.25]), "READABLE_UNFAMILIAR_UNDERALLOCATION"),
        (book([10,10],[.75,.75]), "READABLE_UNFAMILIAR_OVERALLOCATION"),
        (book([20,20],[.5,.5]), "READABLE_ALLOCATION_WITHIN_MARGIN"),
        (book([30,10],[.25,.75]), "OPEN_OR_MIXED_READABLE_ALLOCATION"),
        ({}, "UNASSESSABLE_READABLE_ALLOCATION")]
    for ledger, expected in cases:
        producer = analysis.assess(ledger)
        auditor = analysis.assess(ledger, True)
        compare(producer, auditor)
        assert analysis.verdict(producer) == expected
    sparse = dict(list(cases[0][0].items())[:24])
    assert analysis.verdict(analysis.assess(sparse)) == "UNASSESSABLE_READABLE_ALLOCATION"
    missing = deepcopy(cases[0][0])
    for row in missing.values():
        row["same_width"] = dict(words=0, expanded_minus_written_residual_sum=0.)
    result = analysis.assess(missing)
    assert result["same_width_companion"]["expansion_change"]["status"] == "UNASSESSABLE"
    assert result["same_width_companion"]["support"]["zero_events"] == 30

    alphabet = ("a", "b", " ")
    prior = study.model.FactoredPrior(["a bbb a bbb "]*20, alphabet)
    stock = {"a", "bbb"}
    compiled = study.model.compile_stock(stock, alphabet)
    records_a = [dict(order=0, words=[["a","a"]])]
    records_b = [dict(order=0, words=[["b","b"]])]
    a = study.page_trace(records_a, 0, prior, stock, compiled)["events"][0]
    b = study.page_trace(records_b, 0, prior, stock, compiled)["events"][0]
    assert a[3] == b[3] and a[2] is False and b[2] is True
    assert a[3] > 0 and b[3] < 1
    assert a[2]-a[3] < 0 < b[2]-b[3]
    # Changing a future same-width target leaves the earlier probability unchanged.
    records = [dict(order=0, words=[["a","a"], ["b","b"]])]
    changed = deepcopy(records)
    changed[0]["words"][1] = ["a","a"]
    left = study.page_trace(records, 0, prior, stock, compiled)
    right = study.page_trace(changed, 0, prior, stock, compiled)
    assert left["events"][0] == right["events"][0]
    assert left["events"][1][3] == right["events"][1][3]
    assert left["events"][1][2] != right["events"][1][2]
    audit = study.page_trace(records, 0, prior, stock, compiled, True)
    compare(left, audit)

    proof = dict(status="PASS", seconds=time.monotonic()-start, root_outcomes=5,
                 support_guards=2, opposite_consistent_stock_targets=2,
                 target_and_future_same_width_leakage_checks=3,
                 producer_auditor_before_target_values_compared=True,
                 actual_payload_reads=0, protected_payload_reads=0)
    out = ROOT/"results/preparation/20261119_readable_vocabulary"
    out.mkdir(parents=True,exist_ok=True)
    (out/"pipeline_math_qualification.json").write_text(json.dumps(proof,indent=2)+"\n")
    print(proof)


if __name__ == "__main__":
    main()
