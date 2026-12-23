from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations,product
import numpy as np
from src.statistics import phrase_edge_rewiring as study


def test_frechet_floor_and_conditional_expectation_exhaustively():
    edges=[("x","a"),("x","b"),("y","a"),("","a")]
    t=study.tables({("g",1,"p"):edges})["g"]
    for triple,(_,floor,mean,upper) in t.items():
        a,b,c=triple
        counts=[sum(i==a and j==c for (i,_),j in zip(edges,perm)) for perm in permutations([y for _,y in edges])]
        assert (min(counts),Fraction(sum(counts),len(counts)),max(counts))==(floor,mean,upper)


def test_stub_pairing_builds_actual_lines_with_identical_first_order_margins():
    lines=[list("alph"),list("blph"),list("cppz"),list("lpz")]
    addresses=defaultdict(list)
    for i,line in enumerate(lines):
        for j,w in enumerate(line[:-1]):
            addresses[len(line)-1-j,w].append((i,j))
    next_slot={}
    rng=np.random.default_rng(83)
    expected=Counter()
    for slots in addresses.values():
        for (i,j),n in zip(slots,rng.permutation(len(slots))):
            a,b=slots[n]
            next_slot[i,j]=(a,b+1)
            if j:
                expected[tuple([lines[i][j-1],lines[i][j],lines[a][b+1]])]+=1
    rebuilt=[]
    for i,line in enumerate(lines):
        node=(i,0)
        words=[]
        while True:
            a,b=node
            words.append(lines[a][b])
            if node not in next_slot: break
            node=next_slot[node]
        rebuilt.append(words)
    got=Counter(tuple(line[j:j+3]) for line in rebuilt for j in range(len(line)-2))
    def edges(ls):
        return Counter((len(ws)-1-j,ws[j],ws[j+1]) for ws in ls for j in range(len(ws)-1))
    assert got==expected and edges(lines)==edges(rebuilt)
    assert [(w[0],len(w)) for w in lines]==[(w[0],len(w)) for w in rebuilt]


def test_joint_draws_match_two_implementations():
    rows={(str(g),"p",str(i)):["a"+str(i%3),"p","z"+str(i%3)] for g in range(4) for i in range(12)}
    a,x=study.evaluate(rows,73,False,draws=41)
    b,y=study.evaluate(rows,73,True,draws=41)
    assert a==b and x==y and a["observed"]>a["expected_decimal"]
