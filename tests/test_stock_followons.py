from collections import Counter
from itertools import combinations
from tools.stock_occurrence_bound import direct, grouped_at
from tools.stock_pairing_controls import offers, compare, Readers


def test_charge_bound_matches_exhaustive_token_removal():
    for costs,charges in [([1,3,2],[2,5,5]),([4,1,1,2],[6,0,3,3]),([1],[4])]:
        subsets=[(sum(costs[i] for i in s),sum(charges[i] for i in s))
                 for n in range(len(costs)+1) for s in combinations(range(len(costs)),n)]
        for margin in range(sum(charges)+1):
            k=min(c for c,v in subsets if v>=margin)
            assert direct(costs,charges,margin)==k
            t=grouped_at(costs,charges,k)
            assert t[k]>=margin and (k==0 or t[k-1]<margin)


def test_symmetric_offer_and_equal_information():
    frame={"a":{"fit":True},"b":{"fit":False}}
    def offer(a,b):
        return offers({"a":[("training","abb")],"b":[("X",a),("Y",b)]},frame)[1][0][1]
    orig=offer("paxc","qayd")
    swap=offer("payd","qaxc")
    assert orig[:2]==swap[2:] and orig[2:]==swap[:2]
    assert Counter((i,w[i:i+2]) for w in orig[:2] for i in range(3))==Counter(
        (i,w[i:i+2]) for w in swap[:2] for i in range(3))
    reader=Readers(["paxc","qayd","abxc"])
    for s,t in zip(zip(*(reader.scores(w) for w in orig)),zip(*(reader.scores(w) for w in swap))):
        assert compare(s)+compare(t)==1
