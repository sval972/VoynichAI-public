"""Grade the prespecified grouped ink-junction comparison after a verbatim return."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from statistics import mean


def grade_phase(phase, matches, checks):
    """Consume (site, band, cluster, inside, outside) and (expected, observed) rows.

    None denotes a documented unscorable judgment. A pending submission must
    never be converted into these rows. Confidence and grounds are reviewed
    against the protocol before numerical grading.
    """
    if phase not in {"discovery","transfer"}:
        raise ValueError("Unknown phase")
    ids = [r[0] for r in matches]
    if len(ids) != len(set(ids)) or len(checks) != 6:
        raise ValueError("Duplicate site or incomplete check roster")
    if Counter(t for t,_ in checks) != {"J":3,"G":3}:
        raise ValueError("Wrong instrument check allocation")
    if phase == "discovery" and len(matches) != 7:
        raise ValueError("Discovery requires seven registered pairs")
    if phase == "transfer" and not 6 <= len(matches) <= 12:
        raise ValueError("Transfer enrollment outside the frozen support range")
    if phase == "transfer" and len({r[2] for r in matches}) != len(ids):
        raise ValueError("Transfer permits one pair per physical line")
    values = [observed for _,observed in checks] + [v for *_,a,b in matches for v in (a,b)]
    if any(v not in {"J","G",None} for v in values):
        raise ValueError("Unrecognized scored judgment")
    passed_checks = Counter(t for t,v in checks if t == v)
    instrument = sum(passed_checks.values()) >= 5 and min(passed_checks[t] for t in ("J","G")) >= 2
    groups, bands, counts = defaultdict(list), Counter(), Counter()
    for _,band,cluster,inside,outside in matches:
        value = 0
        if None in (inside,outside):
            counts["missing"] += 1
        else:
            value = int(inside=="J") - int(outside=="J")
            counts[{1:"positive",-1:"contrary",0:"tied"}[value]] += 1
        groups[cluster].append(value)
        bands[band] += value
    means = [Fraction(sum(v), len(v)) for v in groups.values()]
    advantage = mean(means)
    ge = sum(sum(s*v for s,v in zip(signs,means,strict=True)) >= sum(means)
             for signs in product((-1,1),repeat=len(means)))
    total = 2**len(means)
    discovery = phase == "discovery"
    supported = len(matches)-counts["missing"]
    passed = (instrument and supported >= (5 if discovery else 6)
              and counts["positive"] >= (4 if discovery else 5) and advantage >= Fraction(1,2)
              and Fraction(ge,total) <= (Fraction(1,8) if discovery else Fraction(1,20)))
    if discovery:
        passed = (passed and sum(v>0 for v in means)>=3
                  and sum(v>0 for v in bands.values())>=2 and min(bands.values())>=0)
    return dict(eligible=len(matches), supported=supported,
                counts={k:counts[k] for k in ("positive","tied","contrary","missing")},
                instrument=instrument, correct_checks=dict(passed_checks), advantage=float(advantage),
                upper_tail_count=ge, permutations=total, passes=passed)
