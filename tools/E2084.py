"""Separate productive sign structure from explicit fitted word recognition."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2078 as reference

base,page,encode=reference.base,reference.page,reference.encode
bridge,markers,invented=reference.bridge,reference.markers,reference.invented
inventory,prior=reference.inventory,reference.prior
SOURCE,VIEWS=reference.SOURCE,reference.VIEWS
OUT="results/E2084"
REG="data/metadata/E2084_registration.json"
PROTOCOL="experiments/E2084_PRODUCTIVE_ASSIGNMENT_PROTOCOL.md"
CODE="tools/E2084.py"
HARD_SECONDS=240
TESTS=("FULL_FAIR","PRODUCTIVE_FAIR","FULL_PRODUCTIVE","FULL_BEGINNING","PRODUCTIVE_BEGINNING",
       "FULL_ENDING","PRODUCTIVE_ENDING","FULL_GAP","PRODUCTIVE_GAP")


def letter_probability(spec,word):
    q=prior.whole
    ids=[q.INDEX[c] for c in word]
    return float(spec["p0"][ids[0]])*prod(float(spec["trans"][a][b])
                                   for a,b in zip(ids,ids[1:]+[q.EOS],strict=True))


def productive_law(fit,audit):
    whole=prior.whole
    probability=prior.familiar.pair_probability
    specs={}
    custody={}
    for key,original in fit["base"].items():
        stationary=whole.absorbing(original["p0"],original["trans"],whole.SIGN,audit)
        mass=original["class_mass"]
        assert 0<stationary<1 and 0<mass<1
        pure=prior.familiar.swap.initialize(dict(p0=original["p0"],trans=original["trans"],
                                                    empirical={},mix=0.,cache={}))
        weights=((1-mass)/(1-stationary),mass/stationary)
        specs[key]=pure,weights
        assert not pure["empirical"] and not pure["empirical_widths"]
        assert abs(weights[0]*(1-stationary)+weights[1]*stationary-1)<1e-12
        custody[key]=dict(raw_class=stationary,common_class=mass,scale=list(weights))

    @lru_cache(maxsize=12000)
    def word_bits(w,role):
        pure,scales=specs[role]
        kind=whole.typed(w,audit)
        if audit:
            if kind:
                (left,right),width=kind
                r=float(pure["trans"][whole.SIGN,whole.SIGN])
                scaffold=letter_probability(pure,left+"i"+right)/(1-r)
                duration=prior.familiar.prior.duration_pmf("CLOCK",fit["clock"],width,True)[-1]
                result=scaffold*duration
            else:
                result=letter_probability(pure,w)
        else:
            result=probability(pure,fit["clock"],w,kind,False)[1]
        q=scales[int(bool(kind))]*result
        assert 0<q<=1
        return log2(q)

    return word_bits,custody


def page_pair(rows,widths,full,pure,audit,budget):
    first=reference.page_choices(rows,widths,full,audit,budget)
    control=reference.page_choices(rows,widths,pure,audit,budget)
    assert first["words"]==control["words"] and first["types"]==control["types"]
    merged=[]
    for a,b in zip(first["pairs"],control["pairs"],strict=True):
        assert a[:4]==b[:4]
        merged.append(a+b[4:])
    return dict(words=first["words"],types=first["types"],pairs=merged)


def measure(row,i):
    label,state,beg,end,full_odds,full_swap,full_gain,pure_odds,pure_swap,pure_gain=row
    return (full_gain,pure_gain,full_gain-pure_gain,beg*full_swap,beg*pure_swap,
            end*full_swap,end*pure_swap,(end-beg)*full_swap,(end-beg)*pure_swap)[i]


def assess(book,audit,seed):
    groups={g:[r for p in pages.values() for r in p["pairs"]] for g,pages in book.items()}
    groups={g:rows for g,rows in groups.items() if rows}
    n=sum(map(len,groups.values()))
    tests={}
    for i,k in enumerate(TESTS):
        def variable(row):
            if i<3:
                return row[1]=="LEGAL"
            item=(row[2],row[3],row[3]-row[2])
            return bool(item[(i-3)//2])
        moved={g:sum(variable(r) for r in rows) for g,rows in groups.items()}
        amount=sum(moved.values())
        count=sum(m>0 for m in moved.values())
        ok=n>=500 and len(groups)>=15 and amount>=50 and count>=10
        c=tests[k]=dict(status="UNASSESSABLE",support=dict(pairs=n,groups=len(groups),
                changing=amount,changed_groups=count,passes=ok))
        if ok:
            values={}
            for g,rows in groups.items():
                x=F(str(fsum(measure(r,i) for r in rows)))/len(rows)
                values[g]=[x-reference.EPS,x+reference.EPS]
            e=inventory.roles.statistic(values,seed+i,audit,reference.MARGIN)
            status=inventory.replacement.decision(e)
            e["conservative_bounds"]=[float(F(v)) for v in e["conservative_bounds"]]
            e["packing_guard"]=float(F(e["packing_guard"]))
            c.update(effect=e,status=status)
    return tests


def verdict(views):
    def accounts(k):
        return all(v[k+"_FAIR"]["status"]=="POSITIVE" and
                   v[k+"_BEGINNING"]["status"]=="EQUIVALENT" for v in views)
    if accounts("PRODUCTIVE"):
        return "PRODUCTIVE_ACCOUNTS"
    if accounts("FULL") and all(v["FULL_PRODUCTIVE"]["status"]=="POSITIVE" for v in views):
        return "FULL_ONLY_ACCOUNTS"
    if any(v[k]["status"]=="UNASSESSABLE" for v in views for k in TESTS[:5]):
        return "UNASSESSABLE"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        record=entries[v]
        canonical,inverse={},{}
        for r in record.values():
            bridge.remember(zip(r["tokens"],r["units"],strict=True),canonical,inverse)
        widths={w:(len(w),len(z)) for w,z in canonical.items()}
        rows=prior.whole.project(record,audit,budget)
        count=len(rows)
        if not owned:
            assert (len(record),count)==((682,5000),(1575,12676))[vi]
        grouped=defaultdict(lambda:defaultdict(list))
        for r in rows:
            grouped[r["fold"]][r["group"],r["page"]].append(r)
        ledger=defaultdict(dict)
        fits={}
        for k,queries in sorted(grouped.items()):
            train=[r for r in rows if r["fold"]!=k]
            fit,info=prior.fit(train,audit,budget)
            complete=reference.word_law(fit,audit)
            product,proof=productive_law(fit,audit)
            train_groups={r["group"] for r in train}
            held={g for g,p in queries}
            assert train_groups and held and not train_groups&held
            fits[str(k)]=dict(train=sorted(train_groups),held=sorted(held),slots=len(train),
                              productive=proof,full_fit=info)
            for (g,p),slots in sorted(queries.items()):
                budget()
                ledger[g][p]=page_pair(slots,widths,complete,product,audit,budget)
            checkpoint(dict(stage="FOLD_COMPLETE",view=v,fold=k,training_slots=len(train)))
        panel=assess(ledger,audit,2084000+vi*100)
        views[v]=dict(panels=panel,ledger=ledger,fit=fits,slots=count)
    return dict(outcome=verdict([r["panels"] for r in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    reference.qualify()
    q=prior.whole
    shared=dict(p0=[1/len(q.ALPHABET)]*len(q.ALPHABET),
                trans=[[1/(len(q.ALPHABET)+1)]*(len(q.ALPHABET)+1)]*len(q.ALPHABET))
    assert abs(letter_probability(shared,"a")-1/len(q.ALPHABET)/(len(q.ALPHABET)+1))<1e-14
    r=["x","LEGAL",-1,1,1.,1/3,log2(4/3),0.,.5,0.]
    assert measure(r,3)==-1/3 and measure(r,4)==-.5 and measure(r,8)==1
    assert verdict([assess({},False,1)]*2)=="UNASSESSABLE"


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
        assert all(v["panels"]["PRODUCTIVE_BEGINNING"]["support"]["passes"]
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["complete role assignment odds and fixed legal case counts",
            "productive pure chain direct audit, run class mass scaling and stock removal",
            "both full-size invented phases and output receipts"]))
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
