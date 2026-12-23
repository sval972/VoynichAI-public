"""Predict flanking-sign assignments around repeated complete middle words."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2053 as packing, E2037 as invented, E2061 as pairing

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2064"
REG = "data/metadata/E2064_registration.json"
PROTOCOL = "experiments/E2064_REPEATED_FOCAL_BRIDGE_PROTOCOL.md"
CODE = "tools/E2064.py"
HARD_SECONDS = 240
ALPHA = 16
ESTIMATORS = ("BASE","BRIDGE","FOCAL")
CONTRASTS = (("BRIDGE_BASE",1,0),("FOCAL_BASE",2,0),("FOCAL_BRIDGE",2,1))
GRID = 10**30



def observe(windows,form):
    return Counter((s,mid,form[left][-1],form[right][0]) for _,_,s,left,mid,right in windows)


class Forecast:
    def __init__(self,tally):
        self.pool=Counter()
        self.shape=defaultdict(Counter)
        self.focal=defaultdict(Counter)
        self.side=defaultdict(Counter)
        self.join=defaultdict(Counter)
        self.left_vocabulary={""}
        self.right_vocabulary={""}
        for (s,mid,left,right),n in tally.items():
            self.pool[right]+=n
            self.shape[s][right]+=n
            self.focal[s,mid][right]+=n
            self.side[s,left][right]+=n
            self.join[s,mid,left][right]+=n
            self.left_vocabulary.add(left)
            self.right_vocabulary.add(right)
        self.pool_total=self.pool.total()+len(self.right_vocabulary)
        self.totals=[{k:c.total() for k,c in x.items()}
                     for x in (self.shape,self.focal,self.side)]
        self.profiles={}

    def profile(self,state,mid,left):
        left=left if left in self.left_vocabulary else ""
        key=(state,mid,left)
        if key in self.profiles:
            return self.profiles[key]
        shape,focal,side,join=(self.shape.get(state,{}),self.focal.get((state,mid),{}),
                              self.side.get((state,left),{}),self.join.get(key,{}))
        ns,nf,nl=(p.get(k,0) for p,k in
                  zip(self.totals,(state,(state,mid),(state,left)),strict=True))
        base,bridge={},{}
        for right in sorted(self.right_vocabulary):
            prior=(shape.get(right,0)+ALPHA*F(self.pool[right]+1,self.pool_total))/(ns+ALPHA)
            central=(focal.get(right,0)+ALPHA*prior)/(nf+ALPHA)
            across=(side.get(right,0)+ALPHA*prior)/(nl+ALPHA)
            base[right]=central
            bridge[right]=central*across/prior
        norm=sum(bridge.values())
        focus={r:join.get(r,0)+ALPHA*x/norm for r,x in bridge.items()} if join else bridge
        result=(base,bridge,focus)
        self.profiles[key]=result
        return result

    def score(self,u,v,form,audit):
        _,_,su,lu,mid,ru=u
        _,_,sv,lv,same_mid,rv=v
        assert same_mid==mid
        lr,rr=form[ru][0],form[rv][0]
        lr=lr if lr in self.right_vocabulary else ""
        rr=rr if rr in self.right_vocabulary else ""
        left=self.profile(su,mid,form[lu][-1])
        right=self.profile(sv,mid,form[lv][-1])
        result=[]
        for l,r in zip(left,right,strict=True):
            if audit:
                ratio=(l[rr]/l[lr])*(r[lr]/r[rr])
                p=1/(1+ratio)
            else:
                obs=l[lr]*r[rr]
                alt=l[rr]*r[lr]
                p=obs/(obs+alt)
            result.append(round(GRID*p))
        return result


def read_windows(entries,widths,budget):
    groups=defaultdict(lambda:defaultdict(list))
    for loc,row in sorted(entries.items()):
        words=row["tokens"]
        n=len(words)
        book=groups[row["group"]][row["page"]]
        for i,(a,b,c) in enumerate(zip(words,words[1:],words[2:]),1):
            k=(pairing.role(i-1,n),pairing.role(i+1,n),widths[a],widths[b],widths[c],4*i//n)
            book.append((loc,i,k,a,b,c))
        budget()
    return groups


def page_queries(p,windows,forms,models,audit,budget):
    cells=defaultdict(list)
    for w in windows:
        k=w[2]
        criteria=(w[4],k[0],k[1],k[4],k[5])
        cells[criteria].append(w)
    pairs=[]
    counts=Counter(windows=len(windows))
    for z in cells.values():
        for u,v in combinations(z,2):
            if u[0]==v[0]:
                counts["same_line"]+=1
                continue
            if any(form[u[5]][0]==form[v[5]][0] for form in forms):
                counts["tied_start"]+=1
                continue
            counts["queries"]+=1
            tag=sha256(encode([p,u[:2],v[:2]])).hexdigest()
            rows=[model.score(u,v,form,audit) for model,form in zip(models,forms,strict=True)]
            pairs.append([tag,rows])
        budget()
    return dict(sorted(counts.items())),pairs


def assess(ledger,axis,audit,seed):
    groups={g:[(ps[axis],len(ids)) for ps,ids in row["patterns"]]
            for g,row in ledger.items() if row["patterns"]}
    totals={g:sum(n for _,n in rows) for g,rows in groups.items()}
    support=dict(queries=sum(totals.values()),groups=len(groups))
    contrasts={}
    for i,(name,left,right) in enumerate(CONTRASTS):
        response={g:sum(n for p,n in rows if p[left]!=p[right]) for g,rows in groups.items()}
        n=sum(response.values())
        rg=sum(k>0 for k in response.values())
        passes=support["queries"]>=80 and support["groups"]>=15 and n>=40 and rg>=12
        test=contrasts[name]=dict(status="UNASSESSABLE",support=support|
                                 dict(changed=n,changed_groups=rg,passes=passes))
        if passes:
            values={g:packing.pack(F(fsum(n*log2(p[left]/p[right]) for p,n in rows)/totals[g]))
                    for g,rows in groups.items()}
            effect=inventory.roles.statistic(values,seed+i,audit,F(1,100))
            test.update(effect=effect,status=inventory.replacement.decision(effect))
    means={k:fsum(fsum(n*log2(p[i]/GRID) for p,n in rows)/totals[g]
                  for g,rows in groups.items())/len(groups)
           for i,k in enumerate(ESTIMATORS)} if groups else {}
    return dict(roster=support,contrasts=contrasts,mean_log_scores=means)


def verdict(panels):
    bridge=[p["contrasts"]["BRIDGE_BASE"]["status"] for p in panels]
    focus=[(p["contrasts"]["FOCAL_BASE"]["status"],p["contrasts"]["FOCAL_BRIDGE"]["status"])
           for p in panels]
    if all(a==b=="POSITIVE" for a,b in focus):
        return "FOCAL_CONDITIONED_BRIDGE"
    if all(x=="POSITIVE" for x in bridge):
        return "GENERAL_BRIDGE"
    return "UNASSESSABLE" if "UNASSESSABLE" in bridge else "OPEN"


def held(groups,folds,forms,audit,budget,checkpoint,view):
    ledger={}
    binding={}
    if audit:
        all_windows=[r for book in groups.values() for p in book.values() for r in p]
        full=[observe(all_windows,form) for form in forms]
    for fold in sorted({folds[g] for g in groups}):
        fit=[g for g in sorted(groups) if folds[g]!=fold]
        seen=[g for g in sorted(groups) if folds[g]==fold]
        rows=[r for g in (seen if audit else fit) for p in groups[g].values() for r in p]
        fits=[observe(rows,form) for form in forms]
        if audit:
            original=fits
            fits=[a-b for a,b in zip(full,original,strict=True)]
            assert all(a.total()==b.total()+c.total() for a,b,c in zip(full,original,fits,strict=True))
        binding[str(fold)]=dict(training=fit,held=seen,
              fit_sha=sha256(encode([sorted(t.items()) for t in fits])).hexdigest())
        models=[Forecast(tally) for tally in fits]
        for g in seen:
            counts=Counter()
            patterns=defaultdict(list)
            for p,w in sorted(groups[g].items()):
                c,qs=page_queries(p,w,forms,models,audit,budget)
                counts.update(c)
                for identity,probs in qs:
                    patterns[tuple(map(tuple,probs))].append(identity)
            assert counts["queries"]==sum(map(len,patterns.values()))
            ledger[g]=dict(counts=dict(sorted(counts.items())),patterns=sorted(patterns.items()))
            checkpoint(dict(stage="GROUP_COMPLETE",view=view,fold=fold,group=g,scored=counts["queries"]))
    return ledger,binding


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        for row in entries[v].values():
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
        forms=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        nwords=sum(len(row["tokens"]) for row in entries[v].values())
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        groups=read_windows(entries[v],widths,budget)
        ledger,binding=held(groups,folds,forms,audit,budget,checkpoint,v)
        assert sum(row["counts"]["windows"] for row in ledger.values())==nwords-2*len(entries[v])
        panels={m:assess(ledger,i,audit,2064000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(ledger=ledger,panels=panels,bindings=binding,
                      strict_words=nwords,strict_lines=len(entries[v]))
    return dict(outcome=verdict([p for d in views.values() for p in d["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    state=(1,1,(2,2),(2,2),(2,2),1)
    form={x:tuple(x) for x in ("ux","vy","aa","bb","cw","dz")}
    u=("u",2,state,"ux","aa","cw")
    v=("v",2,state,"vy","aa","dz")
    law=Forecast(Counter({(state,"aa","x","c"):20,(state,"aa","y","d"):20,
                          (state,"bb","x","d"):20,(state,"bb","y","c"):20}))
    a=law.score(u,v,form,False)
    assert a==law.score(u,v,form,True) and a[0]==a[1]==GRID//2 and a[2]>GRID//2
    swapped=(u[:5]+(v[5],),v[:5]+(u[5],))
    assert all(x+y==GRID for x,y in zip(a,law.score(*swapped,form,True),strict=True))
    generic=Forecast(Counter({(state,"aa","x","c"):20,(state,"aa","y","d"):20,
                              (state,"bb","x","c"):20,(state,"bb","y","d"):20}))
    assert generic.score(u,v,form,False)[1]>GRID//2
    assert [GRID//2]*3==Forecast(Counter()).score(u,v,form,False)
    assert assess({},0,False,2064000)["contrasts"]["BRIDGE_BASE"]["status"]=="UNASSESSABLE"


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
            for r,split,folds in invented.fixture():
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                _,line=r["locus_id"].rsplit(".",1)
                n=int(line)
                middle="aba" if (n-1)//2%2==0 else "efe"
                left="ax" if n%2 else "by"
                right="cu" if bool(n%2)==(middle=="aba") else "dv"
                for i,word in enumerate(("pq","uv",left,middle,right,"rs","tw")):
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="FOCAL_CONDITIONED_BRIDGE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact alternative reversal, neutral and pooled sign effects",
                "opposed focal-specific effects with same pooled association",
                "complete normal-path invented archive passes and real receipt"]))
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
