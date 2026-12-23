from collections import Counter
from itertools import permutations

from tools.f58_echo_opportunity import near_perfect_count, null_histogram


def brute_distribution(groups, ending):
    left = tuple(k for k, n in enumerate(groups) for _ in range(n))
    expected = Counter()
    for sequence in set(permutations(ending)):
        first = {}
        hits = 0
        for key, value in zip(left, sequence, strict=True):
            if key in first:
                hits += first[key] == value
            else:
                first[key] = value
        expected[hits] += 1
    return expected


def test_null_weights_are_physical_orderings():
    for groups in ((1, 2, 3), (3, 2, 1), (2, 2, 2), (1,) * 6):
        for sequence in ("aaaabb", "aaabbc", "aabbcc"):
            ends = tuple(Counter(sequence).values())
            hist = brute_distribution(groups, sequence)
            assert null_histogram(groups, ends) == hist
            held = len(sequence) - len(groups)
            for misses in (0,1):
                assert near_perfect_count(groups, ends, misses) == sum(
                    weight for hits,weight in hist.items() if held - hits <= misses)
