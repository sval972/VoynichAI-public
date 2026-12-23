from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations,permutations,product
from src.statistics import annotated_substitution_surplus as study


def test_exact_permutation_and_every_category():
    def word(w,lemma,features,end=False,pos="NOUN"):
        return (w,lemma,pos,tuple(sorted(features.split("|"))),end)
    a=word("aa","alpha","Case=Nom|Number=Sing")
    b=word("ab","alpha","Case=Acc|Number=Sing")
    c=word("ac","gamma","Case=Nom|Number=Sing")
    d=word("dc","delta","Case=Gen|Number=Sing")
    e=word("ad","alpha","Case=Nom|Number=Sing",True)
    f=word("dc","delta","Case=Gen|Number=Sing",True)
    texts=[[a,b,e],[c,d,f]]
    block=[(str(i),tail,Counter(),True) for i,tail in enumerate(texts)]
    result=study.analyze(block)
    assert result==study.analyze(block,True)
    assert [study.category(a,x) for x in (b,e,c,d)]==[0,1,2,3]
    for level in study.LEVELS:
        places=defaultdict(list)
        for i,line in enumerate(texts):
            for j,t in enumerate(line):
                places[study.cell(t,level)].append((i,j))
        cells=list(places.values())
        values=[0]*4
        repeats=0
        for assignment in product(*(permutations([texts[i][j] for i,j in group]) for group in cells)):
            shuffled=[list(row) for row in texts]
            for group,labels in zip(cells,assignment):
                for (i,j),t in zip(group,labels):
                    shuffled[i][j]=t
            for line in shuffled:
                for x,y in combinations(line,2):
                    if study.one_sub(x[0],y[0]):
                        values[study.category(x,y)]+=1
            repeats+=1
        assert [Fraction(x,repeats) for x in values]==list(map(Fraction,result["expected"][level]))


def test_signed_decisions_and_zero():
    for obs,exp,expected in [([8,2,1,1],[2,2,1,1],"SHARED_HEADWORD_DOMINATES"),([1,1,8,2],[1,1,2,2],"DISTINCT_HEADWORDS_DOMINATE"),([3,3,3,3],[3,3,3,3],"POSITIVE_SURPLUS_FLOOR_MISSED"),([4,3,4,3],[3,3,3,3],"UNRESOLVED_COMPOSITION")]:
        row=dict(observed=obs,expected={"POS":exp},opportunities=100)
        assert study.summarize([row]*24,"POS")["status"]==expected
    assert study.summarize([dict(observed=[0]*4,expected={"POS":[0]*4},opportunities=0)],"POS")["status"]=="INSUFFICIENT_SUPPORT"
