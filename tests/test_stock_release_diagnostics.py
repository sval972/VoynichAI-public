"""Synthetic-only diagnostics proposed in the r02 release, outside the frozen runner."""
from collections import Counter
import gzip
import json

from tools.stock_r02_proof import classify, tighten
from tools.stock_r02_run import encode, safe
from tools.three_stock_bounds import fit, units


def panels_for(agreed, witness, *, identical_units=False):
    panels = {}
    for name, raw in (("agreed", agreed), ("IT", witness), ("ZL", witness)):
        panels[name + "_raw"] = raw
        panels[name + "_compound"] = (raw.copy() if identical_units else
                                      Counter({units(w, True): n for w, n in raw.items()}))
    return panels


def proof(panel, counts, c):
    return json.loads(gzip.decompress(encode(c, panel, counts, False)))


def test_upper_transfer_cannot_cross_back_into_compound():
    raw = Counter(["ch", "ckh", "cth", "sh"])
    panels = panels_for(raw, raw)
    proofs = {name: proof(name, c, fit(c)) for name, c in panels.items()}
    chosen = {"ch": ["c", "", "h"], "ckh": ["c", "k", "h"],
              "cth": ["c", "", "th"], "sh": ["s", "", "h"]}
    c = safe(raw)
    c.update(upper=2, stocks=[["c", "s"], ["", "k"], ["h", "th"]],
             cuts=[chosen[w] for w in c["words"]])
    proofs["agreed_raw"] = proof("agreed_raw", raw, c)
    closed = tighten(proofs, panels)
    assert closed["agreed_raw"]["0"]["closed"] == [2, 2]
    assert closed["agreed_compound"]["0"]["closed"] == [2, 3]


def test_lower_strength_crosses_into_compound_only():
    raw = Counter([*"abcdefg", "ckh"])
    panels = panels_for(raw, raw)
    proofs = {name: proof(name, c, safe(c) if name.endswith("compound") else fit(c))
              for name, c in panels.items()}
    lower = proofs["agreed_raw"]["lower"]["0"]
    assert lower >= 3
    row = tighten(proofs, panels)["agreed_compound"]["0"]
    assert row["closed"] == [lower, 8] and row["lower_source"][0] == "agreed_raw"


def test_extra_absolute_drop_forbids_stronger_source():
    raw = Counter(chr(0xe000+i) for i in range(50))
    panels = panels_for(raw, raw + Counter([chr(0xe100)]), identical_units=True)
    proofs = {name: proof(name, c, fit(c) if name.startswith("agreed") else safe(c))
              for name, c in panels.items()}
    strong = proofs["agreed_raw"]["lower"]["1"]
    assert strong > 4
    closed = tighten(proofs, panels)
    for name in ("IT_raw", "IT_compound", "ZL_raw", "ZL_compound"):
        assert closed[name]["2"]["closed"][0] == 4
        assert closed[name]["2"]["lower_source"][0].split("_")[0] == name.split("_")[0]
        assert closed[name]["1"]["closed"][0] == strong
        assert closed[name]["1"]["lower_source"] == ["agreed_raw", 1]


def test_feasible_at_exact_illustrated_width():
    raw = Counter(chr(0xe000+i) for i in range(129))
    c = proof("toy", raw, fit(raw))
    assert c["upper"] == 44 and classify(c["lower"]["0"], c["upper"]) == "sufficient capacity"
