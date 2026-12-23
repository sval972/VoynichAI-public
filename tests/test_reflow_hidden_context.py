import numpy as np
from src.statistics import reflow_hidden_context as s


def test_same_actual_words_and_nonoverlapping_page_allocation():
    tokens=[(i//3,i%3+1,chr(97+i%19)) for i in range(130)]
    grid={g:{side:[2,3] for side in "rv"} for g in ("f1","f2","f7")}
    books,details,offsets=s.pages(tokens,grid)
    spans=sorted((x[0],x[1]) for x in offsets.values())
    assert all(y<=u for (x,y),(u,v) in zip(spans,spans[1:]))
    for k,(part,natural,wrapped) in details.items():
        assert len(part)==7 and wrapped==[[1,2],[4,5,6]]
        for r in natural:
            assert all(part[i][0]==part[r[0]][0] for i in r)
        for i,rows in enumerate([natural,wrapped]):
            assert books[i][k]==[[part[j][2] for j in r] for r in rows if r]


def test_unchanged_versus_lost_context_decisions():
    def groups(credit):
        row=[10,8.,credit*10,credit*10,1.,1.,1.,8.,5.,5.,10.,0.]
        return {str(i):[[[1,row]],[]] for i in range(16)}
    assert s.evaluate(groups(.8),3)["status"]=="WITHIN_FIVE_POINTS"
    assert s.evaluate(groups(.5),3)["status"]=="SUBSTANTIAL_LAYOUT_LOSS"
    assert s.evaluate({},3)["status"]=="INSUFFICIENT_SUPPORT"
