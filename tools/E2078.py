"""Test complete spelling odds on two legal edge-bundle assignments."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import exp, fsum, isfinite, log, log1p, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2077 as exchange, E1740 as prior

base,page,encode=exchange.base,exchange.page,exchange.encode
bridge,markers,invented=exchange.bridge,exchange.markers,exchange.invented
inventory=exchange.inventory
SOURCE,VIEWS=exchange.SOURCE,exchange.VIEWS
OUT="results/E2078"
REG="data/metadata/E2078_registration.json"
PROTOCOL="experiments/E2078_GLOBAL_SPELLING_EDGE_ORBIT_PROTOCOL.md"
CODE="tools/E2078.py"
HARD_SECONDS=240
MARGIN=F(2,100)
EPS=F(1,10**9)
TESTS=("FAIR_BEGINNING","GLOBAL_BEGINNING","FAIR_ENDING","GLOBAL_ENDING","FAIR_GAP","GLOBAL_GAP","LOG_GAIN")


def probability(delta,audit):
    if audit:
        log_ratio=delta*log(2)
        z=exp(-abs(log_ratio))
        swap=z/(1+z) if delta>=0 else 1/(1+z)
        gain=1-(max(0.,-log_ratio)+log1p(z))/log(2)
    else:
        z=2**(-abs(delta))
        swap=z/(1+z) if delta>=0 else 1/(1+z)
        gain=1-max(0.,-delta)-log2(1+z)
    assert isfinite(gain) and gain<=1 and 0<=swap<=1
    return swap,gain


def arrangement(a,b,x,y,roles,law,audit):
    if audit:
        s,t=(fsum(law(q,r) for word,q in zip((a,b),order,strict=True)
                  for r,n in roles[word].items() for _ in range(n)) for order in ((a,b),(x,y)))
        return s-t
    return fsum(n*(law(w,r)-law(new,r))
                for w,new in ((a,x),(b,y)) for r,n in roles[w].items())


def word_law(fit,audit):
    @lru_cache(maxsize=12000)
    def word_bits(word,role):
        r=dict(word=word,role=role,kind=prior.whole.typed(word,audit))
        q,_=prior.familiar.probabilities(fit,r,audit)
        assert 0<q[3]<=1
        return log2(q[3])
    return word_bits


def page_choices(rows,widths,law,audit,budget):
    words=defaultdict(Counter)
    for r in rows:
        words[r["word"]][r["role"]]+=1
    known=set(words)
    families=defaultdict(set)
    groups=defaultdict(list)
    for w in sorted(words):
        shape=(*widths[w],w.startswith("q"),w.endswith("y"))
        families[shape].add(w)
        if min(shape[:2])>=5:
            groups[shape,words[w].total()].append(w)
    ledger=[]
    for key,stock in sorted(groups.items()):
        block=families[key[0]]
        packed=block if audit else [Counter(exchange.fragments(w)[i] for w in block) for i in range(2)]
        for k,(a,b) in enumerate(combinations(stock,2)):
            if k%128==0:
                budget()
            flag,x,y=exchange.exchange(a,b,known)
            token=sha256(encode([key,a,b])).hexdigest()
            if flag=="LEGAL":
                u,v=exchange.changes(a,b,x,y,packed,audit)
                odds=arrangement(a,b,x,y,words,law,audit)
                swap,gain=probability(odds,audit)
                assert -2<=u<=2 and -2<=v<=2
            else:
                u=v=0
                odds=swap=gain=0.
            ledger.append([token,flag,u,v,odds,swap,gain])
    return dict(words=len(rows),types=len(words),pairs=ledger)


def exposure(r,i):
    _,_,u,v,_,p,gain=r
    return (u*.5,u*p,v*.5,v*p,(v-u)*.5,(v-u)*p,gain)[i]


def assess(book,audit,seed):
    by_group={g:[r for p in z.values() for r in p["pairs"]] for g,z in book.items()}
    by_group={g:r for g,r in by_group.items() if r}
    pairs=sum(map(len,by_group.values()))
    n=len(by_group)
    cases=Counter(r[1] for q in by_group.values() for r in q)
    tests={}
    for i,k in enumerate(TESTS):
        def responds(r):
            return bool((r[2],r[3],r[3]-r[2])[i//2]) if i<6 else r[1]=="LEGAL"
        mobile={g:sum(responds(r) for r in q) for g,q in by_group.items()}
        moved=sum(mobile.values())
        groups=sum(z>0 for z in mobile.values())
        ok=pairs>=500 and n>=15 and moved>=50 and groups>=10
        test=tests[k]=dict(status="UNASSESSABLE",
            support=dict(pairs=pairs,groups=n,changed=moved,changed_groups=groups,passes=ok))
        if ok:
            vals={}
            for g,q in by_group.items():
                avg=F(str(fsum(exposure(r,i) for r in q)))/len(q)
                vals[g]=[avg-EPS,avg+EPS]
            est=inventory.roles.statistic(vals,seed+i,audit,MARGIN)
            status=inventory.replacement.decision(est)
            est["conservative_bounds"]=[float(F(q)) for q in est["conservative_bounds"]]
            est["packing_guard"]=float(F(est["packing_guard"]))
            test.update(effect=est,status=status)
    return dict(total=pairs,groups=n,cases=dict(cases),tests=tests)


def verdict(panels):
    main=[t["tests"]["GLOBAL_BEGINNING"]["status"] for t in panels]
    fair=[t["tests"]["FAIR_BEGINNING"]["status"] for t in panels]
    log_score=[t["tests"]["LOG_GAIN"]["status"] for t in panels]
    if main==["NEGATIVE"]*2:
        return "RESIDUAL_ASSOCIATION"
    if main==["EQUIVALENT"]*2 and fair==["NEGATIVE"]*2 and log_score==["POSITIVE"]*2:
        return "GLOBAL_BENCHMARK_ACCOUNTS"
    return "UNASSESSABLE" if "UNASSESSABLE" in main else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        records=entries[v]
        canonical,inverse={},{}
        for row in records.values():
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
        widths={w:(len(w),len(z)) for w,z in canonical.items()}
        rows=prior.whole.project(records,audit,budget)
        if not owned:
            assert (len(records),len(rows))==((682,5000),(1575,12676))[vi]
        book=defaultdict(lambda:defaultdict(list))
        for r in rows:
            book[r["fold"]][r["group"],r["page"]].append(r)
        fits={}
        ledger=defaultdict(dict)
        for k,queries in sorted(book.items()):
            train=[r for r in rows if r["fold"]!=k]
            fit,diagnostic=prior.fit(train,audit,budget)
            held={g for g,_ in queries}
            seen={r["group"] for r in train}
            assert held and seen and not held&seen
            fits[str(k)]=dict(diagnostic=diagnostic,train_groups=sorted(seen),held_groups=sorted(held),
                              train_words=len(train),stock=len(fit["stock"]))
            checkpoint(dict(stage="FOLD_COMPLETE",view=v,fold=k,train_words=len(train)))
            law=word_law(fit,audit)
            for (g,p),page_rows in sorted(queries.items()):
                ledger[g][p]=page_choices(page_rows,widths,law,audit,budget)
                checkpoint(dict(stage="PAGE_COMPLETE",view=v,group=g,page=p,pairs=len(ledger[g][p]["pairs"])))
            law.cache_clear()
        views[v]=dict(strict_lines=len(records),scored_slots=len(rows),fits=fits,ledger=ledger,
                      panel=assess(ledger,audit,2078000+vi*100))
    return dict(outcome=verdict([z["panel"] for z in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    roles={"a":{0:2,1:1},"b":{0:1,1:2}}
    table={("a",0):-2.,("a",1):-3.,("b",0):-3.,("b",1):-4.,
           ("x",0):-4.,("x",1):-2.,("y",0):-3.,("y",1):-4.}
    score=lambda w,r:table[w,r]
    for audit in (False,True):
        d=arrangement("a","b","x","y",roles,score,audit)
        assert d==3 and probability(0,audit)==(.5,0.)
        p,g=probability(d,audit)
        assert abs(p-1/9)<1e-14 and abs(g-log2(16/9))<1e-14
        assert abs(sum(probability(k,audit)[0] for k in (d,-d))-1)<1e-14
        assert probability(-4096,audit)==(1.,-4095.)
        assert probability(4096,audit)==(0.,1.)
    assert verdict([assess({},True,1)]*2)=="UNASSESSABLE"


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
        choices=("aacxx","bbdvv","ddcxx","liwkk","momnn","njbmm","pzrww",
                 "bbzxx","ccdmm","ddzxx","fiwkk","ramjj","sjbrr","czrgg",
                 "aasxx","bbtvv","ddsxx","lfwkk","fomnn","nbbmm","izrww")
        alphabet={c:"A"+"123456789abcdefghijklmnopq"[i] for i,c in enumerate("abcdefghijklmnopqrstuvwxyz")}
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                rank=int(r["locus_id"].rsplit(".",1)[1])
                if rank>3:
                    continue
                words=list(choices[(rank-1)*7:rank*7])
                units=[[alphabet[c] for c in w] for w in words]
                spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
                f.write(encode(r|dict(tokens=words,units=units,spans=spans,
                                   source_line_start=rank,source_line_end=rank)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panel"]["tests"]["GLOBAL_BEGINNING"]["support"]["passes"]
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["role-weighted products, complement normalization and finite extreme odds",
            "old exact exchange laws and fixed-candidate disposition",
            "full qualified off-fold complete spelling fits and normal paths"]))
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
