"""Capacity bound from three already archived E1933 recurrence moments."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1933 as sharing

base, page, encode = sharing.base, sharing.page, sharing.encode
PANELS = sharing.PANELS
OUT = "results/E1934"
REG = "data/metadata/E1934_registration.json"
PROTOCOL = "experiments/E1934_COMMON_HALF_SHARING_CAPACITY_PROTOCOL.md"
CODE = "tools/E1934.py"
SOURCE = {"results/E1933/producer.json.gz":
          "daf540f134469409fc7806e88f64d8f3f7c255f3966aaae0f5934b417623b459"}
GRID = 2**36
EPS = Fraction(1,10**8)
FAVOR = Fraction(1,10**7)
MARGIN = 1+FAVOR
TIERS = ("POINT", "DELETIONS", "GROUP_RANGE")


def rational(n):
    return Fraction(str(n))


def row(g):
    n = g["n"]
    assert n > 0
    e = g["expected"]
    a, q0, end = (1000*rational(e[m])/n for m in ("LINE", "PAGE_COMMON","CEILING"))
    b = ((q0-a)*441-(end-a))/20
    c = end-a-b
    assert a >= 0 and min(b,c) >= -EPS and end <= 1000
    b,c = max(b,0),max(c,0)
    discrepancy = max(abs(a+b/21+c/441-q0),abs(a+b+c-end))
    assert discrepancy<=EPS
    obs = Fraction(1000*g["observed"],n)
    return (obs-a,b,c),discrepancy


def curve(terms, q):
    a,b,c = terms
    return a-q*(b+q*c)


def combine(rows, exact):
    n = len(rows)
    total = sum if exact else fsum
    return tuple(total(z)/n for z in zip(*rows,strict=True))


def fixed_draws(rows, seed, audit):
    rng = Random(seed)
    n = len(rows)
    if audit:
        out = []
        for _ in range(2000):
            weights = Counter(int(rng.random()*n) for _ in range(n))
            out.append(tuple(fsum(rows[i][k]*w for i,w in weights.items())/n for k in range(3)))
        return out
    return [combine(rng.choices(rows,k=n),False) for _ in range(2000)]


def bracket(gap, threshold, lower, exact):
    def holds(i):
        q = Fraction(i, GRID) if exact else i/GRID
        d = gap(q)
        return (d <= threshold) if lower else (d >= -threshold)
    if lower:
        if holds(0):
            return [0,0]
        if not holds(GRID):
            return None
    else:
        if holds(GRID):
            return [GRID,GRID]
        if not holds(0):
            return None
    a,b = 0,GRID
    while b-a>1:
        mid = (a+b)//2
        if holds(mid)!=lower:
            a = mid
        else:
            b = mid
    assert (not holds(a) and holds(b)) if lower else (holds(a) and not holds(b))
    return [a,b]


def constraint(gap,name,exact):
    return dict(name=name,
                lower=bracket(gap,MARGIN,True,exact),
                upper=bracket(gap,MARGIN,False,exact))


def merge(rules):
    impossible = [r["name"] for r in rules if r["lower"] is None or r["upper"] is None]
    if impossible:
        return dict(status="EMPTY",incompatible=impossible, possible=None, guaranteed=None)
    lo = max(rules,key=lambda r:r["lower"][0])
    hi = min(rules,key=lambda r:r["upper"][1])
    lo_c = max(rules,key=lambda r:r["lower"][1])
    hi_c = min(rules,key=lambda r:r["upper"][0])
    possible = [lo["lower"][0],hi["upper"][1]]
    guaranteed = [lo_c["lower"][1],hi_c["upper"][0]]
    if possible[0] > possible[1]+1:
        status = "EMPTY"
    elif guaranteed[0]<guaranteed[1]:
        status = "FEASIBLE"
    else:
        status = "TOUCHING"
    return dict(status=status,possible=possible,guaranteed=guaranteed,
                controls=[lo["name"],hi["name"]])


def fingerprint(draws, index, q):
    values = sorted(curve(z,q) for z in draws)
    return values[index]


def panel(ledger,name,reported,seed,audit,budget):
    exact_rows = {}
    discrepancy = Fraction()
    for g, values in sorted(ledger.items()):
        z = values[name]
        assert 0 <= z["observed"] <= z["n"]
        if z["n"]:
            a,d = row(z)
            exact_rows[g]=a
            discrepancy=max(d,discrepancy)
    assert len(exact_rows)>=25
    rows = [a if audit else tuple(map(float,a)) for a in exact_rows.values()]
    all_row = combine(rows,audit)
    removed = {g:tuple((n*mu-y)/(n-1) for mu,y in zip(all_row,terms,strict=True))
               for n in (len(rows),) for g,terms in zip(exact_rows,rows,strict=True)}
    if audit:
        for g,a in removed.items():
            assert a==combine([z for k,z in exact_rows.items() if k!=g],True)
    draws = fixed_draws([tuple(map(float,x)) for x in exact_rows.values()],seed,audit)
    q0 = 1/21
    reference = dict(
        mean=float(curve(all_row,q0)),
        deletion=[min(curve(r,q0) for r in removed.values()),
                  max(curve(r,q0) for r in removed.values())],
        range=[fingerprint(draws,i,q0) for i in (50,1949)])
    error = max(abs(reference["mean"]-reported["mean"]),*[
            abs(x-y) for k in ("deletion","range")
            for x,y in zip(reference[k],reported[k],strict=True)])
    assert error < 2e-8
    budget()
    prefix = name+":"
    point = constraint(lambda q:curve(all_row,q),prefix+"point",audit)
    deletion = [constraint(lambda q:curve(c,q),prefix+g,audit) for g,c in removed.items()]
    q_lo = bracket(lambda q:fingerprint(draws,1949,q),float(MARGIN),True,False)
    q_hi = bracket(lambda q:fingerprint(draws,50,q),float(MARGIN),False,False)
    return dict(groups=len(rows),roundoff=float(discrepancy),anchor_error=error,
                point=point,deletion=deletion,group_range=dict(name=prefix+"group_range",lower=q_lo,upper=q_hi),
                reference=reference)


def evaluate(r,audit,budget,checkpoint):
    assert r["outcome"] in ("PAGE_HALF_SHARING_OPEN","INVENTED")
    views = {}
    by_tier = {k:[] for k in TIERS}
    for vi,(v,x) in enumerate(sorted(r["views"].items())):
        assert v in ("IT_EVA","ZL_EVA") and len(x["ledger"])==x["groups"]
        ledger = x["ledger"]
        panels = {}
        for i,name in enumerate(PANELS):
            z = panel(ledger,name,x["rates"][name]["PAGE_COMMON"],
                      1933000+100*vi+10*(i+1)+2,audit,budget)
            panels[name] = z
            checkpoint(dict(view=v,panel=name,groups=z["groups"],anchor_error=z["anchor_error"]))
        view_rules = {
            "POINT":[p["point"] for p in panels.values()],
            "DELETIONS":[rule for p in panels.values() for rule in [p["point"],*p["deletion"]]],
            "GROUP_RANGE":[rule for p in panels.values()
                           for rule in [p["point"],*p["deletion"],p["group_range"]]]}
        views[v] = dict(panels=panels,combined={k:merge(p) for k,p in view_rules.items()})
        for k,rules in view_rules.items():
            by_tier[k].extend(dict(rule,name=v+":"+rule["name"]) for rule in rules)
    assert len(views)==2
    combined = {k:merge(p) for k,p in by_tier.items()}
    outcome = next((k+"_EMPTY" for k,y in combined.items() if y["status"]=="EMPTY"),
                   "FEASIBLE" if all(y["status"]=="FEASIBLE" for y in combined.values()) else "TOUCHING")
    return dict(outcome="COMMON_HALF_CAPACITY_"+outcome,views=views,combined=combined,grid=GRID)


def synthetic():
    r = {"outcome":"INVENTED","views":{}}
    for vi,v in enumerate(("IT_EVA","ZL_EVA")):
        ledger = {f"g{i}": {} for i in range(32)}
        rates = {}
        for j,p in enumerate(PANELS):
            for i,(g,z) in enumerate(ledger.items()):
                a,b,c,n = 500+i%7,180+j*15,42,100000
                obs = a + (20 if p=="SAME_ROLE" else 250 if p=="CROSS_ROLE" else 50)
                z[p]=dict(n=n,observed=obs,expected=dict(LINE=a,PAGE_COMMON=a+b/21+c/441,CEILING=a+b+c))
            diffs = {g:float(curve(row(z[p])[0],1/21)) for g,z in ledger.items()}
            data = sharing.partition.effects.effect(diffs,1933000+100*vi+10*(j+1)+2,False)[0]
            rates[p]=dict(PAGE_COMMON=data)
        r["views"][v]=dict(ledger=ledger,groups=len(ledger),rates=rates)
    return r


def qualify():
    r,d = row(dict(n=1000,observed=5,expected=dict(LINE=2,PAGE_COMMON=3,CEILING=63)))
    assert r==(3,19,42) and d==0
    two = lambda q:2-4*q
    zero = lambda q:0
    assert constraint(zero,"constant",True)==dict(name="constant",lower=[0,0],upper=[GRID,GRID])
    assert constraint(lambda q:2,"false",True)["lower"] is None
    pair = merge([constraint(f,str(i),True) for i,f in enumerate((two,lambda q:4-4*q))])
    assert pair["status"]=="FEASIBLE"
    pair = merge([constraint(f,str(i),True) for i,f in enumerate((two,lambda q:8-8*q))])
    assert pair["status"]=="EMPTY"


def run_once(path,digest,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f"cap exceeded at {elapsed:.3f} seconds and {peak} bytes")
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest))
            consumed.append(path)
            payload = (ROOT/path).read_bytes()
            assert sha256(payload).hexdigest()==digest
            result = evaluate(json.loads(gzip.decompress(payload)),audit,budget,checkpoint)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as e:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(e).__name__,
            error=str(e),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p = out+"/invented.json.gz"
        with gzip.open(ROOT/p,"xb") as f:
            f.write(encode(synthetic()))
        for audit in (False,True):
            receipt = run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="COMMON_HALF_CAPACITY_POINT_EMPTY"
    except BaseException as e:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(e).__name__,error=str(e),
                   source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact moment coefficients","opposed role feasibility","replayed paired draws",
                "two complete invented phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    audit = "--audit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=="__main__":
    main()
