from itertools import product
from src.statistics.inverse_recording_units import decode_options


def test_identity_and_cut_pattern_are_different_questions():
    assert decode_options(('ab',),{'A':('a',),'B':('b',),'C':('a',)},2)==(2,2,1)
    assert decode_options(('ab',),{'A':('a',),'B':('b',),'C':('ab',)},1)==(2,1,2)
    assert decode_options(('ab',),{'A':('a',),'B':('b',),'C':('',)},2)==(2,1,1)


def test_two_tapes_can_resolve_each_alone_and_one_sided_silence():
    code = {'A':('a','c'),'B':('a','d'),'C':('b','c'),'S':('','z')}
    assert decode_options(('a','c'),code,1)==(1,1,1)
    assert decode_options(('a','zc'),code,2,True)==(1,1,1)
    assert decode_options(('a','e'),code,1)==(0,0,0)


def test_exact_size_against_full_enumeration_including_doubly_silent():
    code = {'a':('',''), 'b':('x','y'), 'c':('xy',''), 'd':('','y')}
    for k in range(4):
        outcomes={}
        for path in product(code,repeat=k):
            target=tuple(''.join(code[c][j] for c in path) for j in range(2))
            outcomes[target]=outcomes.get(target,0)+1
        for target,n in outcomes.items():
            assert decode_options(target,code,k)[1]==min(n,2)
            assert decode_options(target,code,k,True)==decode_options(target,code,k)
