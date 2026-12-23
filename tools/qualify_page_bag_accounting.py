"""Exhaustive page-width allocations and planted component-location worlds."""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import page_bag_accounting as study


def records(pages):
    return [dict(page=page,text=text) for page,texts in pages.items() for text in texts]


def allocations(rows):
    slots = defaultdict(list)
    words = defaultdict(list)
    original = [row["text"].split(" ") for row in rows]
    for ri,row in enumerate(rows):
        for wi,word in enumerate(original[ri]):
            key = row["page"],len(word)
            slots[key].append((ri,wi))
            words[key].append(word)
    keys = sorted(slots)
    options = [sorted(set(permutations(words[key]))) for key in keys]
    for assignment in product(*options):
        changed = [list(row) for row in original]
        for key,values in zip(keys,assignment,strict=True):
            for (ri,wi),word in zip(slots[key],values,strict=True):
                changed[ri][wi] = word
        yield [" ".join(row) for row in changed]


def world(actual_pages, generated_pages):
    rows = records(actual_pages)
    generated = [text for page,texts in generated_pages.items() for text in texts]
    actual = study.measure(rows,[row["text"] for row in rows])
    cohort = study.measure(rows,generated)
    book = {"invented"+str(i):dict(actual=actual,generation={m:[cohort for _ in range(19)] for m in study.MODELS})
            for i in range(20)}
    return book


def main():
    cases = [
        {"p":["aa ab","bb ba"]},
        {"p":["a a","b b"]},
        {"p":["a aa","b ab","bb cc"]},
        {"p":["a b aa ab"]},
        {"p":["a"]},
        {"p":["a a","a a"],"q":["b b","b b"]}]
    total = 0
    for pages in cases:
        rows = records(pages)
        texts = [row["text"] for row in rows]
        producer = study.measure(rows,texts)
        assert producer == study.measure(rows,texts,True)
        counts = [study.measure(rows,changed,True)["near"] for changed in allocations(rows)]
        assert Fraction(sum(counts),len(counts)) == Fraction(producer["expected"])
        total += len(counts)
    isolated = study.measure(records(cases[-1]),[row["text"] for row in records(cases[-1])])
    assert Fraction(isolated["expected"]) == 0
    combined_rows = [dict(row,page="combined") for row in records(cases[-1])]
    assert Fraction(study.measure(combined_rows,[row["text"] for row in combined_rows])["expected"]) > 0
    mix_actual = {str(i):texts for i,texts in enumerate((["a a","b b"],["a b","a b"],["a b","a b"])*2)}
    mix_generated = {page:["a a","a a"] for page in mix_actual}
    order_actual = {str(i):["a b","a b"] for i in range(5)}
    order_generated = {page:["a a","b b"] for page in order_actual}
    worlds = [(world(mix_actual,mix_generated),"POSITIVE"),
              (world(order_actual,order_generated),"NEGATIVE"),
              (world(order_actual,order_actual),"EQUIVALENT")]
    maximum = 0.
    for book,expected in worlds:
        values = [study.infer(book,"HURDLE_FRESH",2231999,audit) for audit in (False,True)]
        assert [v["status"] for v in values] == [expected,expected]
        for row in values[0]["groups"].values():
            exact = row["exact"]
            assert Fraction(exact["inventory"])+Fraction(exact["association"]) == Fraction(exact["gap"])
        maximum = max(maximum,*(abs(a-b) for a,b in zip(values[0]["tests"]["dominance"]["range"],
                                                       values[1]["tests"]["dominance"]["range"],strict=True)))
    labels = []
    for status in ("POSITIVE","NEGATIVE","EQUIVALENT","OPEN","UNASSESSABLE"):
        labels.append(study.verdict({view:dict(assessment=dict(HURDLE_FRESH=dict(status=status))) for view in study.VIEWS}))
    assert labels == ["PAGE_INVENTORY_COMPONENT_LARGER","RECORD_ASSOCIATION_COMPONENT_LARGER",
                      "DOMINANCE_WITHIN_PRACTICAL_BAND","OPEN_OR_MIXED_PAGE_INVENTORY","UNASSESSABLE_PAGE_INVENTORY"]
    print(json.dumps(dict(status="PASS",exact_allocation_cases=len(cases),allocations=total,
        planted_component_worlds=3,outcome_branches=5,page_vs_group_control=True,
        degenerate_cases_retained=True,maximum_audit_delta=maximum,actual_source_admissions=0)))


if __name__ == "__main__":
    main()
