"""Score one registered sequence and enumerate the complete within-paragraph reference."""
from itertools import product

from tools.f49_tally import WITNESSES, models
from tools.f49_phase_hull import hull_periods


def rotations():
    for offsets in product(range(13), range(4), range(3)):
        order = []
        for start, size, offset in zip((0, 13, 17), (13, 4, 3), offsets):
            order.extend(start + (i + offset) % size for i in range(size))
        yield order


def shared(it, zl):
    return {m: mapping for m, mapping in it.items() if zl.get(m) == mapping}


def score(labels, bands):
    if len(labels) != 21 or len(set(labels) - {None}) != 8:
        raise ValueError("Changed mark series")
    maxima, exact, possible = {}, {}, {}
    for witness in WITNESSES:
        steps = bands[witness]
        if len(steps) != 20 or any(lo < 1 or hi < lo for lo, hi in steps):
            raise ValueError("Invalid word-count bands")
        maxima[witness] = [hi for lo, hi in steps]
        exact[witness] = models(labels, maxima[witness])
        union = set()
        for layout in product(*(range(lo, hi + 1) for lo, hi in steps)):
            union.update(models(labels, layout))
        possible[witness] = sorted(union)
    agreed = shared(exact["IT"], exact["ZL"])
    hits = 0
    for order in rotations():
        fits = [models(labels, [maxima[w][i] for i in order]) for w in WITNESSES]
        hits += bool(shared(*fits))
    compatible = sorted(set(possible["IT"]) & set(possible["ZL"]))
    envelope = [(min(a,c), max(b,d)) for (a,b),(c,d) in zip(bands["IT"],bands["ZL"])]
    hull = hull_periods(labels,envelope)
    if not hull:
        verdict = "clear_failure"
    elif agreed and hits <= 7:
        verdict = "support"
    else:
        verdict = "inconclusive"
    return dict(verdict=verdict, possible=possible, common_possible=compatible, hull_possible=hull,
                maximal=exact, shared_maximal=agreed, rotation_hits=hits, rotations=156)
