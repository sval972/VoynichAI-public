"""Bind revised novelty to the instrument's full omission-group universe."""
from hashlib import sha256
from statistics import mean

from tools.phase1_b3_books import canonical, count, measure, observation, render, seed_for


def profiles(book, witness):
    measured = measure(book, witness)
    rows, openings = observation(book, witness)
    counters = count(rows)
    units = measured["group_sums"]
    assert set(units) == {r["group"] for r in [*rows, *openings]}
    rates = {}
    for group, sums in units.items():
        gain, events = sums[14]
        if group in counters:
            c = counters[group]
            assert events == c["novel_junctions"] and (events or gain == 0)
            rates[group] = gain / c["words"]
        else:
            assert (gain, events) == (0, 0)
    blocks = {g:seed_for("uncertainty", g) % 4 for g in units}
    revised = []
    for i, view in enumerate(measured["omissions"]):
        retained = [g for g in units if blocks[g] != i]
        revised.append({**view, 14:mean(rates[g] for g in retained if g in rates)})
    assert len(revised) == 4
    shared = {k:measured[k] for k in ("lines","groups","openings","predictive_support")}
    both = dict(original=dict(**shared, statistics=measured["statistics"], omissions=measured["omissions"]),
                joint=dict(**shared, statistics={**measured["statistics"],14:mean(rates.values())}, omissions=revised))
    return both, dict(blocks=blocks, opening_only=sorted(units.keys()-rates.keys()))


def calculate(family, setting, seed, stocks, folder):
    book, details = render(family,setting,seed,stocks,folder,False)
    measured, groups = {}, {}
    for w in ("IT","ZL"):
        measured[w], groups[w] = profiles(book,w)
    return dict(book=sha256(canonical([[p,i,ws] for (p,i),ws in book.items()])).hexdigest(),
                details=details, profiles=measured, groups=groups)
