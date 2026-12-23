from collections import Counter
from tools.stock_pairing_controls import Readers, compare, generator, offers, evaluate
from tools.pairing_audit import replay


def test_identical_offers_after_tail_exchange_and_training_exclusion():
    frame={"D":{"fit":True},"T":{"fit":False}}
    def make(x,y,train):
        return offers({"D":[("a",train)],"T":[("b",x),("c",y)]},frame)[1]
    a=make("xbbw","ybcz","iiii")[0][1]
    b=make("xbcz","ybbw","iiii")[0][1]
    assert a[:2]==b[2:] and a[2:]==b[:2]
    assert not make("xbbw","ybcz","ybbw")
    assert Counter((i,d[i:i+2]) for d in a[:2] for i in range(3))==Counter(
        (i,d[i:i+2]) for d in a[2:] for i in range(3))
    assert compare([1,2,2,1])==.5
    assert compare([0,1,2,3])==0


def test_independent_estimator_and_disjoint_offers():
    meta={"A":{"fit":True},"B":{"fit":False}}
    draw,oracle=generator(731)
    books={s:[(s+str(i),draw()) for i in range(220)] for s in meta}
    train,ready,*_=offers(books,meta)
    assert len(ready)==90
    assert len({w for _,group in ready for w in group})==len(ready)*4
    data=evaluate(books,meta,oracle,731)
    replay(train,ready,data["observed"])
    assert not data["observed"]["pass_gate"] and data["sheets"]==1
    assert data["slots"]==data["unused"]+2*len(ready)
    assert Readers(["abc"]).scores("xy")[0]<0
    assert data["observed"]["leave_one_out"]["B"]==dict(offers=0,sheets=0,accuracy=None,gain=None)


def test_omit_fixed_offers_without_refitting_or_repairing():
    meta={s:{"fit":s=="fit"} for s in ["fit","1","2","3","4","5","6","7"]}
    draw,oracle=generator(2390)
    books={s:[(s+"/"+str(i),draw()) for i in range(950 if m["fit"] else 120+9*int(s))]
           for s,m in meta.items()}
    train,ready,*_=offers(books,meta)
    obs=evaluate(books,meta,oracle,2390)["observed"]
    model=Readers(train)
    votes=[(s,[compare(c) for c in zip(*(model.scores(w) for w in words))]) for s,words in ready]
    assert len(obs["sheet_offers"])==7 and sum(obs["sheet_offers"].values())==len(ready)
    for s,omission in obs["leave_one_out"].items():
        keep=[v for sheet,v in votes if sheet!=s]
        acc=[sum(c)/len(keep) for c in zip(*keep)]
        assert omission==dict(offers=len(keep),sheets=6,accuracy=acc,gain=acc[0]-max(acc[1:]))
    assert obs["pass_gate"]==(len(ready)>=60 and obs["accuracy"][0]>=.6
                             and obs["accuracy"][0]-max(obs["accuracy"][1:])>=.05-1e-12)
    replay(train,ready,obs)
