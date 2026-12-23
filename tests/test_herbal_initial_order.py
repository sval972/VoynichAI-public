from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from tools.herbal_initial_order import best_bound, four_bins, same_tail
from tools.herbal_initial_order import summarize
from tools.herbal_initial_order_audit import check


def test_disjoint_boundaries_exhaustively_against_reordered_reversed_leaves():
    def literal(pairs):
        keep = 0
        for order in permutations(pairs):
            for flip in product((0,1),repeat=len(pairs)):
                stream = []
                for p,f in zip(order,flip):
                    stream.extend(p[::-1] if f else p)
                blocks = [c for i,c in enumerate(stream) if not i or c!=stream[i-1]]
                if len(blocks)==len(set(blocks)):
                    return len(pairs)
        if pairs:
            keep = max(literal(pairs[:i]+pairs[i+1:]) for i in range(len(pairs)))
        return keep
    for pairs in ([("a","b"),("a","c"),("d","a"),("b","a")],
                  [("a","b"),("b","c"),("c","a")],
                  [("a","a"),("a","b"),("c","b"),("c","c")]):
        assert best_bound(pairs)[0] == len(pairs)-literal(pairs)


def test_exact_equal_pair_probability_and_alphabet_coarsening():
    pool = "aaabbc"
    values = Counter(sum(p[i]==p[i+1] for i in (0,2,4)) for p in permutations(pool))
    for k in range(4):
        assert same_tail((3,2,1),k) == Fraction(sum(n for i,n in values.items() if i>=k),720)
    pairs = [("a","b"),("c","c"),("e","d"),("f","f")]
    bins = four_bins(pairs,(2,2,2,2))
    assert len(set(i for pair in bins for i in pair))==4
    assert bins==[p[::-1] for p in four_bins([p[::-1] for p in pairs],(2,2,2,2))]
    # The largest class need not be at the beginning of the historical alphabet.
    signs = "aaabbbccccccdddddeeeee"
    pairs = list(zip(signs[::2], signs[1::2], strict=True))
    bins = four_bins(pairs)
    assert [v for _,v in sorted(Counter(x for pair in bins for x in pair).items())] == [3,3,6,10]


def test_scorers_agree_on_small_three_letter_panels_and_sensitive_corruptions():
    from itertools import combinations_with_replacement
    import pytest
    leaves = list(combinations_with_replacement("abc",2))
    for pairs in combinations_with_replacement(leaves,5):
        result = summarize(pairs)
        check(pairs,result)
    with pytest.raises(ValueError):
        check(pairs,dict(result,removed=1))


def test_smallest_quire_tail_respects_repeated_signs_and_no_overlap():
    from tools.herbal_initial_opportunity import pairing_support
    assert pairing_support(Counter("aabb"), Counter("aabb")) == (Fraction(1,6),3,Fraction(1,6))
    assert pairing_support(Counter("aaaab"), Counter("aaabb")) == (Fraction(2,5),2,Fraction(2,5))
    assert pairing_support(Counter("aa"), Counter("bb")) == (1,1,1)


def test_anonymous_admission_returns_neither_of_the_two_constant_verdicts():
    from tools.herbal_order_admission_screen import can_pairing_change_decision
    flexible = [(Counter("aabb"),Counter("aabb"))]
    assert can_pairing_change_decision(flexible,2)
    assert not can_pairing_change_decision(flexible,3)
    fixed = [(Counter("aaa"),Counter("bbb"))]
    assert not can_pairing_change_decision(fixed,0)
    assert not can_pairing_change_decision(fixed,2)
