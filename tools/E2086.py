"""Score full higher-order words with an identical exact stop-width law."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2085 as related, E1722 as width_reference

base,page,encode=related.base,related.page,related.encode
markers,inventory,prior,reference=related.markers,related.inventory,related.prior,related.reference
SOURCE,VIEWS=related.SOURCE,related.VIEWS
OUT="results/E2086"
REG="data/metadata/E2086_registration.json"
PROTOCOL="experiments/E2086_MATCHED_WIDTH_TRIGRAM_PROTOCOL.md"
CODE="tools/E2086.py"
HARD_SECONDS=240
MODELS=("BIGRAM","TRIGRAM","CAL_CLOCK")
CONTRASTS=((1,0),(1,2),(2,0))


def width_arrays(start,first,second,cap,audit):
    n=len(start)
    p=np.zeros((2,cap+1))
    if audit:
        one=first[:,n].copy()
        two=second[:,:,n].copy()
        for length in range(1,cap+1):
            p[:,length]=(start@one,start@two[n])
            one=first[:,:n]@one
            two=np.einsum("abc,bc->ab",second[:,:,:n],two[:n,:])
    else:
        one=start.copy()
        two=start[:,None]*second[n,:,:n]
        p[1,1]=start@second[n,:,n]
        for length in range(1,cap+1):
            p[0,length]=one@first[:,n]
            one=one@first[:,:n]
            if length>=2:
                p[1,length]=np.sum(two*second[:n,:,n])
                two=np.einsum("ab,abc->bc",two,second[:n,:,:n])
    assert p[:,1:].min()>0 and p.sum(axis=1).max()<1+1e-10
    return p


def transitions(rows,fit,audit):
    q=prior.whole
    n=q.EOS
    tables={k:np.zeros((n+1,n,n+1),np.int64) for k in fit["base"]}
    for r in rows:
        tape=[n,*(q.INDEX[c] for c in r["word"]),n]
        table=tables[r["role"]]
        if audit:
            for j in range(2,len(tape)):
                table[tape[j-2],tape[j-1],tape[j]]+=1
        else:
            for a,b,c in zip(tape,tape[1:],tape[2:]):
                table[a,b,c]+=1
    out={}
    for role,table in tables.items():
        t=fit["base"][role]["trans"]
        denom=table.sum(axis=2,keepdims=True)+20
        z=(table/denom)+(20/denom)*t[None,:,:] if audit else (table+20*t[None,:,:])/denom
        assert z.min()>0. and float(np.abs(z.sum(axis=2)-1).max())<1e-12
        out[role]=z
    return out


def fitted_laws(build,cap,audit,budget):
    fit,diag=prior.fit(build,audit,budget)
    tables=transitions(build,fit,audit)
    q=prior.whole
    check,proof=related.trigram_model(build,fit,audit)
    all_bits={}
    widths={}
    for role,spec in fit["base"].items():
        tri=tables[role]
        raw=width_arrays(spec["p0"],spec["trans"],tri,cap,audit)
        calibrated=width_reference.width_law(spec,fit["clock"],sorted(fit["stock"]),
                                    fit["cells"][role],fit["calibration"][role],cap,audit)[1]
        widths[role]=[raw[0].tolist(),raw[1].tolist(),calibrated.tolist()]

    @lru_cache(maxsize=20000)
    def bits(w,role):
        n=len(w)
        matrix=widths[role]
        shape=prior.whole.typed(w,audit)
        a=log2(related.prior_study.letter_probability(fit["base"][role],w))
        if audit:
            seq=[q.EOS,*(q.INDEX[c] for c in w),q.EOS]
            b=fsum([log2(fit["base"][role]["p0"][seq[1]]),
                    *(log2(tables[role][u,v,k]) for u,v,k in zip(seq,seq[1:],seq[2:]))])
            assert abs(b-check(w,role))<1e-9
        else:
            b=check(w,role)
        complete,novel=prior.familiar.probabilities(fit,dict(word=w,role=role,kind=shape),audit)
        match=log2(matrix[2][n])
        vals=(match+a-log2(matrix[0][n]),match+b-log2(matrix[1][n]),log2(complete[3]))
        assert all(v<=match+1e-9 for v in vals)
        return vals

    for role in fit["base"]:
        known=[bits(w,role) for w in sorted(fit["stock"])]
        mass=[1.-fsum(2**v[i] for v in known) for i in range(3)]
        assert all(0<x<1 for x in mass)
        all_bits[role]=mass
    return bits,fit["stock"],all_bits,dict(widths=widths,trigram=proof,full=diag,
                                      stock_types=len(fit["stock"]))


def score(rows,fits,budget):
    out=defaultdict(list)
    history={}
    for i,r in enumerate(rows):
        if i%256==0:
            budget()
        bits,stock,expected,_=fits[r["fold"]]
        word,role,p=(r[k] for k in ("word","role","page"))
        last=history.get((p,role))
        novel=int(word not in stock)
        repeat=None if last is None else int(last==word)
        p_repeat=None if last is None else [2**b for b in bits(last,role)]
        identity=sha256(encode([r["locus"],r["i"],word])).hexdigest()
        out[r["group"]].append([identity,novel,bits(word,role),expected[role],repeat,p_repeat])
        history[p,role]=word
    return dict(out)


def calibrated(ledger,at_repeat,audit,seed):
    if at_repeat:
        groups={g:[r for r in rows if r[4] is not None] for g,rows in ledger.items()}
        a,b=4,5
        tol=F(5,1000)
    else:
        groups=ledger
        a,b=1,3
        tol=F(5,100)
    groups={g:r for g,r in groups.items() if r}
    n=sum(map(len,groups.values()))
    ok=n>=500 and len(groups)>=20
    support=dict(slots=n,groups=len(groups),passes=ok)
    result={}
    for i,model in enumerate(MODELS):
        row=result[model]=dict(status="UNASSESSABLE")
        if ok:
            samples={}
            for g,r in groups.items():
                center=F(str(fsum(q[a]-q[b][i] for q in r)))/len(r)
                samples[g]=[center-reference.EPS,center+reference.EPS]
            row.update(estimate(samples,seed+i,audit,tol))
    return dict(support=support,tests=result)


def estimate(samples,seed,audit,margin):
    a=inventory.roles.statistic(samples,seed,audit,margin)
    decision=inventory.replacement.decision(a)
    a["conservative_bounds"]=[float(F(k)) for k in a["conservative_bounds"]]
    a["packing_guard"]=float(F(a["packing_guard"]))
    return dict(status=decision,effect=a)


def forecast(ledger,novel,audit,seed):
    groups={g:[r for r in rows if not novel or r[1]] for g,rows in ledger.items()}
    groups={g:z for g,z in groups.items() if z}
    n=sum(map(len,groups.values()))
    limit,minimum=(150,15) if novel else (1000,20)
    ok=n>=limit and len(groups)>=minimum
    out=dict(support=dict(slots=n,groups=len(groups),passes=ok),tests={})
    for i,(a,b) in enumerate(CONTRASTS):
        k=MODELS[a]+"_OVER_"+MODELS[b]
        r=out["tests"][k]=dict(status="UNASSESSABLE")
        if ok:
            values={}
            for g,rows in groups.items():
                z=F(str(fsum(row[2][a]-row[2][b] for row in rows)))/len(rows)
                values[g]=[z-reference.EPS,z+reference.EPS]
            r.update(estimate(values,seed+i,audit,reference.MARGIN))
    return out


def verdict(panels):
    states=[r["tests"][k]["status"] for r in panels
            for k in ("TRIGRAM_OVER_BIGRAM","TRIGRAM_OVER_CAL_CLOCK")]
    if states==["POSITIVE"]*4:
        return "MATCHED_WIDTH_TRIGRAM_ADVANTAGE"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=prior.whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
        groups={r["group"] for r in rows}
        fits={}
        receipts={}
        for key in sorted({r["fold"] for r in rows}):
            train=[r for r in rows if r["fold"]!=key]
            seen={r["group"] for r in train}
            held={g for g in groups if folds[g]==key}
            assert seen and held and not seen&held and seen|held==groups
            fits[key]=fitted_laws(train,cap,audit,budget)
            widths=fits[key][-1]
            receipts[str(key)]=dict(train=sorted(seen),held=sorted(held),train_slots=len(train),fit=widths)
            checkpoint(dict(stage="FIT_COMPLETE",view=v,fold=key,train_slots=len(train)))
        ledger=score(rows,fits,budget)
        seed=2086000+1000*vi
        views[v]=dict(full=forecast(ledger,False,audit,seed),
                      novel=forecast(ledger,True,audit,seed+100),
                      novelty=calibrated(ledger,False,audit,seed+200),
                      repeats=calibrated(ledger,True,audit,seed+300),
                      fits=receipts,ledger=ledger,slots=len(rows),max_width=cap)
    return dict(outcome=verdict([q["full"] for q in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    t=np.array([[.2,.3,.5],[.35,.3,.35]])
    start=np.array([.4,.6])
    tri=np.array([[[-.05,.2,.85],[.50,.2,.30]],
                  [[.20,.4,.4],[.25,.2,.55]],
                  [[.33,.2,.47],[.10,.1,.80]]])
    tri[0,0]=[.05,.2,.75]
    known=np.zeros((2,6))
    for n in range(1,6):
        for symbols in product(range(2),repeat=n):
            a=start[symbols[0]]*prod(t[u,v] for u,v in zip(symbols,(*symbols[1:],2),strict=True))
            tape=(2,*symbols,2)
            b=start[symbols[0]]*prod(tri[u,v,w] for u,v,w in zip(tape,tape[1:],tape[2:]))
            known[:,n]+=[a,b]
    for audit in (False,True):
        p=width_arrays(start,t,tri,5,audit)
        assert float(np.abs(p-known).max())<1e-13
    width_reference.qualify()
    assert verdict([forecast({},False,True,1)]*2)=="UNASSESSABLE"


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
                f.write(encode(r))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["full"]["support"]["passes"] and v["novel"]["support"]["passes"]
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact small-alphabet stopping distributions and E1722 width proof",
            "independent complete trigram scores, fixed widths and finite unfamiliar mass",
            "full-volume native-like phase contracts and absolute role-attributed readings"]))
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
