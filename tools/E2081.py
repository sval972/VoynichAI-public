"""Compare conditional width and marker assignments after whole-shape changes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2080 as shapes, E2078 as numeric

base,page,encode=shapes.base,shapes.page,shapes.encode
inventory,markers,prior=shapes.inventory,shapes.markers,shapes.prior
SOURCE,VIEWS=shapes.SOURCE,shapes.VIEWS
OUT="results/E2081"
REG="data/metadata/E2081_registration.json"
PROTOCOL="experiments/E2081_CHANGED_SHAPE_ASSIGNMENT_PROTOCOL.md"
CODE="tools/E2081.py"
HARD_SECONDS=240
GRID=(-2.,-1.,-.5,-.25,0.,.25,.5,1.,2.)
MARGIN=F(1,100)
TESTS=("WIDTH_FAIR","MARKERS_FAIR","WIDTH_MARKERS")


def orbit(left,right,near_left,near_right,audit):
    if left==right:
        return "IDENTICAL",0,0
    if audit:
        scores=[]
        for a,b in ((left,right),(right,left)):
            edges=((near_left[0],a),(a,near_left[1]),
                   (near_right[0],b),(b,near_right[1]))
            if any(u==v for u,v in edges):
                return "SELF_OPTION",0,0
            scores.append([sum(x[0]==y[0] for x,y in edges),sum(x[1:]==y[1:] for x,y in edges)])
        return "LEGAL",*(u-v for u,v in zip(*scores,strict=True))
    if {left,right}&set(near_left+near_right):
        return "SELF_OPTION",0,0
    def changed(axis):
        def select(state):
            return state[0] if axis==0 else state[1:]
        a,b=map(select,(left,right))
        return (sum(int(select(w)==a)-int(select(w)==b) for w in near_left)+
                sum(int(select(w)==b)-int(select(w)==a) for w in near_right))
    return "LEGAL",changed(0),changed(1)


def record_page(rows,counts,audit,budget):
    profiles=defaultdict(list)
    for r in rows:
        geometry=r["i"],counts[r["locus"]]
        profiles[r["role"]].append((geometry,shapes.features(r["word"])[2]))
    totals=Counter()
    joint=Counter()
    for stream in profiles.values():
        words=[s for _,s in stream]
        n=len(words)
        totals["geometry_possible"]+=max(0,(n-4)*(n-5)//2) if n>=5 else 0
        inner=range(1,n-1)
        if audit:
            pairs=((i,j) for i,j in combinations(inner,2) if j-i>=3 and stream[i][0]==stream[j][0])
        else:
            slots=defaultdict(list)
            for i in inner:
                slots[stream[i][0]].append(i)
            pairs=((i,j) for team in slots.values() for i,j in combinations(team,2) if j-i>=3)
        for k,(i,j) in enumerate(pairs):
            if k%256==0:
                budget()
            tot=orbit(words[i],words[j],(words[i-1],words[i+1]),(words[j-1],words[j+1]),audit)
            state,a,b=tot
            totals[state]+=1
            if state=="LEGAL":
                assert -4<=a<=4 and -4<=b<=4
                joint[a,b]+=1
    assert totals["LEGAL"]==joint.total()
    assert totals["geometry_possible"]>=sum(totals[k] for k in ("LEGAL","SELF_OPTION","IDENTICAL"))
    return dict(census=dict(totals),changes=[[a,b,n] for (a,b),n in sorted(joint.items())],
                rows=len(rows),digest=sha256(encode([(r["locus"],r["i"],r["role"]) for r in rows])).hexdigest())


def projected(groups):
    out={}
    for g,rows in groups.items():
        held=Counter()
        for row in rows.values():
            for a,b,n in row["changes"]:
                held[a,b]+=n
        out[g]=held
    return out


def gain(beta,delta,audit):
    return numeric.probability(beta*delta,audit)[1]


def fit(groups,audit):
    if not groups:
        return [0.,0.],[{},{}]
    fits=[]
    history=[]
    for i in range(2):
        product_rows={}
        for g,table in groups.items():
            counts=Counter()
            for key,n in table.items():
                counts[key[i]]+=n
            product_rows[g]=counts
        q={b:fsum(fsum(n*gain(b,delta,audit) for delta,n in z.items())/z.total()
                       for z in product_rows.values())/len(product_rows) for b in GRID}
        selected=max(GRID,key=lambda b:(round(q[b],12),-abs(b),-b))
        fits.append(selected)
        history.append({str(b):score for b,score in q.items()})
    return fits,history


def assess(ledger,folds,audit,seed):
    result=projected(ledger)
    groups={g:r for g,r in result.items() if r}
    fits={}
    for fold in sorted({folds[g] for g in groups}):
        train={g:r for g,r in groups.items() if folds[g]!=fold}
        held=sorted(g for g in groups if folds[g]==fold)
        choices,record=fit(train,audit)
        fits[str(fold)]=dict(slopes=choices,grid=record,train=sorted(train),held=held)
    n=sum(z.total() for z in groups.values())
    exclusive=[[sum(amount for delta,amount in r.items() if delta[i] and not delta[1-i])
                  for r in groups.values()] for i in range(2)]
    ex_count=list(map(sum,exclusive))
    ex_groups=[sum(count>0 for count in c) for c in exclusive]
    support=dict(orbits=n,groups=len(groups),only=ex_count,
                 only_groups=ex_groups,passes=n>=500 and len(groups)>=15 and
                 min(ex_count)>=40 and min(ex_groups)>=10)
    scores={}
    for i,k in enumerate(TESTS):
        out=scores[k]=dict(status="UNASSESSABLE")
        if support["passes"]:
            vals={}
            for g,r in groups.items():
                w,m=fits[str(folds[g])]["slopes"]
                def contrast(a,b):
                    left,right=gain(w,a,audit),gain(m,b,audit)
                    return (left,right,left-right)[i]
                q=F(str(fsum(n*contrast(a,b) for (a,b),n in r.items())))/r.total()
                vals[g]=[q-numeric.EPS,q+numeric.EPS]
            e=inventory.roles.statistic(vals,seed+i,audit,MARGIN)
            status=inventory.replacement.decision(e)
            e["conservative_bounds"]=[float(F(q)) for q in e["conservative_bounds"]]
            e["packing_guard"]=float(F(e["packing_guard"]))
            out.update(status=status,effect=e)
    return dict(scores=scores,support=support,fit=fits)


def verdict(panels):
    checks=[tuple(p["scores"][k]["status"] for k in TESTS) for p in panels]
    if all(a==c=="POSITIVE" for a,b,c in checks):
        return "WIDTH_ASSIGNMENT_ADVANTAGE"
    if all(b=="POSITIVE" and c=="NEGATIVE" for a,b,c in checks):
        return "MARKER_ASSIGNMENT_ADVANTAGE"
    if all(a==b==c=="EQUIVALENT" for a,b,c in checks):
        return "SMALL_ASSIGNMENT_DIFFERENCES"
    return "UNASSESSABLE" if any("UNASSESSABLE" in r for r in checks) else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        source=entries[v]
        rows=prior.whole.project(source,audit,budget)
        assert len(rows)==(5000,12676)[vi]
        grouped=defaultdict(lambda:defaultdict(list))
        counts={l:len(r["tokens"]) for l,r in source.items()}
        for r in rows:
            grouped[r["group"]][r["page"]].append(r)
        ledger={}
        for g,pages in sorted(grouped.items()):
            ledger[g]={p:record_page(r,counts,audit,budget) for p,r in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        panel=assess(ledger,folds,audit,2081000+100*vi)
        views[v]=dict(panel=panel,ledger=ledger,folds={g:folds[g] for g in sorted(ledger)},
                      rows=len(rows),lines=len(source))
    return dict(outcome=verdict([r["panel"] for r in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    a,b=(5,False,False),(7,True,False)
    left,right=(5,False,True),(7,False,True)
    m,n=(6,False,False),(6,True,False)
    for audit in (False,True):
        assert orbit(a,b,(left,left),(right,right),audit)==("LEGAL",4,0)
        assert orbit(a,b,(m,m),(n,n),audit)==("LEGAL",0,4)
        assert orbit(a,b,(a,left),(right,right),audit)[0]=="SELF_OPTION"
        assert orbit(a,a,(left,left),(right,right),audit)[0]=="IDENTICAL"
        assert orbit(b,a,(left,left),(right,right),audit)==("LEGAL",-4,0)
        train=[{str(g):Counter({(1,0):3,(-1,0):1,(0,1):2,(0,-1):2}) for g in range(20)},
               {str(g):Counter({(0,1):3,(0,-1):1,(1,0):2,(-1,0):2}) for g in range(20)}]
        fits=[fit(t,audit)[0] for t in train]
        assert fits[0][0]>0==fits[0][1] and fits[1][1]>0==fits[1][0]
    states=(a,b,left,right)
    dist=dict(zip(states,map(F,("1/10","2/10","3/10","4/10")),strict=True))
    refresh=dict(zip(states,map(F,("1/4","2/5","3/5","3/4")),strict=True))
    def path_weight(tape,beta):
        mass=F(1)
        for u,v in tape:
            row={w:(((refresh[u]*dist[w]) if u!=w else (1-refresh[u]+refresh[u]*dist[u]))*
                     2**(beta*int(u[0]==w[0]))) for w in states}
            mass*=row[v]/sum(row.values())
        return mass
    real=list(pairwise((left,a,left)))+list(pairwise((right,b,right)))
    swap=list(pairwise((left,b,left)))+list(pairwise((right,a,right)))
    assert path_weight(real,0)==path_weight(swap,0)
    assert path_weight(real,1)==16*path_weight(swap,1)


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in prior.whole.fixture():
                rng=Random(r["locus_id"])
                words=[]
                for w in r["tokens"]:
                    width=rng.choice((4,5,6,7,8))
                    word=rng.choice("abq")+"".join(rng.choices("cdefglmr",k=width-2))+rng.choice("tvy")
                    words.append(word)
                units=[["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w] for w in words]
                spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
                f.write(encode(r|dict(tokens=words,units=units,spans=spans)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panel"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["matched geometry, losing/gaining legal choices and complete scores",
            "exact row-factor cancellation with competition by width and markers",
            "both distinct planted slopes, audit and full-volume invented launcher"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
