"""Check exact expected order matches against labeled rearrangements."""

from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from random import Random

from src.statistics import crossline_pair_orientation as model, ordinal_repeat_agreement as shuffle


def layouts(words,shape):
    positions = list(shuffle.slots(words,shape).values())
    choices = [list(permutations(words[i] for i in cell)) for cell in positions]
    for allocation in product(*choices):
        row = list(words)
        for indexes,values in zip(positions,allocation,strict=True):
            for i,w in zip(indexes,values,strict=True):
                row[i] = w
        yield row


def qualify():
    shape = [(1,1,0),(2,2,0),(2,2,0),(2,2,0),(2,1,0),(2,2,1),(1,1,0)]
    words = [[0,1,2,1,4,3,6],[6,3,2,5,1,6],[0,4,4,6],[0,1]]
    individual, pair_cases = 0,0
    outcomes = []
    expected = []
    for row in words:
        options = [model.observed_pairs(x) for x in layouts(row,shape)]
        totals = Counter()
        for opt in options:
            totals.update(opt)
        truth = {pair:F(count,len(options)) for pair,count in totals.items()}
        assert truth==model.exact_pairs(row,shape)==model.exact_pairs(row,shape,True)
        individual += len(options)
        outcomes.append(options)
        expected.append(truth)
    truth = [F(),F()]
    for i,choices in enumerate(outcomes):
        for other in outcomes[i+1:]:
            for a,b in product(choices,other):
                same,reverse = model.compare_lines(a,b)
                truth[0] += F(same,len(choices)*len(other))
                truth[1] += F(reverse,len(choices)*len(other))
                pair_cases += 1
    assert truth==model.page_counts(expected)==model.page_counts(expected,True)
    orientation = model.page_counts([model.observed_pairs([0,1,2]),model.observed_pairs([0,1,2])])
    reverse = model.page_counts([model.observed_pairs([0,1,2]),model.observed_pairs([2,1,0])])
    assert orientation==[2,0] and reverse==[0,2]
    found = 0
    for i,row in enumerate(words):
        others = [model.observed_pairs(w) for j,w in enumerate(words) if j!=i]
        other_counts = sum(others,Counter())
        witness = model.swap_witness(row,shape,other_counts)
        assert witness==model.swap_witness(row,shape,other_counts,True)
        if witness:
            a,b,delta = witness
            swap = list(row)
            swap[a],swap[b] = swap[b],swap[a]
            signed = lambda w: model.compare_lines(model.observed_pairs(w),other_counts)
            s,r = signed(row)
            new_s,new_r = signed(swap)
            assert delta==new_s-new_r-s+r and delta!=0
            found += 1
        for seed in range(20):
            p,q = [shuffle.rearrange(row,shape,Random(seed),audit) for audit in (False,True)]
            assert p==q and p[0]==row[0] and p[-1]==row[-1] and Counter(p)==Counter(row)
            assert [shape[w] for w in p]==[shape[w] for w in row]
    assert found>=2
    return dict(status='PASS',source_payload_reads=0,labeled_single_line_allocations=individual,
                cross_line_allocation_pairs=pair_cases,orientation_witnesses=found,
                distinct_word_and_repeat_controls=True,exact_same_and_reverse_expectations=True,
                independent_shuffle_paths=80)
