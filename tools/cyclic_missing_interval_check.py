"""Exhaustive external toy calculation. This module reads no corpus or study output."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json


def signed_projection_ok(sequence, ring):
    projection = [ring.index(x) for x in sequence if x in ring]
    return all((j - i) % len(ring) == 1 for i, j in zip(projection, projection[1:]))


def rings_on(alphabet):
    """Canonical partitions with free signs; enumerate full cyclic orders too."""
    if not alphabet:
        yield ()
        return
    first, *rest = alphabet
    yield from rings_on(rest)  # first is free
    for size in range(1, len(rest) + 1):
        for partners in combinations(rest, size):
            others = [x for x in rest if x not in partners]
            for ordering in permutations(partners):
                for family in rings_on(others):
                    yield ((first, *ordering), *family)


def splits_at_missing(sequence, missing, deleted):
    spans = [[]]
    for i, x in enumerate(sequence):
        if i in missing:
            spans.append([])
        elif i not in deleted:
            spans[-1].append(x)
    return spans


def check():
    budgets = tuple(Fraction(1, d) for d in (100, 20, 10, 2, 1))
    counts = Counter()
    keys = tuple(rings_on("abcd"))  # d never printed; a-c may be hidden on a given mask
    for length in range(1, 5):
        offsets = range(length)
        masks = [frozenset(i for i in offsets if bits & (1 << i)) for bits in range(1 << length)]
        for source in product("abc", repeat=length):
            for key in keys:
                assigned = {i for i in offsets if any(source[i] in ring for ring in key)}
                for deleted in masks:
                    if not deleted <= assigned:
                        continue
                    full = [x for i, x in enumerate(source) if i not in deleted]
                    if not all(signed_projection_ok(full, ring) for ring in key):
                        continue
                    retained = assigned - deleted
                    if len(retained) * 2 < length:
                        continue
                    for missing in masks:
                        n, u = length - len(missing), len(missing)
                        spans = splits_at_missing(source, missing, deleted)
                        assert all(signed_projection_ok(span, ring) for span in spans for ring in key)
                        assert len(retained - missing) >= max(0, (n + u + 1) // 2 - u)
                        counts["full_solution_mask_checks"] += 1
                        if any("d" in ring for ring in key):
                            counts["checks_including_never_printed_partner"] += 1
                        for b in budgets:
                            allowed = b.numerator * (n + u) // b.denominator
                            if len(deleted) <= allowed:
                                counts["budget_checks_" + str(b)] += 1
                                assert len(deleted - missing) <= allowed
    # Same ring, an invisible partner in the observed view, nonzero phases independent.
    assert signed_projection_ok("aba", "ab") and not signed_projection_ok("aa", "ab")
    assert all(signed_projection_ok(s, "ab") for s in splits_at_missing("aba", {1}, set()))
    # The converse fails for the actual missing sign: two fresh phases allow a|a,
    # but inserting a free c between them does not realize this particular ring.
    assert not signed_projection_ok("aca", "ab")
    return dict(counts)


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
