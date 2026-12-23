"""Supplementary operating checks on the original synthetic plant only."""
from collections import Counter
import json
from random import Random

from tools.f49_tally import OUT, WITNESSES, models
from tools.f49_tally_controls import dump
from tools.f49_phase_hull import hull_periods
from tools.f49_tally_score import score, shared


def permutation_challenge(tags, plant, blocks):
    rng = Random(236502)
    outcomes = Counter()
    for _ in range(64):
        order = []
        for start,stop in blocks:
            part = list(range(start,stop))
            rng.shuffle(part)
            order.extend(part)
        panels = {w:[plant[w][i] for i in order] for w in WITNESSES}
        possible = [set(hull_periods(tags,panels[w])) for w in WITNESSES]
        hull = [(min(a,c),max(b,d)) for (a,b),(c,d) in zip(panels["IT"],panels["ZL"])]
        allowed = hull_periods(tags,hull)
        maxima = [models(tags,[hi for _,hi in panels[w]]) for w in WITNESSES]
        support = bool(shared(*maxima)) and score(tags,panels)["verdict"]=="support"
        old = "clear_failure" if not set.intersection(*possible) else "support" if support else "inconclusive"
        new = "clear_failure" if not allowed else "support" if support else "inconclusive"
        outcomes[f"{old} to {new}"] += 1
    return dict(outcomes)


if __name__ == "__main__":
    fixture = json.loads((OUT/"controls_r02.json").read_bytes())
    result = {name:permutation_challenge(fixture["tags"],fixture["bands"]["positive"],blocks)
              for name,blocks in [("all",[(0,20)]),("physical_portions",[(0,13),(13,17),(17,20)])]}
    dump(OUT/"permutation_rehearsal_r02.json",result)
    print(result)
