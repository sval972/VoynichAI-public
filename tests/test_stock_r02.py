from collections import Counter
from copy import deepcopy
import gzip
import json
import sqlite3
from time import sleep
import pytest

from tools.check_three_stock import brute
from tools.three_stock_bounds import fit,units
from tools.stock_r02_proof import canonical,strict,tighten,classify,binding
from tools.stock_r02_run import encode,safe,ledger,panel,reconcile,LIMITS
from tools.stock_r02_transfer_audit import check


def broken(_):
    raise RuntimeError("injected search failure")


def slow(c):
    sleep(8)
    return fit(c)


def cert(name,ws):
    return json.loads(gzip.decompress(encode(fit(ws),name,ws,False)))


def test_raw_compound_restriction_and_absolute_drops():
    raw=Counter(["ch","sh","ckh","cth"])
    comp=Counter({units(w,True):1 for w in raw})
    assert brute(list(raw),2) and not brute(list(comp),2) and brute(list(comp),3)
    panels={}
    for view in ("agreed","IT","ZL"):
        rs=raw.copy()
        if view!="agreed":rs.update("a"*k for k in range(1,50))
        panels[view+"_raw"]=rs
        panels[view+"_compound"]=Counter({units(w,True):v for w,v in rs.items()})
    certs={k:cert(k,v) for k,v in panels.items()}
    output=tighten(certs,panels)
    check(certs,panels,output)
    assert output["agreed_raw"]["0"]["closed"][0]<=2 and output["agreed_compound"]["0"]["closed"][1]>=3
    assert output["IT_raw"]["2"]["lower_source"][0]!="agreed_raw"
    # Explicitly replay a non-volume raw charge proof on the compound words.
    rs=Counter("abcdefg");rs["ckh"]=1
    cs=Counter({units(w,True):1 for w in rs})
    rc=cert("toy_raw",rs);cc=cert("toy_compound",cs)
    rows=rc["prices"]["0"];assert rc["lower"]["0"]**3>len(rs)
    mapped={(w,r,p):v for w,r,p,v in rows}
    from tools.stock_r02_proof import expansion
    cc["prices"]["0"]=[[w,r,p,mapped[expansion(w),r,expansion(p)]] for w in cs
                       for r in range(3) for p in {w[a:b] for a in range(len(w)+1) for b in range(a,len(w)+1)
                           if (r!=0 or a==0) and (r!=2 or b==len(w))}
                       if (expansion(w),r,expansion(p)) in mapped]
    cc["lower"]["0"]=rc["lower"]["0"]
    assert strict(cc,"toy_compound",cs)


def test_strict_proof_tamper():
    counts=Counter("abcdefg")
    good=cert("toy_raw",counts)
    for key,value in (("upper",True),("lower",{"0":2.4,"1":2}),("counts",[True]*7),
                      ("binding",binding("other",counts)),("stocks",[[False],[""],[""]])):
        c=deepcopy(good);c[key]=value
        with pytest.raises(AssertionError):strict(c,"toy_raw",counts)
    for i,v in ((1,False),(1,1.0),(2,4),(3,False),(3,-1)):
        c=deepcopy(good);c["prices"]["0"][0][i]=v
        with pytest.raises(AssertionError):strict(c,"toy_raw",counts)
    c=deepcopy(good);c["prices"]["0"].append(c["prices"]["0"][0])
    with pytest.raises(AssertionError):strict(c,"toy_raw",counts)
    c=deepcopy(good);c["lower"]["0"]+=1
    with pytest.raises(AssertionError):strict(c,"toy_raw",counts)


@pytest.mark.parametrize("n,interval",[(130,(44,45)),(133,(45,46))])
def test_threshold(n,interval):
    counts=Counter(chr(0xe000+i) for i in range(n))
    c=cert("toy",counts)
    assert (c["lower"]["0"],c["upper"])==interval
    assert classify(*interval)==("unresolved" if n==130 else "excludes")
    assert classify(44,44)=="sufficient capacity"


def test_fault_is_not_a_cap(tmp_path):
    with ledger(tmp_path/"ledger.sqlite") as db:
        with pytest.raises(RuntimeError):panel(db,tmp_path,"test",Counter("abc"),"release",search=broken)
        row=db.execute("SELECT * FROM attempts").fetchone()
        assert row["state"]=="fault" and not row["cap"] and row["certificate"] is None
        with pytest.raises(RuntimeError):reconcile(db,"release")


def test_restart_rejects_valid_substitute(tmp_path):
    counts=Counter("abcdefg")
    with ledger(tmp_path/"ledger.sqlite") as db:
        panel(db,tmp_path,"test",counts,"release")
        substitute=encode(safe(counts),"test",counts,True)
        assert strict(json.loads(gzip.decompress(substitute)),"test",counts)
        with db:db.execute("UPDATE attempts SET certificate=?",(substitute,))
        with pytest.raises(AssertionError):panel(db,tmp_path,"test",counts,"release")


def test_cap_recovery_and_cumulative_debit(tmp_path,monkeypatch):
    import tools.stock_r02_run as runner
    finish=runner.finish_cap
    def stop(*args):raise KeyboardInterrupt
    counts=Counter("abcdefg")
    limits=LIMITS|dict(total_seconds=.12)
    path=tmp_path/"ledger.sqlite"
    with ledger(path) as db:
        monkeypatch.setattr(runner,"finish_cap",stop)
        with pytest.raises(KeyboardInterrupt):panel(db,tmp_path,"test",counts,"release",limits,slow)
        row=db.execute("SELECT * FROM attempts").fetchone()
        assert row["state"]=="capped" and row["cause"]=="time" and row["certificate"] is None
    monkeypatch.setattr(runner,"finish_cap",finish)
    with ledger(path) as db:
        assert panel(db,tmp_path,"test",counts,"release",limits,broken)["upper"]==7
        assert panel(db,tmp_path,"next",counts,"release",limits,broken)["upper"]==7
        assert [r["cause"] for r in db.execute("SELECT * FROM attempts ORDER BY rowid")]==["time","cumulative time"]


def test_unwitnessed_interruption_consumes_reservation_and_holds(tmp_path):
    with ledger(tmp_path/"ledger.sqlite") as db:
        with db:
            db.execute("INSERT INTO attempts(token,panel,state,reserved,release) VALUES('t','test','running',17,'release')")
        with pytest.raises(RuntimeError):reconcile(db,"release")
        row=db.execute("SELECT * FROM attempts").fetchone()
        assert row["charged"]==17 and row["cap"]==0 and row["certificate"] is None
