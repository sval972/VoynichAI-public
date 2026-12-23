from collections import Counter
import random
from src.statistics.page_count_fingerprints import fit


def test_hidden_line_shapes_and_exact_reconstruction():
    # a and b have equal totals on every page but b clusters twice in one line.
    rows=[]
    for p in range(2,20,2):
        for i in range(4):
            x=Counter(a=int(i<2),b=2*int(i==2),d=int(i==p//2%4)*(p//2))
            rows.append((p,x,Counter(y=x["a"],z=x["d"])))
    a,meta=fit(rows,0,cutoff=1)
    assert a["TOTAL"]["mapping"]["a"]=="" and a["TOTAL"]["mapping"]["b"]==""
    assert a["MOMENTS"]["mapping"]["a"]=="y" and a["MOMENTS"]["mapping"]["d"]=="z"
    assert a["MOMENTS"]["mapping"]["b"]==""
    assert meta["moved_pages"]==9 and meta["sets"]==8
    assert (a,meta)==fit(rows,0,True,cutoff=1)
    shifted=[(p,x,rows[(i//4)*4+(i+1)%4][2]) for i,(p,x,y) in enumerate(rows)]
    assert (a,meta)==fit(shifted,0,cutoff=1)


def test_three_homophones_competing_output_and_null():
    rows=[]
    rng=random.Random(2342)
    for i in range(20):
        x=Counter({c:rng.randrange(5) for c in "abcd"})
        rows.append((2*i,x,Counter(q=x["a"]+x["b"]+x["c"],z=x["d"])))
    r,_=fit(rows,0,cutoff=1)
    assert r["TOTAL"]["mapping"]==dict(a="q",b="q",c="q",d="z")
    for _,_,y in rows:
        y["u"]=y["q"]
    r,_=fit(rows,0,cutoff=1)
    assert all(r["MOMENTS"]["mapping"][c]=="" for c in "abc")
