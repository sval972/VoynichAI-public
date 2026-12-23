"""Compare earlier local stock and anchor changes at matched nonexact returns."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2164 as redraw, E2170 as floor

SOURCE,VIEWS,HARD_SECONDS = floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers = floor.base,floor.page,floor.encode,floor.markers
OUT = "results/E2174"
REG = "data/metadata/E2174_registration.json"
PROTOCOL = "experiments/E2174_CAUSAL_STOCK_OR_ANCHOR_PROTOCOL.md"
CODE = "tools/E2174.py"
MODELS = ("FRESH","STOCK","REDRAW")
COMPARISONS = (("STOCK_OVER_FRESH",1,0),("REDRAW_OVER_FRESH",2,0),("STOCK_OVER_REDRAW",1,2))
PANELS = ("ACTIVE","FULL","WITHIN_LINE","UNFAMILIAR")
LIMITS = {"ACTIVE":(60,12),"FULL":(180,20),"WITHIN_LINE":(35,10),"UNFAMILIAR":(35,10)}
MARGIN = Fraction(1,50)
STOCK_PRIOR = 4


def local_options(tape, line_ids, audit):
    """An older donor must predate the anchor, not just the outcome."""
    pools=defaultdict(deque)
    line=lambda r:line_ids[r["source_line_start"],r["locus"]]
    shape=redraw.shape
    for i in range(2,len(tape)):
        anchor,middle,target=tape[i-2:i+1]
        w,u=anchor["word"],target["word"]
        parent=shape(w)
        if not audit and i>=3:
            old=tape[i-3]
            pools[shape(old["word"])].append((line(old),old["word"]))
        if shape(u)!=parent or shape(middle["word"])==parent:
            yield "NONRETURN",None,None,None
            continue
        if w==u:
            yield "EXACT",None,None,None
            continue
        minimum=line(anchor)-3
        if audit:
            body=[r["word"] for r in tape[:i-2] if line(r)>=minimum and shape(r["word"])==parent]
            counts=Counter(v for v in body if v!=w)
        else:
            pool=pools[parent]
            while pool and pool[0][0]<minimum:
                pool.popleft()
            counts=Counter(v for _,v in pool if v!=w)
        yield "NONEXACT",anchor,target,counts


def action_probabilities(old,word,role,donors,q,masked,audit):
    p,shape=q(old,role)
    b,shape_check=q(word,role)
    assert old!=word and abs(shape-shape_check)<1e-10
    mass=fsum((shape,-p))
    assert 0<b<=mass+1e-12 and mass>0.
    fresh=min(1.,b/mass)
    used=donors.total()
    exact,variants,_,_,_,holes=masked(old,role)
    assert abs(exact-p/shape)<1e-10
    possible=redraw.change_site(old,word,audit)
    fresh_near=min(1.,variants*shape/mass)
    assert 0.<=fresh_near<=1.
    if not used:
        return [fresh]*3,[fresh_near]*3
    remainder=fsum((d-p)/d for d in holes)
    assert remainder>0.
    hopping=0. if possible is None else b/(holes[possible]*remainder)
    local=donors[word]/used
    local_near=sum(c for v,c in donors.items()
                   if redraw.change_site(old,v,audit) is not None)/used
    weight = used/(used+STOCK_PRIOR)
    assert 0<=hopping<=1.+1e-9 and 0<=local_near<=1.
    return [fresh,(1.-weight)*fresh+weight*local,(1.-weight)*fresh+weight*min(1.,hopping)],[
        fresh_near,(1.-weight)*fresh_near+weight*local_near,(1.-weight)*fresh_near+weight]


def page_record(rows,q,masked,stock,audit,budget):
    order = sorted({(r["source_line_start"],r["locus"]) for r in rows})
    line_ids={k:i for i,k in enumerate(order)}
    by_role=defaultdict(list)
    for r in rows:
        by_role[r["role"]].append(r)
    counts=Counter()
    sealed=[]
    identities=[]
    for role,tape in sorted(by_role.items()):
        for outcome,old,target,donors in local_options(tape,line_ids,audit):
            counts[outcome]+=1
            if outcome!="NONEXACT":
                continue
            a,w=old["word"],target["word"]
            p,event=action_probabilities(a,w,role,donors,q,masked,audit)
            near=int(redraw.change_site(a,w,audit) is not None)
            sealed.append([donors.total(),old["locus"]==target["locus"],w not in stock,near,
                           [log2(x) for x in p],event])
            identities.append([old["locus"],old["i"],target["locus"],target["i"],role])
            budget()
    assert len(sealed)==counts["NONEXACT"]
    return dict(words=len(rows),lines=len(order),counts=dict(counts),rows=sealed,
                nonexact_identity_sha256=sha256(encode(identities)).hexdigest())


def selected(row,panel):
    if panel=="FULL":
        return True
    if not row[0]:
        return False
    return panel=="ACTIVE" or row[1 if panel=="WITHIN_LINE" else 2]


def assess(book,panel,seed,audit):
    groups={g:[r for p in pages.values() for r in p["rows"] if selected(r,panel)]
            for g,pages in book.items()}
    values={g:x for g,x in groups.items() if x}
    rows=sum(map(len,values.values()))
    support = rows>=LIMITS[panel][0] and len(values)>=LIMITS[panel][1]
    comparisons={}
    for k,(name,a,b) in enumerate(COMPARISONS):
        rate={g:fsum(r[4][a]-r[4][b] for r in data)/len(data) for g,data in values.items()}
        comparisons[name]=floor.memory.infer(rate,seed+k,audit,MARGIN) if support else dict(status="UNASSESSABLE")
    events={}
    for j,model in enumerate(MODELS):
        rate={g:fsum(r[3]-r[5][j] for r in data)/len(data) for g,data in values.items()}
        events[model]=floor.memory.infer(rate,seed+10+j,audit,MARGIN) if support else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=rows,groups=len(values),passes=support),
                scores=comparisons,near_event=events,
                observed_near=sum(r[3] for rs in values.values() for r in rs))


def verdict(views):
    tests=[v["panels"]["ACTIVE"] for v in views.values()]
    if any(not p["support"]["passes"] for p in tests):
        return "UNASSESSABLE_ACTIVE"
    if all(p["scores"]["STOCK_OVER_REDRAW"]["status"]=="POSITIVE" and
           p["scores"]["STOCK_OVER_FRESH"]["status"]=="POSITIVE" for p in tests):
        return "OLDER_STOCK_PREDICTS_NONEXACT_RETURNS"
    if all(p["scores"]["STOCK_OVER_REDRAW"]["status"]=="NEGATIVE" and
           p["scores"]["REDRAW_OVER_FRESH"]["status"]=="POSITIVE" for p in tests):
        return "ANCHOR_REDRAW_PREDICTS_NONEXACT_RETURNS"
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    from tools import E2172 as neighbor

    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        book,fits={},{}
        for f in range(5):
            reserve=(f+1)%5
            train_groups={g for g in groups if folds[g] not in (f,reserve)}
            reserved={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==f}
            assert train_groups and reserved and held
            train=[r for r in rows if r["group"] in train_groups]
            q,masked,stock,proof=redraw.fitted(train,audit,budget)
            probes=neighbor.check_fit(q,masked,train,budget)
            fits[str(f)]=dict(train=sorted(train_groups),reserved=sorted(reserved),held=sorted(held),
                              words=len(train),proof=proof,probes=probes)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f,groups=len(train_groups)))
            for g in sorted(held):
                book[g]={p:page_record(rs,q,masked,stock,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(book)==set(groups)
        counts=Counter()
        for pages in book.values():
            for p in pages.values():
                counts.update(p["counts"])
        panels={p:assess(book,p,2174000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        assert panels["FULL"]["support"]["slots"]==counts["NONEXACT"]
        if not owned:
            assert (counts.total(),counts["EXACT"],counts["NONEXACT"],panels["FULL"]["observed_near"])==(
                ((4514,44,271,64),(12121,129,807,170))[i])
        views[v]=dict(words=len(rows),counts=dict(counts),fits=fits,ledger=book,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def fixture():
    from random import Random
    from tools import E2159

    rng=Random(2174)
    alphabet="abcdefghjklmnoprstuvwxz"
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    page_words={}
    cursors=Counter()
    for row,split,folds in floor.owned_records():
        page_id=row["locus_id"].rsplit(".",1)[0]
        if page_id not in page_words:
            stem="".join(rng.choices(alphabet,k=3))
            changed="".join(next(c for c in alphabet if c!=k) for k in stem)
            a,n=(w[0]+"i"+w[1:] for w in (stem,changed))
            b="".join(rng.choices(alphabet,k=5))
            page_words[page_id]=a,b,n,b
        words=page_words[page_id]
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        for i in range(1,len(tokens)):
            role=E2159.whole.prior.prefix.role(i,len(tokens))
            ident=row["source"],page_id,role
            w=words[cursors[ident]%4]
            cursors[ident]+=1
            raw=[literal[c] for c in w]
            tokens[i],units[i]=w,raw
            spans[i]=[dict(start=j,end=j+1,code=k,rule_line=1) for j,k in enumerate(raw)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        floor.qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        assert receipt["outcome"]=="OLDER_STOCK_PREDICTS_NONEXACT_RETURNS"
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "independently selected earlier-only causal windows and masked probabilities",
        "full planted older-stock advantage with one-sign redraw forecasting unavailable far variants",
        "all held folds checked in both independent phases"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
