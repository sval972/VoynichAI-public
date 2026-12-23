"""Compare calibrated shape and complete-word adjacency at one shared shape path."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2160 as joint, E2170 as line

base,page,encode,markers=joint.base,joint.page,joint.encode,joint.markers
SOURCE,VIEWS,HARD_SECONDS=joint.SOURCE,joint.VIEWS,joint.HARD_SECONDS
OUT="results/E2190"
REG="data/metadata/E2190_registration.json"
PROTOCOL="experiments/E2190_LEARNED_LEXICAL_TRANSITIONS_PROTOCOL.md"
CODE="tools/E2190.py"
GRID=(None,1024,256,64,16,4,1)
MODELS=("FRESH","SHAPE","LEXICAL")
PANELS={"FULL":(1000,20),"UNFAMILIAR":(150,15),"SEEN_PREDECESSOR":(500,15),"UNSEEN_PREDECESSOR":(500,15)}
EVENTS=("ADJACENT_EXACT","INTERRUPTED_EXACT","INTERRUPTED_UNION")
LIMITS=((500,20),(1000,20),(1000,20))
MARGINS=(.005,.002,.002)


def smooth(count,total,prior,strength):
    return prior if strength is None else (count+strength*prior)/(total+strength)


def fit(rows,audit,budget):
    q,stock,proof=joint.fitted(rows,audit,budget)
    by_shape=defaultdict(Counter)
    by_word=defaultdict(Counter)
    for r,past in joint.observations(rows):
        if past:
            x= past[-1]
            role,w=r["role"],r["word"]
            by_shape[role,joint.shape(x)][joint.shape(w)]+=1
            by_word[role,x][w]+=1
    out=defaultdict(Counter)
    contexts=defaultdict(list)
    for (role,word),counts in sorted(by_word.items()):
        for w,n in counts.items():
            out[role,word][joint.shape(w)]+=n
        contexts[role,joint.shape(word)].append(word)
    return dict(q=lru_cache(maxsize=16000)(q),stock=stock,base=proof,shapes=by_shape,
                pairs=by_word,totals=out,contexts=contexts)


def probabilities(fit,word,role,anchor,a,b):
    q,bt=fit["q"](word,role)
    if anchor is None:
        return (q,)*3
    source,target=joint.shape(anchor),joint.shape(word)
    counts=fit["shapes"].get((role,source),Counter())
    g=smooth(counts[target],counts.total(),bt,a)
    within=q/bt
    cell=fit["pairs"].get((role,anchor),Counter())
    amount=fit["totals"].get((role,anchor),Counter())[target]
    lexical=smooth(cell[word],amount,within,b)
    return q,g*within,g*lexical


def calibrate(groups,fit,audit,budget):
    data=[]
    for g,rs in sorted(groups.items()):
        pairs=[(r,p[-1]) for r,p in joint.observations(rs) if p]
        if pairs:
            data.append((g,pairs))
    support=dict(opportunities=sum(len(r) for _,r in data),groups=len(data))
    support["passes"]=support["opportunities"]>=300 and support["groups"]>=6
    if not support["passes"]:
        return dict(support=support)
    def score(a,b,k):
        return fsum(fsum(log2(probabilities(fit,r["word"],r["role"],x,a,b)[k]/
                              probabilities(fit,r["word"],r["role"],x,None,None)[0])
                         for r,x in rows)/len(rows) for _,rows in data)/len(data)
    shape_scores=[score(a,None,1) for a in GRID]
    ia=max(range(len(GRID)),key=lambda i:(shape_scores[i],-i))
    a=GRID[ia]
    shape_best=shape_scores[ia]
    lex_scores=[score(a,b,2)-shape_best for b in GRID]
    ib=max(range(len(GRID)),key=lambda i:(lex_scores[i],-i))
    budget()
    return dict(support=support,shape_strength=a,lexical_strength=GRID[ib],
                shape_scores=shape_scores,lexical_increment_scores=lex_scores)


def conditioned(fit,anchor,role,middle_shape,targets,strength,audit):
    _,bt=fit["q"](anchor,role)
    target_shape=joint.shape(anchor)
    assert all(joint.shape(w)==target_shape for w in targets)
    prior=fsum(fit["q"](w,role)[0] for w in targets)/bt
    if strength is None:
        return prior,prior
    first=fit["pairs"].get((role,anchor),Counter())
    nfirst=fit["totals"].get((role,anchor),Counter())[middle_shape]
    contributors=[]
    for m in fit["contexts"].get((role,middle_shape),[]):
        q,bm=fit["q"](m,role)
        pm=smooth(first[m],nfirst,q/bm,strength)
        count=fit["totals"][role,m][target_shape]
        matches=sum(fit["pairs"][role,m][w] for w in targets)
        contributors.append((pm,smooth(matches,count,prior,strength)))
    pmass=fsum(p for p,_ in contributors)
    assert pmass<=1.+1e-10
    if audit:
        result=(1.-pmass)*prior+fsum(p*k for p,k in contributors)
    else:
        result=prior+fsum(p*(k-prior) for p,k in contributors)
    assert 0<=result<=1.+1e-10
    return prior,min(1.,result)


def group_record(rows,fit,choice,audit,budget):
    a,b=choice["shape_strength"],choice["lexical_strength"]
    variants=joint.memory.neighbors(fit["stock"],audit)
    scores=defaultdict(list)
    events=defaultdict(list)
    identity=sha256()
    for r,past in joint.observations(rows):
        w,role=r["word"],r["role"]
        anchor=past[-1] if past else None
        probs=probabilities(fit,w,role,anchor,a,b)
        assert min(probs)>0 and max(probs)<1.
        logs=tuple(map(log2,probs))
        scores["FULL"].append(logs)
        if w not in fit["stock"]:
            scores["UNFAMILIAR"].append(logs)
            assert logs[2]<=logs[1]+1e-12
        if anchor is not None:
            panel="SEEN_PREDECESSOR" if (role,anchor) in fit["pairs"] else "UNSEEN_PREDECESSOR"
            scores[panel].append(logs)
            exact=probabilities(fit,anchor,role,anchor,a,b)
            events["ADJACENT_EXACT"].append([int(w==anchor),*exact])
        identity.update(encode([r["locus"],r["i"],role,w not in fit["stock"],
                                sha256(w.encode("ascii")).hexdigest()]))
        budget()
    by_page=defaultdict(list)
    for r in rows:
        by_page[r["page"]].append(r)
    for page_rows in by_page.values():
        for x,y,z in line.combinations_at_page(page_rows,audit):
            anchor,gap,last=x["word"],y["word"],z["word"]
            if joint.shape(anchor)==joint.shape(last) and joint.shape(gap)!=joint.shape(anchor):
                role=z["role"]
                for event,targets in (
                    ("INTERRUPTED_EXACT",(anchor,)),
                    ("INTERRUPTED_UNION",tuple(sorted({anchor,*variants(anchor)})))):
                    p,l=conditioned(fit,anchor,role,joint.shape(gap),targets,b,audit)
                    events[event].append([int(last in targets),0.,p,l])
            else:
                for event in EVENTS[1:]:
                    events[event].append([0,0.,0.,0.])
            budget()
    panels={k:dict(n=len(scores[k]),sums=[fsum(r[i] for r in scores[k]) for i in range(3)]) for k in PANELS}
    rates={k:dict(n=len(events[k]),observed=sum(r[0] for r in events[k]),
                  expected=[fsum(r[i+1] for r in events[k]) for i in range(3)]) for k in EVENTS}
    return dict(words=len(rows),panels=panels,events=rates,identity_sha256=identity.hexdigest())


def assess(book,panel,seed,audit):
    data={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["n"] for r in data.values())
    required,ng=PANELS[panel]
    ok=n>=required and len(data)>=ng
    tests={}
    for i,(name,a,b) in enumerate((("LEXICAL_SHAPE",2,1),("LEXICAL_FRESH",2,0),("SHAPE_FRESH",1,0))):
        vals={g:(r["sums"][a]-r["sums"][b])/r["n"] for g,r in data.items()}
        tests[name]=joint.memory.infer(vals,seed+i,audit,.02) if ok else dict(status="UNASSESSABLE")
    return dict(words=n,groups=len(data),tests=tests)


def rates(book,event,seed,audit):
    data={g:r["events"][event] for g,r in book.items() if r["events"][event]["n"]}
    n=sum(r["n"] for r in data.values())
    j=EVENTS.index(event)
    needed,ng=LIMITS[j]
    events=sum(r["observed"] for r in data.values())
    returns=(None if j==0 else sum(z["return_opportunities"] for z in book.values()))
    ready=n>=needed and len(data)>=ng and (j==0 or returns>=120)
    models={}
    for i,k in enumerate(MODELS if j==0 else MODELS[1:]):
        index=MODELS.index(k)
        vals={g:(r["observed"]-r["expected"][index])/r["n"] for g,r in data.items()}
        models[k]=joint.memory.infer(vals,seed+i,audit,MARGINS[j]) if ready else dict(status="UNASSESSABLE")
    return dict(windows=n,groups=len(data),return_opportunities=returns,observed=events,
                expected=[fsum(r["expected"][i] for r in data.values()) for i in range(3)],
                models=models)


def verdict(views):
    supported=all(v["panels"]["FULL"]["tests"][k]["status"]!="UNASSESSABLE"
                  for v in views.values() for k in ("LEXICAL_SHAPE","LEXICAL_FRESH"))
    if not supported:
        return "UNASSESSABLE"
    won=all(v["panels"]["FULL"]["tests"][k]["status"]=="POSITIVE"
            for v in views.values() for k in ("LEXICAL_SHAPE","LEXICAL_FRESH"))
    if not won:
        return "OPEN_OR_MIXED"
    guards=[]
    for v in views.values():
        novel=v["panels"]["UNFAMILIAR"]["tests"]["LEXICAL_SHAPE"]
        guards.append(novel["status"]!="UNASSESSABLE" and
                      min(novel["effect"]["range"][0],novel["effect"]["deletion"][0])>-.02)
        guards.extend(v["events"][k]["models"]["LEXICAL"]["status"]=="EQUIVALENT" for k in EVENTS)
    return "JOINT_ADEQUATE" if all(guards) else "PREDICTIVE_ONLY"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=joint.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,proofs={},{}
        for fold in range(5):
            reserved=(fold+1)%5
            train={g for g in groups if folds[g] not in (fold,reserved)}
            cal={g for g in groups if folds[g]==reserved}
            held={g for g in groups if folds[g]==fold}
            assert train and cal and held and len(train|cal|held)==len(train)+len(cal)+len(held)
            build=[r for r in rows if r["group"] in train]
            law=fit(build,audit,budget)
            choice=calibrate({g:groups[g] for g in cal},law,audit,budget)
            proofs[str(fold)]=dict(train=sorted(train),cal=sorted(cal),held=sorted(held),
                words=len(build),base=law["base"],choices=choice,
                adjacency_sha256=sha256(encode(sorted((r,w,sorted(c.items())) for (r,w),c in law["pairs"].items()))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            if not choice["support"]["passes"]:
                return dict(outcome="UNASSESSABLE_CALIBRATION",views={v:dict(fits=proofs)},
                            source_policy_counts=policy,protected_access=False)
            for g in sorted(held):
                record=group_record(groups[g],law,choice,audit,budget)
                record["return_opportunities"]=sum(joint.shape(a["word"])==joint.shape(c["word"])!=joint.shape(b["word"])
                    for page_rows in ([r for r in groups[g] if r["page"]==p]
                                      for p in sorted({r["page"] for r in groups[g]}))
                    for a,b,c in line.combinations_at_page(page_rows,audit))
                book[g]=record
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g))
        assert set(book)==set(groups)
        panels={p:assess(book,p,2190000+1000*vi+100*i,audit) for i,p in enumerate(PANELS)}
        diag={k:rates(book,k,2190500+1000*vi+50*i,audit) for i,k in enumerate(EVENTS)}
        if not owned:
            assert [diag[k]["windows"] for k in EVENTS[1:]]==[(4514,12121)[vi]]*2
        views[v]=dict(words=len(rows),fits=proofs,ledger=book,panels=panels,events=diag)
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

def qualify():
    from fractions import Fraction
    from itertools import product

    joint.qualify()
    words=("aid","aif","efgg","efgh")
    values=dict(zip(words,(.3,.2,.25,.25),strict=True))
    groups=defaultdict(list)
    for w in words:
        groups[joint.shape(w)].append(w)
    b={s:fsum(values[w] for w in ws) for s,ws in groups.items()}
    role="SECOND"
    counts={
        (role,"aid"):Counter(efgg=5,efgh=1),
        (role,"aif"):Counter(efgh=5,efgg=1),
        (role,"efgg"):Counter(aid=5,aif=1),
        (role,"efgh"):Counter(aif=5,aid=1)}
    shape_counts=defaultdict(Counter)
    outgoing=defaultdict(Counter)
    contexts=defaultdict(list)
    for (r,x),c in counts.items():
        contexts[r,joint.shape(x)].append(x)
        for w,n in c.items():
            outgoing[r,x][joint.shape(w)]+=n
            shape_counts[r,joint.shape(x)][joint.shape(w)]+=n
    fit=dict(q=lambda w,r:(values[w],b[joint.shape(w)]),stock=set(words),shapes=shape_counts,
             pairs=counts,totals=outgoing,contexts=contexts)
    checks=0
    for a,c in product((None,1,16,1024),repeat=2):
        for x in words:
            probabilities_all=[probabilities(fit,w,role,x,a,c) for w in words]
            assert all(abs(fsum(p[i] for p in probabilities_all)-1)<1e-12 for i in range(3))
            for target_shape in groups:
                assert abs(fsum(probabilities_all[j][1] for j,w in enumerate(words) if joint.shape(w)==target_shape)
                           -fsum(probabilities_all[j][2] for j,w in enumerate(words) if joint.shape(w)==target_shape))<1e-12
            for middle_shape,ms in groups.items():
                if middle_shape==joint.shape(x):
                    continue
                for selected in ((x,),tuple(groups[joint.shape(x)])):
                    for audit in (False,True):
                        _,pred=conditioned(fit,x,role,middle_shape,selected,c,audit)
                        pshape=fsum(probabilities(fit,m,role,x,a,c)[2] for m in ms)
                        direct=fsum(probabilities(fit,m,role,x,a,c)[2]*
                                    fsum(probabilities(fit,w,role,m,a,c)[2] for w in selected) for m in ms)
                        returning=fsum(probabilities(fit,m,role,x,a,c)[2]*
                                       fsum(probabilities(fit,w,role,m,a,c)[2] for w in groups[joint.shape(x)])
                                       for m in ms)
                        assert abs(pred-direct/returning)<1e-12
                        checks+=1
            checks+=1
    assert smooth(0,0,.3,None)==smooth(0,0,.3,1)==.3
    for strength in (None,1,16,1024):
        assert abs(smooth(0,30,.6,strength)-(0.6 if strength is None else strength*.6/(30+strength)))<1e-12
    return checks


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        checks=qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for row,split,folds in joint.owned_records():
                f.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        joint.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]!="UNASSESSABLE_CALIBRATION"
        z=base.readgz(out+"/producer.json.gz")
        assert all(len(v["fits"])==5 and all(s["choices"]["support"]["passes"] for s in v["fits"].values())
                   for v in z["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,finite_probability_checks=checks,
        checks=["normalized complete word kernels at identical entire shape processes",
                "exact two-step shape-conditioned spelling events versus finite direct products",
                "both complete source-schema fits, calibration menu and held score finalizers"]))
    print(out+"/qualification.json")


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
        joint.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
