"""Predict the replacement sign given a fixed interrupted one-symbol site."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2090 as allocation, E2177 as context

floor=context.floor
SOURCE,VIEWS,HARD_SECONDS=floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers=floor.base,floor.page,floor.encode,floor.markers
OUT="results/E2178"
REG="data/metadata/E2178_registration.json"
PROTOCOL="experiments/E2178_FIXED_REPLACEMENT_SIGN_PROTOCOL.md"
CODE="tools/E2178.py"
MODELS=("POSITION","TYPED","GROUPED")
COMPARISONS=(("TYPED_OVER_POSITION",1,0),("GROUPED_OVER_POSITION",2,0),("GROUPED_OVER_TYPED",2,1))
PANELS,LIMITS,MARGIN=context.PANELS,context.LIMITS,context.MARGIN


def normalized(log_mass):
    anchor=max(log_mass)
    shifted=[2**(x-anchor) for x in log_mass]
    total=fsum(shifted)
    assert total>0
    probs=[x/total for x in shifted]
    assert all(x>0. for x in probs) and abs(fsum(probs)-1.)<1e-12
    return probs


def role_frequencies(rows,audit):
    pattern=defaultdict(Counter)
    if audit:
        by_role_length=defaultdict(list)
        for r in rows:
            by_role_length[r["role"],len(r["word"])].append(r["word"])
        for (role,width),words in by_role_length.items():
            for i,letters in enumerate(zip(*words,strict=True)):
                pattern[role,width,i]=Counter(letters)
    else:
        for r in rows:
            w=r["word"]
            for i,c in enumerate(w):
                pattern[r["role"],len(w),i][c]+=1
    digest=sha256(encode([(k,dict(sorted(v.items()))) for k,v in sorted(pattern.items())])).hexdigest()
    return pattern,dict(cells=len(pattern),sha256=digest)


def fit(rows,audit,budget):
    q,novel,info=allocation.fitted_laws(rows,floor.joint.CAP,audit,budget)
    assert allocation.MODELS[1:3]==("GROUP2","TYPED2")
    pos,position_proof=role_frequencies(rows,audit)
    known={r["word"] for r in rows}
    alphabet=tuple(sorted(floor.grouped.ALPHABET))

    @lru_cache(maxsize=4000)
    def table(anchor,role,site):
        forms=context.site_words(anchor,site,alphabet,audit)
        assert forms
        weight=pos.get((role,len(anchor),site),Counter())
        scores=[q(w,role)[0] for w in forms]
        counts=[weight[w[site]] for w in forms]
        context_weights=[[a[2] for a in scores],[a[1] for a in scores]]
        raw=[[log2(n+.5) for n in counts],*context_weights]
        probs=[normalized(lane) for lane in raw]
        assert all(len(x)==len(forms) for x in probs)
        proof=sha256(encode(forms)).hexdigest()
        budget()
        return forms,probs,counts,context_weights,proof

    def score(anchor,target,role,site):
        forms,probs,counts,context_weights,digest=table(anchor,role,site)
        index=forms.index(target)
        active=len(forms)>1 and any(max(p)-min(p)>1e-8 for p in zip(*probs,strict=True))
        return dict(site=site,width=len(anchor),candidate_count=len(forms),target_index=index,
            candidate_sha256=digest,position_counts=counts,context_log_weights=context_weights,
            word_bits=[log2(p[index]) for p in probs],active=active,
            unfamiliar=target not in known,
            fitting_seen_alternatives=sum(w in known for w in forms))
    proof=dict(position=position_proof,inventory_sha256=info["grouped_fit"]["inventory_hash"],
               stock_sha256=sha256(encode(sorted(known))).hexdigest(),novelty=novel)
    return score,proof


def assess(book,panel,seed,audit):
    all_groups={g:[r for p in pages.values() for r in p["rows"] if context.choose(r,panel)]
                for g,pages in book.items()}
    groups={g:r for g,r in all_groups.items() if r}
    slots=sum(map(len,groups.values()))
    ok=slots>=LIMITS[panel][0] and len(groups)>=LIMITS[panel][1]
    tests={}
    for j,(label,a,b) in enumerate(COMPARISONS):
        effects={g:fsum(r["word_bits"][a]-r["word_bits"][b] for r in rs)/len(rs)
                 for g,rs in groups.items()}
        tests[label]=floor.memory.infer(effects,seed+j,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=slots,groups=len(groups),passes=ok),comparisons=tests,
        widths=dict(Counter(x["width"] for rr in groups.values() for x in rr)),
        candidates=dict(Counter(x["candidate_count"] for rr in groups.values() for x in rr)))


def verdict(views):
    active=[v["panels"]["ACTIVE"] for v in views.values()]
    if any(not p["support"]["passes"] for p in active):
        return "UNASSESSABLE_ACTIVE"
    choices=[tuple(p["comparisons"][k]["status"] for k,_,_ in COMPARISONS) for p in active]
    if all(b==c=="POSITIVE" for _,b,c in choices):
        return "GROUPED_CONTEXT_WINS"
    if all(a=="POSITIVE" and c=="NEGATIVE" for a,_,c in choices):
        return "TYPED_CONTEXT_WINS"
    if all(a==b=="NEGATIVE" for a,b,_ in choices):
        return "POSITION_FREQUENCY_WINS"
    if all(a==b=="POSITIVE" for a,b,_ in choices):
        return "BOTH_CONTEXT_LAWS_GAIN"
    if all(x==("EQUIVALENT",)*3 for x in choices):
        return "PRACTICALLY_EQUIVALENT"
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    assert floor.grouped.prior.whole.prior.prefix.role.__module__=="tools.E1711"
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        groups=defaultdict(lambda:defaultdict(list))
        for r in rows:
            groups[r["group"]][r["page"]].append(r)
        book,fits={},{}
        for f in range(5):
            reserve=(f+1)%5
            train_groups={g for g in groups if folds[g] not in (f,reserve)}
            reserved={g for g in groups if folds[g]==reserve}
            held={g for g in groups if folds[g]==f}
            assert train_groups and reserved and held
            train=[r for r in rows if r["group"] in train_groups]
            score,proof=fit(train,audit,budget)
            fits[str(f)]=dict(train=sorted(train_groups),reserved=sorted(reserved),held=sorted(held),
                              train_words=len(train),proof=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f,groups=len(train_groups)))
            for g in sorted(held):
                book[g]={p:context.page_record(rs,score,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(book)==set(groups)
        count=Counter()
        for material in book.values():
            for p in material.values():
                count.update(p["counts"])
        if not owned:
            assert tuple(count[k] for k in ("windows","returns","exact","distinct"))==(
                ((4514,315,44,64),(12121,936,129,170))[i])
        panels={k:assess(book,k,2178000+1000*i+100*j,audit) for j,k in enumerate(PANELS)}
        views[v]=dict(words=len(rows),counts=dict(count),fits=fits,ledger=book,panels=panels)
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
    context.qualify()
    a=normalized([-1110.,-1111.,-1112.])
    assert max(abs(x-y) for x,y in zip(a,[4/7,2/7,1/7],strict=True))<1e-12
    assert normalized([1.,1.])==[.5,.5]
    rows=[dict(role="INTERIOR",word=w) for w in ("abq","acq","abq","qq","dc")]
    rows.append(dict(role="SECOND",word="avq"))
    first,proof=role_frequencies(rows,False)
    other,receipt=role_frequencies(rows,True)
    assert proof==receipt and first==other
    assert first["INTERIOR",3,1]=={"b":2,"c":1}


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in context.fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        data=base.readgz(folder+"/producer.json.gz")
        assert all(z["panels"]["ACTIVE"]["support"]["passes"] for z in data["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "closed-form normalized legal replacements at extreme log-probability scales",
        "independent fitting-fold role and position counts",
        "full owned paths with active replacement predictions and identical event geometry"]))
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
