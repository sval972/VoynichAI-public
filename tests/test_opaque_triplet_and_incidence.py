from collections import Counter
from itertools import combinations
from math import sqrt
import random
import re
import pytest

from tools.f1r_independent_charters import evaluate_forms
from tools.opaque_triplet_controls import events, select
from tools.partial_column_incidence import KEYS, LETTERS


def slow_select(pages):
    counts = Counter(x for page in pages for line in page for word in line for x in word)
    candidates = []
    for triple in combinations(sorted(x for x in counts if counts[x]>=4),3):
        steps = []
        for page in pages:
            for line in page:
                previous = None
                for j, word in enumerate(line):
                    if not word:
                        previous = None
                    for value in word:
                        if value in triple:
                            if previous and previous[0] != j:
                                steps.append((previous[1],value))
                            previous = (j,value)
        if len(steps) < 18:
            continue
        for order in (triple,(triple[0],triple[2],triple[1])):
            successors = dict(zip(order,order[1:]+order[:1]))
            hits = sum(successors[a]==b for a,b in steps)
            n = len(steps)
            p = hits/n
            z = 1.645
            score = (p + z*z/(2*n) - z*sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
            candidates.append((score,order))
    candidates.sort(reverse=True)
    if candidates and (len(candidates)==1 or candidates[0][0]-candidates[1][0]>1e-12):
        return candidates[0][1]


def test_opaque_selection_against_direct_event_counts():
    rng = random.Random(71)
    for _ in range(25):
        page = [[[rng.randrange(6) for _ in range(rng.randrange(4))] for _ in range(24)]
                for _ in range(6)]
        assert select([page]) == slow_select([page])


def test_state_updates_within_words_and_stops_at_gaps():
    page = [[[1,2],[3],[3],[],[2],[1]],[[3]]]
    assert [(a,b) for a,b,*_ in events(page,(1,2,3))] == [(2,3),(3,3),(2,1)]
    assert select([page]) is None


def test_substring_incidence_includes_collisions_unknowns_and_ties():
    floors = dict.fromkeys(LETTERS,0)
    floors.update(g=1,f=1)
    # Left f renders in, so the g sequence n is possible in both known slots.
    result = evaluate_forms(["f","g","?"],floors)["columns"]["left"]
    assert result["possible"]["g"] == 3 and result["possible"]["f"] == 2
    assert result["conservative"] == ["f"]
    floors.update(i=1)
    right = evaluate_forms(["a"],floors)["columns"]["right"]
    assert "i" in right["canonical"] and "i" not in right["conservative"]


def test_counts_match_independent_string_membership():
    import json
    from tools.f1r_independent_charters import OUT, SOURCE, read_charters
    if len(list(SOURCE.glob("*.conllu"))) != 3:
        pytest.skip("Local LLCT release required for the historical replay")
    stored = json.loads((OUT/"llct.json").read_bytes())["documents"]
    data = read_charters()
    for name, forms in data.items():
        for side,key in KEYS.items():
            seq = [(None if not re.fullmatch("[a-z]+",w) else
                    "".join(key.get(c,"|") for c in w)) for w in forms]
            counts = {l:sum(w is None or sign in w for w in seq) for l,sign in key.items()}
            assert counts == stored[name]["columns"][side]["possible"]
