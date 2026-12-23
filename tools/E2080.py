"""Test an exact three-lag consequence of scalar same-role retention."""
from collections import defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2079 as sequence

base,page,encode=sequence.base,sequence.page,sequence.encode
inventory,markers,prior=sequence.inventory,sequence.markers,sequence.prior
SOURCE,VIEWS=sequence.SOURCE,sequence.VIEWS
OUT="results/E2080"
REG="data/metadata/E2080_registration.json"
PROTOCOL="experiments/E2080_THREE_LAG_SHAPE_MEMORY_PROTOCOL.md"
CODE="tools/E2080.py"
HARD_SECONDS=220
MARGIN=F(5,1000)
PANELS=("WIDTH","MARKERS","JOINT")
TESTS=("EARLY","LATE","CURVE")


def features(w):
    flags=sequence.marker(w)
    return len(w),flags,(len(w),*flags)


def masks(current,previous):
    assert len(previous)==3
    return [sum(1<<k for k,other in enumerate(previous) if current[i]==other[i])
            for i in range(3)]


def page_inputs(rows,audit):
    profiles=defaultdict(list)
    for r in rows:
        profiles[r["role"]].append(features(r["word"]))
    ledger={}
    for role,tape in sorted(profiles.items()):
        pattern=[[0]*8 for _ in PANELS]
        if audit:
            outcomes=(masks(tape[i],(tape[i-1],tape[i-2],tape[i-3])) for i in range(3,len(tape)))
        else:
            def rolling():
                older=deque(maxlen=3)
                for current in tape:
                    if len(older)==3:
                        yield masks(current,tuple(reversed(older)))
                    older.append(current)
            outcomes=rolling()
        for out in outcomes:
            for i,tag in enumerate(out):
                pattern[i][tag]+=1
        assert all(sum(z)==max(0,len(tape)-3) for z in pattern)
        ledger[role]=dict(words=len(tape),patterns=pattern)
    identity=sha256(encode([(r["locus"],r["source_line_start"],r["i"],r["role"]) for r in rows])).hexdigest()
    return dict(roles=ledger,identity_sha256=identity)


def totals(ledger,projection):
    return {g:[sum(row["patterns"][projection][i] for page in pages.values()
                   for row in page["roles"].values()) for i in range(8)]
            for g,pages in ledger.items()}


def step_counts(z):
    return tuple(sum(n for tag,n in enumerate(z) if tag&(1<<i)) for i in range(3))


def panels(ledger,rates,audit,seed):
    out={}
    for i,m in enumerate(PANELS):
        data={g:z for g,z in totals(ledger,i).items() if sum(z)}
        groups=len(data)
        n=sum(map(sum,data.values()))
        mobile={g:sum(z[1:7]) for g,z in data.items()}
        changing=sum(mobile.values())
        changed_groups=sum(z>0 for z in mobile.values())
        ok=n>=500 and groups>=20 and changing>=100 and changed_groups>=12
        d=out[m]=dict(tests={},support=dict(targets=n,groups=groups,changed=changing,
                     changed_groups=changed_groups,passes=ok))
        steps={g:step_counts(z) for g,z in data.items()}
        d["raw_equalities"]=[sum(r[j] for r in steps.values()) for j in range(3)]
        d["equal_group_rates"]=[float(sum(F(row[j],sum(data[g])) for g,row in steps.items())/groups)
                                 for j in range(3)] if groups else None
        if ok:
            values={}
            for g,(a,b,c) in steps.items():
                mass=sum(data[g])
                early,late=F(a-b,mass),F(b-c,mass)
                values[g]=early,late,late-F(rates[g])*early
            for j,k in enumerate(TESTS):
                analytic={g:[r[j],r[j]] for g,r in values.items()}
                statistic=inventory.roles.statistic(analytic,seed+i*10,audit,MARGIN)
                d["tests"][k]=dict(status=inventory.replacement.decision(statistic),effect=statistic)
    return out


def verdict(views):
    states=[d["JOINT"]["tests"].get("CURVE",{"status":"UNASSESSABLE"})["status"] for d in views]
    if states==["POSITIVE"]*2:
        return "EXCESS_LATE_INCREMENT"
    if states==["NEGATIVE"]*2:
        return "DEFICIENT_LATE_INCREMENT"
    if states==["EQUIVALENT"]*2:
        return "SMALL_LAG_DEPARTURE"
    return "UNASSESSABLE" if "UNASSESSABLE" in states else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=prior.whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[vi]
        found=defaultdict(lambda:defaultdict(list))
        for r in rows:
            found[r["group"]][r["page"]].append(r)
        rate_table={}
        rate_fit={}
        for fold in sorted({r["fold"] for r in rows}):
            build=[r for r in rows if r["fold"]!=fold]
            held={g for g in found if folds[g]==fold}
            train={r["group"] for r in build}
            assert train and held and not train&held
            eta,receipt=prior.whole.fit_eta(build,audit,budget)
            assert eta in prior.whole.reuse.ETA
            exact=str(F(str(eta)))
            rate_table.update({g:exact for g in held})
            rate_fit[str(fold)]=dict(eta=exact,training_words=len(build),train=sorted(train),
                                     held=sorted(held),fit=receipt)
            checkpoint(dict(stage="RATE_FIT",view=v,fold=fold))
        ledger={}
        for g,book in sorted(found.items()):
            ledger[g]={p:page_inputs(records,audit) for p,records in sorted(book.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book)))
            budget()
        assert ledger.keys()==rate_table.keys()
        z=panels(ledger,rate_table,audit,2080000+vi*100)
        views[v]=dict(panels=z,ledger=ledger,rates=rate_table,rate_fit=rate_fit,scored_words=len(rows))
    return dict(outcome=verdict([d["panels"] for d in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    for p in (F(2,5),F(3,7)):
        q=(p,1-p)
        a=sum(x*x for x in q)
        eta=F(1,3)
        for h in (0,F(1,5),eta,F(2,3),1):
            x=[F(0)]*3
            total=F(0)
            for states in product((0,1),repeat=4):
                mass=q[states[0]]*prod(h*int(u==v)+(1-h)*q[v] for u,v in zip(states,states[1:]))
                total+=mass
                for i in range(3):
                    x[i]+=mass*int(states[-1]==states[-2-i])
            assert total==1
            assert x==[a+(1-a)*h**k for k in (1,2,3)]
            assert (x[1]-x[2])-eta*(x[0]-x[1])==(1-a)*h*(1-h)*(h-eta)
    toy=[dict(word=("abcd","abcde")[i%2],role="BODY",i=i,locus="toy",source_line_start=i)
         for i in range(12)]
    counts=page_inputs(toy,True)
    assert counts==page_inputs(toy,False)
    assert counts["roles"]["BODY"]["patterns"]==[[0,0,9,0,0,0,0,0],[0,0,0,0,0,0,0,9],
                                                [0,0,9,0,0,0,0,0]]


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
                rank=int(r["locus_id"].rsplit(".",1)[1])
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                w=("abcde","qbcdefy","abcde","qbcdefy")[(rank-1)%4]
                tokens[1]=w
                units[1]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w]
                spans[1]=[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units[1])]
                f.write(encode(r|dict(tokens=tokens,units=units,spans=spans)))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["JOINT"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["finite exact path law and different shape rates with multiple marginals",
            "non-geometric period-two stream, role/lag shape supports and direct positional audit",
            "both normal-path full-volume fit and result checks"]))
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
