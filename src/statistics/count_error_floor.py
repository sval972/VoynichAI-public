"""Exact empirical count error using a fixed information partition."""

from collections import Counter, defaultdict
from fractions import Fraction


COUNTS = (1, 2)
LAWS = ('COUNT', 'LENGTH', 'SPELL')


def count_weights(rows):
    strata = Counter((row['count'], row['identity']['group']) for row in rows)
    group_counts = Counter(count for count, _ in strata)
    if set(group_counts) != set(COUNTS):
        raise ValueError('Both observed count strata are required')
    return {key: Fraction(1, 2 * group_counts[key[0]] * n) for key, n in strata.items()}


def decision_loss(row, law):
    forecast = row['forecasts'][law]
    return Fraction(1, 2) if forecast['count_tie'] else Fraction(not forecast['count_correct'])


def partition(rows, with_fold, audit=False):
    weights = count_weights(rows)
    cells = defaultdict(list)
    for row in rows:
        key = (tuple(row['anchors']), row['stream_sha256'])
        if with_fold:
            key = (row['fold'], *key)
        cells[key].append(row)

    pooled_minimum = 0
    balanced_minimum = Fraction()
    witnesses = []
    errors = {law: dict(mixed=Fraction(), pure=Fraction()) for law in LAWS}
    for key, members in sorted(cells.items()):
        observed = Counter(row['count'] for row in members)
        group_sets = {count: set() for count in COUNTS}
        masses = dict.fromkeys(COUNTS, Fraction())
        if audit:
            multiplicities = Counter((r['count'], r['identity']['group']) for r in members)
            for (count, group), n in sorted(multiplicities.items()):
                group_sets[count].add(group)
                masses[count] += n * weights[count, group]
        else:
            for row in members:
                count, group = row['count'], row['identity']['group']
                group_sets[count].add(group)
                masses[count] += weights[count, group]

        if audit:
            pooled_minimum += len(members) - max(observed.values())
            balanced_minimum += sum(masses.values()) - max(masses.values())
        else:
            pooled_minimum += min(observed[k] for k in COUNTS)
            balanced_minimum += min(masses.values())
        kind = 'mixed' if len(observed) == 2 else 'pure'
        if kind == 'mixed':
            witnesses.append(dict(key=key, across_groups=len(set.union(*group_sets.values())) > 1,
                                  masses={str(k): str(v) for k, v in masses.items()},
                                  members=[dict(identity=r['identity'], count=r['count'], words=r['words'])
                                           for r in members]))
        for row in members:
            weight = weights[row['count'], row['identity']['group']]
            for law in LAWS:
                errors[law][kind] += weight * decision_loss(row, law)

    scores = {}
    for law, parts in errors.items():
        total = sum(parts.values())
        assert total >= balanced_minimum
        scores[law] = {k: str(v) for k, v in parts.items()} | dict(
            total=str(total), above_floor=str(total - balanced_minimum))
    return dict(cells=len(cells), mixed_cells=len(witnesses),
                cross_group_cells=sum(w['across_groups'] for w in witnesses),
                pooled_minimum_errors=pooled_minimum,
                pooled_floor=str(Fraction(pooled_minimum, len(rows))),
                balanced_floor=str(balanced_minimum), scores=scores, mixed_witnesses=witnesses)
