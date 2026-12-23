"""Direction of internal sign repetitions across literal line numbers."""
from collections import Counter, defaultdict
from itertools import product
from random import Random
from statistics import mean

from src.statistics.triple_rank_substitutions import MASKED, VIEWS
from tools.E1182 import segment


def shape(units, audit=False):
    if audit:
        return tuple(units.index(x) for x in units)
    first = {}
    return tuple(first.setdefault(x, i) for i, x in enumerate(units))


def records(ledger, profile, split, audit):
    assert profile["source_role"] == "DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE"
    assert profile["protected_access"] is False
    books = {}
    for view in VIEWS:
        source = ((r["group"], *r["key"], r) for r in ledger if r["disposition"] == "ACCEPT") if view == "FG_FSG" else (
            (r["group"], r["page"], r["locus"], r) for r in profile["views"][view]["frames"])
        book = {}
        for group, page, locus, row in source:
            assert split[group]["split"] == "train" and page in split[group]["pages"]
            if group in ("f1", "f116") or (page, locus) == MASKED:
                continue
            index = locus.removeprefix(page + ".")
            if not (index.isascii() and index.isdigit()):
                continue
            key = group, page, int(index)
            assert key not in book
            book[key] = row
        books[view] = book
    common = set.intersection(*(set(b) for b in books.values()))
    result = {}
    for view, book in books.items():
        lines = {}
        counts = Counter(common_lines=len(common), eligible_lines=len(book))
        for key in sorted(common):
            row = book[key]
            tail = row["words"] if view == "FG_FSG" else row["text"].split(" ")
            assert len(tail) >= 2
            vectors = []
            for word in tail[:-1]:
                units = list(word) if view == "FG_FSG" else segment(word, audit)
                counts["offered"] += 1
                if not units:
                    counts["unsegmented"] += 1
                    continue
                direct, reverse = shape(units, audit), shape(units[::-1], audit)
                if direct == reverse:
                    counts["symmetric"] += 1
                    continue
                vectors.append((direct, reverse))
            counts["asymmetric"] += len(vectors)
            lines[key] = vectors
        result[view] = lines, dict(counts)
    return result


def matches(left, right, audit):
    events = Counter()
    if audit:
        for (direct, reverse), (other, _) in product(left, right):
            if other in (direct, reverse):
                events[min(direct, reverse), int(direct != other)] += 1
    else:
        table = Counter(d for d, _ in right)
        for (direct, reverse), count in Counter(left).items():
            orbit = min(direct, reverse)
            for slot, key in enumerate((direct, reverse)):
                if table[key]:
                    events[orbit, slot] += count * table[key]
    return events


def inventory(lines, gap, audit):
    groups = defaultdict(Counter)
    pairs = Counter()
    for (group, page, index), words in sorted(lines.items()):
        neighbor = group, page, index + gap
        if neighbor in lines:
            groups[group].update(matches(words, lines[neighbor], audit))
            pairs[group] += 1
    return groups, pairs


def summarize(groups, pairs):
    orbits = sorted({orbit for events in groups.values() for orbit, _ in events})
    totals = {g: [sum(n for (o, s), n in events.items() if s == k) for k in (0, 1)]
              for g, events in groups.items()}

    def group_scores(removed=None):
        scores = {}
        for g, (same, reverse) in totals.items():
            if removed is not None:
                same -= groups[g][removed, 0]
                reverse -= groups[g][removed, 1]
            if same + reverse:
                scores[g] = (same - reverse) / (same + reverse)
        return scores

    scores = group_scores()
    values = list(scores.values())
    collisions = sum(map(sum, totals.values()))
    info = dict(pairs=sum(pairs.values()), groups=len(scores), collisions=collisions,
                same=sum(x[0] for x in totals.values()), reverse=sum(x[1] for x in totals.values()),
                orbits=len(orbits))
    if len(values) < 2:
        return info | dict(status="UNASSESSABLE")
    point = mean(values)
    omit_group = [(sum(values) - x) / (len(values) - 1) for x in values]
    omit_orbit = [group_scores(o) for o in orbits]
    empty_omission = any(not v for v in omit_orbit)
    orbit_points = [mean(v.values()) for v in omit_orbit if v]
    rng = Random(2348000)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    low, high = draws[49], draws[1949]
    effects = [point, *omit_group, *orbit_points]
    enough = collisions >= 200 and len(scores) >= 12 and len(orbits) >= 4 and not empty_omission
    status = "UNASSESSABLE" if not enough else "SAME" if min(effects) > .10 and low > 0 else (
        "REVERSED" if max(effects) < -.10 and high < 0 else "OPEN")
    return info | dict(point=point, interval=[low, high], group_omissions=[min(omit_group), max(omit_group)],
                       orbit_omissions=[min(orbit_points), max(orbit_points)] if orbit_points else [],
                       min_groups_after_orbit=min(map(len, omit_orbit), default=0), status=status)
