from itertools import product
from collections import Counter
from tools.workshop_section_opportunity import switches, after_omissions, common_run
from tools.workshop_section_pilot import shuffle_lines


def test_minimum_switches_against_complete_state_enumeration():
    for masks in product(range(4),repeat=5):
        opts = [[v for v in (1,2) if not mask or mask & v] for mask in masks]
        optimum = min(sum(a!=b for a,b in zip(sequence,sequence[1:])) for sequence in product(*opts))
        assert switches(masks)==optimum
    assert after_omissions([1,2,1,2])==1
    assert after_omissions([1,2,1])==0


def test_length_matched_line_shuffle_preserves_the_book():
    book=[("first",)*4, ("two",)*5, ("three",)*5, ("four",)*4, ("five",)*4]
    rival=shuffle_lines(book,7)
    assert Counter(rival)==Counter(book)
    assert list(map(len,rival))==list(map(len,book))


def test_partial_agreement_keeps_the_earliest_contiguous_span():
    a={"segments":["a","b","x","c","d"],"boundaries":["certain"]*4}
    b={"segments":["a","b","?","c","d"],"boundaries":["certain"]*4}
    assert common_run(a,b)==["a","b"]
    b["boundaries"][0]="uncertain"
    assert common_run(a,b)==["c","d"]
    assert common_run(a,{"segments":["a"],"boundaries":[]})==[]
