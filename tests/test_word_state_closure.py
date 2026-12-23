from itertools import product
from src.statistics import word_state_closure as study


def test_component_equality_is_exact_for_arbitrary_word_driven_machine():
    edges={(0,1),(0,2),(1,0),(3,2),(3,4)}
    for audit in (False,True):
        labels=study.components(edges,audit)
        legal=[h for h in product(range(2),repeat=5) if all(len({h[v] for u,v in edges if u==w})<=1 for w in range(5))]
        for u in range(5):
            for v in range(u+1,5):
                assert study.equal(labels,(u,v))==all(h[u]==h[v] for h in legal)


def test_three_disjoint_donors_and_unseen_directed_pair():
    bank={g:({0,1,2},{(0,1),(0,2)}) for g in range(6)}
    qs={"q":{(1,2):7,(3,4):1}}
    for audit in (True,False):
        rows,proof=study.bank_test(bank,qs,12,audit)
        assert rows["q"]=={"ALL":[8,7,7],"UNSEEN_PAIR":[7,7,7]}
        assert len(set().union(*map(set,proof["partitions"][0])))==6
    for g in range(4): bank[g]=({0,1},{(0,1)})
    assert study.bank_test(bank,qs,12,True)[0]["q"]["ALL"]==[8,7,0]


def test_consensus_excludes_single_witness_equal_pair():
    rows=[(("g","p","l"),[["a","a","z"],["b","c","d"]])]
    lines,vocab=study.project(rows)
    assert len(vocab)==3 and len(lines[0][-1])==1
