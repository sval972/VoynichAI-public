from fractions import Fraction
from itertools import permutations
from collections import Counter
from src.statistics import invariant_hidden_pairs as s,hidden_word_context as h


def test_uniform_disjoint_pair_inclusion_with_odd_and_even_cells():
    for k in (3,4,5,6):
        counts=Counter()
        orders=list(permutations(range(k)))
        for order in orders:
            for a,b in zip(order[::2],order[1::2]):
                counts[tuple(sorted((a,b)))]+=1
        assert set(Fraction(n,len(orders)) for n in counts.values())=={Fraction(1,k if k%2 else k-1)}


def test_full_pair_tables_unchanged_by_character_bijection():
    w=["wide"+c+"z" for c in "abcdefg"]
    groups={(str(g),side):[["ax"*(i%3+1),word,"ba"*(i%4+1)] for i,word in enumerate(w)] for side in "rv" for g in range(6)}
    translate=str.maketrans("abcdefghijklmnopqrstuvwxyz","zyxwvutsrqponmlkjihgfedcba")
    cipher={k:[[t.translate(translate) for t in r] for r in rows] for k,rows in groups.items()}
    a=s.face(groups["0","r"],h.Fit(groups,"0"),True)
    b=s.face(cipher["0","r"],h.Fit(cipher,"0"),True)
    assert a==b and a["tables"]


def dataset(fractions,accuracies):
    rows=[[ [2,2,1,1,i,4,1], [n,round(2*n*acc),0.,0.,round(2*n*acc)] ] for i,(n,acc) in enumerate(zip(fractions,accuracies)) if n]
    return {str(i):[{"tables":rows}] for i in range(20)}


def test_support_and_removal_of_opportunity_confound():
    easy=lambda n,m:dataset([n,m],[.5,1])
    v=s.compare(easy(16,4),easy(4,16),False,19)
    assert v["status"]=="WITHIN_FIVE_POINTS" and v["raw_accuracy"][1]-v["raw_accuracy"][0]>.29
    assert s.compare(easy(16,4),dataset([16,4],[1,1]),True,19)["status"]=="READABLE_ADVANTAGE"
    assert s.compare(easy(20,0),easy(0,20),True,19)["status"]=="INSUFFICIENT_SUPPORT"
