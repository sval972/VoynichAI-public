from itertools import product

from src.statistics import alternating_line_shapes as study


def pair(word):
    return study.shape(word), study.shape(word[::-1])


def test_relabel_and_reverse_symmetry():
    for units in product("abc", repeat=5):
        assert study.shape(units) == study.shape(units, True)
        assert pair(units) == pair(tuple({"a":8,"b":6,"c":1}[x] for x in units))
    assert pair("abac") == pair("caba")[::-1]
    assert pair("abca")[0] == pair("abca")[1]


def test_planted_alternation_and_stationary_and_mixed():
    vocab = ["aab", "aabc", "aabcd", "aaaabc", "aabac"]
    for model in ("SAME", "REVERSED", "OPEN"):
        rows = {}
        for g in range(12):
            for k in range(1, 8):
                words = [pair(w[::-1] if model == "REVERSED" and k % 2 else w) for w in vocab]
                if model == "OPEN":
                    words += [p[::-1] for p in words]
                rows[str(g), "p", k] = words
        for gap in (1, 2):
            fast = study.inventory(rows, gap, False)
            assert fast == study.inventory(rows, gap, True)
            assert study.summarize(*fast)["status"] == (model if gap == 1 or model == "OPEN" else "SAME")


def test_no_bridging_or_cross_page_and_no_evidence():
    rows = {("g", "p", 1):[pair("aab")], ("g", "p", 3):[pair("aab")], ("g", "q", 2):[pair("aab")]}
    assert study.summarize(*study.inventory(rows, 1, False))["collisions"] == 0
    assert study.summarize(*study.inventory(rows, 2, False))["same"] == 1


def test_projection_uses_interior_and_applies_mask():
    split = {"f111":{"split":"train", "pages":["f111r"]}}
    keys = ["f111r.10", "f111r.14"]
    ledger = [dict(group="f111", key=["f111r", k], disposition="ACCEPT", words=["AAB","ABC"]) for k in keys]
    frames = [dict(page="f111r", group="f111", locus=k, text="chcho abc") for k in keys]
    profile = dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE", protected_access=False,
                   views={v:dict(frames=frames) for v in ("ZL_EVA","IT_EVA")})
    for audit in (True, False):
        books = study.records(ledger, profile, split, audit)
        assert len(books)==3
        for lines, counts in books.values():
            assert list(lines.values()) == [[pair("aab")]]
            assert counts["offered"] == counts["asymmetric"] == 1
