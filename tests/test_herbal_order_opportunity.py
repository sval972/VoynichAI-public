from collections import Counter
from itertools import permutations
from tools.herbal_order_opportunity import random_pairings
from tools.herbal_initial_opportunity import first_word


def test_all_small_labeled_pairings_independently():
    def match(seq):
        if not seq:
            yield []
        else:
            for i in range(1, len(seq)):
                for tail in match(seq[1:i]+seq[i+1:]):
                    yield [seq[:1]+seq[i:i+1]]+tail

    sample = (0,0,0,1,1,2,2,2)
    result = Counter()
    for pairs in match(sample):
        best = 0
        for order in permutations((0,1,2)):
            allowed = set(zip(order, order[1:]))
            seen = set()
            keep = 0
            for a,b in pairs:
                if a==b:
                    keep += 1
                    continue
                edge = (a,b) if (a,b) in allowed else (b,a)
                if edge in allowed and edge not in seen:
                    keep += 1
                    seen.add(edge)
            best = max(best, keep)
        result[len(pairs)-best] += 1
    assert result == random_pairings([3,2,3])


def test_uncertain_first_word_is_missing_without_advancing():
    metadata = dict(paragraph_start=True, invalid_locus=False, flags=[])
    assert first_word(dict(metadata, segments=["?a","abcd"])) is None
    assert first_word(dict(metadata, segments=["abc","?"])) == "abc"
