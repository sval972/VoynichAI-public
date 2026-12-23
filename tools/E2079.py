"""Matched-marginal exact and productive same-role reuse."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import exp, fsum, log, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2078 as ref

base,page,encode=ref.base,ref.page,ref.encode
markers,inventory,prior=ref.markers,ref.inventory,ref.prior
SOURCE,VIEWS=ref.SOURCE,ref.VIEWS
OUT="results/E2079"
REG="data/metadata/E2079_registration.json"
PROTOCOL="experiments/E2079_STATIONARY_EDGE_REUSE_PROTOCOL.md"
CODE="tools/E2079.py"
HARD_SECONDS=480
ALPHABET=prior.whole.ALPHABET
MODELS=("FRESH","COPY","BEGINNING","ENDING")
METRICS=("UNFAMILIAR","EXACT","BEGINNING","ENDING","ORDER")
TOLERANCES=(.05,.01,.005,.005,.005)
CONTRASTS=((2,0),(2,1),(2,3),(3,0),(3,1),(3,2))
DRAW_COUNT=39


def marker(w):
    return w[0]=="q",w[-1]=="y"


def positions(word,beginning):
    width=min(2,len(word))
    start=0 if beginning else len(word)-width
    return tuple(range(start,start+width))


def mutate(word,i,char):
    return word[:i]+char+word[i+1:]


def edge_indices(old,new):
    if len(old)!=len(new) or marker(old)!=marker(new):
        return ()
    return tuple(i for i,(a,b) in enumerate(zip(old,new,strict=True)) if a!=b)


def accept(old,new,role,law,audit):
    delta=min(0.,law(new,role)-law(old,role))
    return exp(delta*log(2.)) if audit else 2**delta


def transition(law,audit):
    @lru_cache(maxsize=24000)
    def stay(old,role,beginning):
        slots=positions(old,beginning)
        n=len(slots)*len(ALPHABET)
        if audit:
            valid=[]
            for i in slots:
                for c in ALPHABET:
                    new=mutate(old,i,c)
                    valid.append(1.-accept(old,new,role,law,True)
                                 if c!=old[i] and marker(new)==marker(old) else 1.)
            w=fsum(valid)/n
        else:
            allowed=(mutate(old,i,c) for i in slots for c in ALPHABET if c!=old[i])
            w=1.-fsum(accept(old,new,role,law,False) for new in allowed
                      if marker(new)==marker(old))/n
        assert 0<w<=1
        return w

    def probability(old,new,role,beginning,changed):
        if old==new:
            return stay(old,role,beginning)
        if len(changed)!=1:
            return 0.
        slots=positions(old,beginning)
        if changed[0] in slots:
            return accept(old,new,role,law,audit)/(len(slots)*len(ALPHABET))
        return 0.
    return probability


def score(rows,ctx,audit,budget):
    ledger=defaultdict(list)
    history={}
    for j,r in enumerate(rows):
        if j%300==0:
            budget()
        q=r["word"]
        role=r["role"]
        fit,law,kernel=ctx[r["fold"]]
        fresh=2**law(q,role)
        context=r["page"],role
        recent=history.get(context)
        e=[fresh]*4
        if recent is not None:
            ch=edge_indices(recent,q)
            eta=fit["eta"]
            carries=[float(recent==q),kernel(recent,q,role,True,ch),kernel(recent,q,role,False,ch)]
            e[1:]=[(1.-eta)*fresh+eta*k for k in carries]
        assert all(0<x<=1. for x in e)
        bits=[log2(x) for x in e]
        identity=sha256(encode([r["locus"],r["i"],q])).hexdigest()
        ledger[r["group"]].append([identity,recent is not None,q not in fit["stock"],bits])
        history[context]=q
    return dict(ledger)


def assess(ledger,audit,seed):
    out={}
    for k in ("FULL","UNFAMILIAR"):
        book={g:[row for row in q if row[2] or k=="FULL"] for g,q in ledger.items()}
        book={g:q for g,q in book.items() if q}
        active={g:sum(r[1] for r in q) for g,q in book.items()}
        n=sum(map(len,book.values()))
        groups=len(book)
        active_count=sum(active.values())
        active_groups=sum(z>0 for z in active.values())
        panels=dict(tests={},support=dict(words=n,groups=groups,active=active_count,
                                          active_groups=active_groups))
        ok=active_count>=500 and active_groups>=20
        for i,(a,b) in enumerate(CONTRASTS):
            test=panels["tests"][MODELS[a]+"_OVER_"+MODELS[b]]=dict(status="UNASSESSABLE")
            if ok:
                vals={}
                for g,q in book.items():
                    center=F(str(fsum(row[3][a]-row[3][b] for row in q)))/len(q)
                    vals[g]=[center-ref.EPS,center+ref.EPS]
                est=inventory.roles.statistic(vals,seed+(20 if k=="UNFAMILIAR" else 0)+i,audit,ref.MARGIN)
                status=inventory.replacement.decision(est)
                est["conservative_bounds"]=[float(F(q)) for q in est["conservative_bounds"]]
                est["packing_guard"]=float(F(est["packing_guard"]))
                test.update(status=status,effect=est)
        out[k]=panels
    return out


def fresh_word(fit,role,rng):
    c=int(rng.random()<fit["base"][role]["class_mass"])
    novel=rng.random()<fit["calibration"][role][c]["unseen"]
    if novel:
        word,attempt=prior.familiar.draw_unseen(fit,role,c,c,rng)
    else:
        cell=fit["cells"][role][c]
        word=cell["words"][prior.whole.choose(cell["cdf"][c],rng)]
        attempt=0
    assert bool(prior.whole.typed(word))==bool(c) and (word not in fit["stock"])==novel
    return word,attempt


def simulate(rows,ctx,audit,seed,budget):
    fresh_rng,memory_rng,edge_rng,letter_rng,accept_rng=[Random(seed+i) for i in range(5)]
    history={}
    tapes=[[] for _ in MODELS]
    attempts=0
    for j,r in enumerate(rows):
        if j%500==0:
            budget()
        role=r["role"]
        k=(r["page"],role)
        fit,law,_=ctx[r["fold"]]
        q,steps=fresh_word(fit,role,fresh_rng)
        attempts=max(attempts,steps)
        old=history.get(k)
        draw=memory_rng.random()
        prop=edge_rng.randrange(2)
        char=ALPHABET[letter_rng.randrange(len(ALPHABET))]
        u=accept_rng.random()
        words=[q]*4
        if old and draw<fit["eta"]:
            words[1]=old[1]
            for i,b in ((2,True),(3,False)):
                donor=old[i]
                sites=positions(donor,b)
                candidate=mutate(donor,sites[prop%len(sites)],char)
                words[i]=donor
                if candidate!=donor and marker(candidate)==marker(donor) and u<accept(donor,candidate,role,law,audit):
                    words[i]=candidate
        for tape,word in zip(tapes,words,strict=True):
            tape.append(word)
        history[k]=words
    return tapes,attempts


def near(a,b,audit):
    if len(a)!=len(b) or len(a)<5 or marker(a)!=marker(b):
        return 0
    if audit:
        changed=edge_indices(a,b)
        if len(changed)==1:
            i=changed[0]
            return int(i<2)+2*int(i>=len(b)-2)
        return 0
    if sum(x!=y for x,y in zip(a[:2],b[:2],strict=True))==1 and a[2:]==b[2:]:
        return 1
    if sum(x!=y for x,y in zip(a[-2:],b[-2:],strict=True))==1 and a[:-2]==b[:-2]:
        return 2
    return 0


def measure(rows,words,ctx,audit):
    ledger=defaultdict(lambda:[0]*8)
    history=defaultdict(lambda:deque(maxlen=2))
    for r,w in zip(rows,words,strict=True):
        stock=ctx[r["fold"]][0]["stock"]
        z=ledger[r["group"]]
        past=history[r["page"],r["role"]]
        z[0]+=1
        z[1]+=int(w not in stock)
        if past:
            first=near(past[-1],w,audit)
            z[2]+=1
            z[3]+=int(past[-1]==w)
            z[4]+=int(first==1)
            z[5]+=int(first==2)
            if len(past)==2:
                second=near(past[0],w,audit)
                z[6]+=1
                z[7]+=int(bool(first))-int(bool(second))
        past.append(w)
    return dict(ledger)


def metrics(counts):
    indices=((1,0),(3,2),(4,2),(5,2),(7,6))
    answer=[]
    for a,b in indices:
        x=[r[a]/r[b] for r in counts.values() if r[b]]
        answer.append(fsum(x)/len(x) if x else None)
    return answer


def adequacy(observed,simulation):
    support=dict(near_slots=sum(c[2] for c in observed.values()),near_groups=sum(c[2]>0 for c in observed.values()),
        farther_slots=sum(c[6] for c in observed.values()),farther_groups=sum(c[6]>0 for c in observed.values()),
        near_events=sum(c[4]+c[5] for c in observed.values()),event_groups=sum(c[4]+c[5]>0 for c in observed.values()))
    good=(min(support["near_slots"],support["farther_slots"])>=500 and
          min(support["near_groups"],support["farther_groups"])>=20 and
          support["near_events"]>=35 and support["event_groups"]>=10)
    obs=metrics(observed)
    checks={}
    for name,experiments in simulation.items():
        assert len(experiments)==DRAW_COUNT
        values=[metrics(z) for z in experiments]
        grid=checks[name]={}
        for j,key in enumerate(METRICS):
            seq=[x[j] for x in values]
            lo,mid,hi=min(seq),median(seq),max(seq)
            o=obs[j]
            ok=good and lo<=o<=hi and abs(o-mid)<=TOLERANCES[j]
            grid[key]=dict(observed=o,range=[lo,hi],median=mid,passes=ok)
    return dict(checks=checks,support=support|dict(passes=good))


def verdict(views):
    if any(not v["simulation_checks"]["support"]["passes"] for v in views):
        return "UNASSESSABLE_GENERATION"
    fits={m:all(all(z["passes"] for z in v["simulation_checks"]["checks"][m].values())
                for v in views) for m in MODELS}
    if not any(fits.values()):
        return "JOINT_GENERATION_MISMATCH"
    for axis in MODELS[2:]:
        if fits[axis] and all(all(z["status"]=="POSITIVE" for k,z in v["forecast"]["FULL"]["tests"].items()
                                  if k.startswith(axis+"_OVER_")) for v in views):
            return axis+"_JOINT_WINNER"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=prior.whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[vi]
        ctx={}
        receipts={}
        for k in sorted({r["fold"] for r in rows}):
            data=[r for r in rows if r["fold"]!=k]
            f,diagnostic=prior.fit(data,audit,budget)
            law=ref.word_law(f,audit)
            ctx[k]=f,law,transition(law,audit)
            fit_groups={r["group"] for r in data}
            held={r["group"] for r in rows if r["fold"]==k}
            assert fit_groups and held and not fit_groups&held
            receipts[str(k)]=dict(fit_groups=sorted(fit_groups),held_groups=sorted(held),
                                  fit_rows=len(data),fit=diagnostic)
            checkpoint(dict(stage="FOLD_FIT",view=v,fold=k))
        scores=score(rows,ctx,audit,budget)
        forecasts=assess(scores,audit,2079000+vi*100)
        actual=measure(rows,[r["word"] for r in rows],ctx,audit)
        results={m:[] for m in MODELS}
        max_attempts=0
        checksums=[]
        for j in range(DRAW_COUNT):
            streams,attempts=simulate(rows,ctx,audit,20790000+10000*vi+100*j,budget)
            max_attempts=max(max_attempts,attempts)
            checksums.append([sha256(encode(s)).hexdigest() for s in streams])
            for m,tape in zip(MODELS,streams,strict=True):
                choice=measure(rows,tape,ctx,audit)
                assert choice.keys()==actual.keys()
                assert all(tuple(q[i] for i in (0,2,6))==tuple(actual[g][i] for i in (0,2,6))
                           for g,q in choice.items())
                results[m].append(choice)
            checkpoint(dict(stage="DRAW_COMPLETE",view=v,draw=j+1))
        sims=adequacy(actual,results)
        views[v]=dict(forecast=forecasts,simulation_checks=sims,result_rows=scores,
                      measured=actual,model_draws=results,fit=receipts,draw_sha256=checksums,
                      max_attempts=max_attempts)
    return dict(outcome=verdict(list(views.values())),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    weights={"abcde":.1,"xbcde":.3,"abcdy":.5}
    law=lambda w,r:log2(weights.get(w,.005))
    for audit in (False,True):
        k=transition(law,audit)
        for b in (False,True):
            for word in weights:
                candidates={word}|{mutate(word,i,c) for i in positions(word,b) for c in ALPHABET}
                terms={new:k(word,new,0,b,edge_indices(word,new)) for new in candidates}
                assert abs(fsum(terms.values())-1)<1e-14
                assert terms[word]>0
                for new,p in terms.items():
                    reverse=k(new,word,0,b,edge_indices(new,word))
                    assert abs(2**law(word,0)*p-2**law(new,0)*reverse)<1e-14
        assert near("abcde","xbcde",audit)==1
        assert near("abcde","abcdf",audit)==2
        assert near("abcde","abcdy",audit)==0 and near("abcd","xbcd",audit)==0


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
        assert len(encode(result)) < 8 * 1024**2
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
                rank=int(r["locus_id"].rsplit(".",1)[1])
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                word=("abcde","fbcde","abcde","abcdg")[(rank-1)%4]
                tokens[1]=word
                units[1]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                spans[1]=[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units[1])]
                f.write(encode(r|dict(tokens=tokens,units=units,spans=spans)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        for v in result["views"].values():
            assert v["forecast"]["FULL"]["support"]["active_groups"]>=20
            assert all(len(q)==DRAW_COUNT for q in v["model_draws"].values())
            assert v["simulation_checks"]["support"]["passes"]
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["stationary kernel mass, same role and matched marker control",
            "exact and one-edit directional cases, 39 frozen complete word draws per law",
            "two full-volume 5000/12676 invented paths with audited probability and uncertainty"]))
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
