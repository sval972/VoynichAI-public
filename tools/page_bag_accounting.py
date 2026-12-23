"""Exact retained-page inventory expectations for unordered near-word pairs."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb

from tools.pair_class_accounting import MODELS, VIEWS
from tools.pair_class_accounting import pair_counts
from tools.E2230_verify import indexed_counts
from tools.E2211 import estimate


def measure(records, texts, audit=False, budget=lambda:None):
    assert len(records) == len(texts)
    actual = pair_counts(texts,set(),audit)
    page_words = defaultdict(lambda:defaultdict(list))
    page_slots = defaultdict(Counter)
    page_maximum = defaultdict(Counter)
    for record,text in zip(records,texts,strict=True):
        words = text.split(" ")
        assert [len(w) for w in words] == [len(w) for w in record["text"].split(" ")]
        sizes = Counter(map(len,words))
        page = record["page"]
        for word in words:
            page_words[page][len(word)].append(word)
        for width,count in sizes.items():
            page_slots[page][width] += comb(count,2)
            page_maximum[page][width] = max(page_maximum[page][width],count)
    pages = {}
    expected = Fraction(0)
    counter = (lambda texts:pair_counts(texts,set(),True)) if audit else (lambda texts:indexed_counts(texts,set()))
    for page,bins in sorted(page_words.items()):
        graph = counter([" ".join(words) for width,words in sorted(bins.items())])
        widths = {}
        subtotal = Fraction(0)
        for width,words in sorted(bins.items()):
            count = len(words)
            all_pairs = comb(count,2)
            graph_pairs,near = graph["cells"].get(str(width)+"_2",[0,0])
            assert graph_pairs == all_pairs
            slots = page_slots[page][width]
            assert 0 <= slots <= all_pairs and 0 <= near <= all_pairs
            value = Fraction(slots*near,all_pairs) if all_pairs else Fraction(0)
            assert all_pairs or slots == 0
            subtotal += value
            widths[str(width)] = dict(words=count,inventory_pairs=all_pairs,inventory_near=near,
                record_slot_pairs=slots,expectation=str(value),
                cross_record_words=count > page_maximum[page][width],
                nontrivial=bool(slots and count > page_maximum[page][width] and 0 < near < all_pairs))
        pages[page] = dict(widths=widths,expectation=str(subtotal))
        expected += subtotal
        budget()
    assert sum(v["record_slot_pairs"] for page in pages.values() for v in page["widths"].values()) == actual["same_width_pairs"]
    assert 0 <= expected <= actual["same_width_pairs"] <= actual["all_pairs"]
    return dict(records=actual["records"],words=actual["words"],pairs=actual["all_pairs"],
                near=actual["near_pairs"],expected=str(expected),pages=pages,
                nontrivial_page_width_cells=sum(v["nontrivial"] for page in pages.values() for v in page["widths"].values()))


def components(actual, cohorts):
    assert len(cohorts) == 19
    p = actual["pairs"]
    assert p > 0 and all(row["pairs"] == p for row in cohorts)
    observed = Fraction(actual["near"],p)
    bag_actual = Fraction(actual["expected"])/p
    generated = sum((Fraction(row["near"],p) for row in cohorts),Fraction(0))/19
    bag_generated = sum((Fraction(row["expected"])/p for row in cohorts),Fraction(0))/19
    inventory = bag_actual-bag_generated
    association = (observed-bag_actual)-(generated-bag_generated)
    gap = observed-generated
    dominance = inventory-association
    assert inventory+association == gap
    values = dict(observed=observed,generated=generated,bag_actual=bag_actual,bag_generated=bag_generated,
                  inventory=inventory,association=association,gap=gap,dominance=dominance,
                  actual_association=observed-bag_actual,generated_association=generated-bag_generated)
    return dict(exact={key:str(value) for key,value in values.items()},
                values={key:float(value) for key,value in values.items()})


def infer(book, model, seed, audit=False):
    support = dict(groups=len(book),records=sum(row["actual"]["records"] for row in book.values()),
                   observed_near_pairs=sum(row["actual"]["near"] for row in book.values()),
                   nontrivial_groups=sum(row["actual"]["nontrivial_page_width_cells"] > 0 for row in book.values()))
    support["passes"] = support["groups"] >= 20 and support["records"] >= 200 and support["observed_near_pairs"] >= 50
    if not support["passes"]:
        return dict(status="UNASSESSABLE",support=support)
    groups = {group:components(row["actual"],row["generation"][model]) for group,row in book.items()}
    tests = {key:estimate({group:row["values"][key] for group,row in groups.items()},seed,.002,audit)
             for key in ("dominance","inventory","association","gap")}
    return dict(status=tests["dominance"]["status"],support=support,groups=groups,tests=tests,
                component_signs=dict(inventory=tests["inventory"]["status"],association=tests["association"]["status"]))


def verdict(views):
    states = [view["assessment"]["HURDLE_FRESH"]["status"] for view in views.values()]
    if len(states) != 2 or "UNASSESSABLE" in states:
        return "UNASSESSABLE_PAGE_INVENTORY"
    if all(state == "POSITIVE" for state in states):
        return "PAGE_INVENTORY_COMPONENT_LARGER"
    if all(state == "NEGATIVE" for state in states):
        return "RECORD_ASSOCIATION_COMPONENT_LARGER"
    if all(state == "EQUIVALENT" for state in states):
        return "DOMINANCE_WITHIN_PRACTICAL_BAND"
    return "OPEN_OR_MIXED_PAGE_INVENTORY"
