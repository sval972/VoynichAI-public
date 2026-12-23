from collections import Counter
from itertools import product,permutations
from math import fsum
from random import Random
from unittest.mock import patch
from src.statistics import leaf_return_process as s,leaf_word_generation as marks


def test_whole_law_small_and_synchronized_vocabularies():
    words=("a","b","c","d","e")
    with patch.object(s,"mark_prob",lambda base,donor,w:.2):
        freq=[];recent=[]
        for seq in product(words,repeat=3):
            row=s.score(seq,None,None,True)
            freq.append(2**-row["count_bits"]);recent.append(2**(-row["count_bits"]+row["recency_gain_bits"]))
        assert abs(fsum(freq)-1)<1e-12 and abs(fsum(recent)-1)<1e-12
    base=marks.Background(["a","b","aa","ab","ba","bbb","aaa"],"ab")
    donor=marks.Stock(["bb","aa","ab","b"])
    for i in range(8):
        plan=s.innovations(35,base,donor,Random(30+i))
        seqs=[s.realize(plan,recent,Random(i)) for recent in (False,True)]
        assert all(s.labels_and_close(seq)[0]==plan for seq in seqs)


def test_conditional_uniform_choices_and_near_counts():
    start=list("abcdefghij")
    endings=set(permutations("aabc"))
    tally=[]
    costs=[]
    with patch.object(s,"mark_prob",lambda base,donor,w:.05):
        for e in endings:
            seq=start+list(e)
            tally.append(s.labels_and_close(seq)[1])
            costs.append(s.score(seq,None,None,True)["count_bits"])
    assert max(costs)-min(costs)<1e-11
    observed,null=s.conditional(start+list("aabc"),102,5000)
    assert observed==s.labels_and_close(start+list("aabc"))[1]
    assert set(null)==set(tally)
    assert abs(sum(null)/len(null)-sum(tally)/len(tally))<.04


def test_constructive_complement():
    from math import isclose
    from src.statistics.open_mark_complement import Outside,ConditionalMarks
    base=marks.Background(["a","ab","aba","aab","baab","aba","bbb","aa"],"ab")
    donor=marks.Stock(["bb","ab","aaa","abba"])
    forbidden=set(base.counts)|set(donor.counts)
    for extra in (set(),{"aaaa","bbbba","aabb"}):
        o=Outside(base,donor,s.DONOR_WEIGHT,extra)
        used=forbidden|extra
        assert isclose(o.mass+fsum(s.mark_prob(base,donor,w) for w in used),1.,abs_tol=1e-12)
        rng=Random(568);n=9000
        samples=Counter(o.draw(rng) for _ in range(n))
        assert not (samples.keys()&used)
        for w,count in samples.most_common(8):
            assert abs(count/n-s.mark_prob(base,donor,w)/o.mass)<.025
    sampler=ConditionalMarks(base,donor,s.DONOR_WEIGHT,s.mark_prob)
    seen=forbidden-{"abba"}|{"aaaa"}
    rng=Random(75)
    got=Counter(sampler.draw(seen,rng) for _ in range(4000))
    assert not seen&got.keys()
    expected=s.mark_prob(base,donor,"abba")/(1-sum(s.mark_prob(base,donor,w) for w in seen))
    assert abs(got["abba"]/4000-expected)<.025
