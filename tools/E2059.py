"""Hold page endpoint composition fixed in the spelling-family inventory test."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2058 as previous, E2053 as packing, E2037 as invented

base,page,encode=previous.base,previous.page,previous.encode
bridge,markers=previous.bridge,previous.markers
SOURCE,VIEWS,MAPS=previous.SOURCE,previous.VIEWS,previous.MAPS
OUT="results/E2059"
REG="data/metadata/E2059_registration.json"
PROTOCOL="experiments/E2059_ENDPOINT_PAGE_STOCK_PROTOCOL.md"
CODE="tools/E2059.py"
HARD_SECONDS=300
MODELS=("FULL_SHAPE","WIDTH_MATCHED","REDUCTION")
ANCHORS=((6319,3527,2303,1396),(10187,3636,3641,1409),(23927,10546,8812,4344),(40348,11354,14200,4589))


def finer_stock(book,widths,units,pages,audit):
    totals=Counter()
    page_cells={}
    words=defaultdict(Counter)
    profiles={}
    for p in pages:
        counts=Counter()
        for w,role in book[p]:
            if w not in profiles:
                profiles[w]=(*widths[w],units[0][w][0],units[0][w][-1],units[1][w][0],units[1][w][-1])
            key=(role,*profiles[w])
            counts[key]+=1
            words[w][key]+=1
        totals.update(counts)
        page_cells[p]=counts
    result={}
    for w,stock in sorted(words.items()):
        result[sha256(encode(w)).hexdigest()]=[
            1-prod((previous.absent(totals[k],n,page_cells[p][k],audit) for k,n in sorted(stock.items())),start=F(1))
            for p in pages]
    return result


def group_record(book,widths,units,audit,budget):
    row=previous.group_record(book,widths,units,audit,budget)
    refined=finer_stock(book,widths,units,row["pages"],audit)
    for accept in row["types"]:
        h,broad,seen=accept
        fine=refined.pop(h)
        for old,new,got in zip(map(F,broad),fine,seen,strict=True):
            assert new not in (0,1) or new==got
            assert new in (0,1) or 0<old<1
        accept.append(list(map(str,fine)))
    assert not refined
    return row


def group_matched(row,m):
    data=[(tuple(map(F,p)),tuple(q),tuple(map(F,r))) for _,p,q,r in row["types"]]
    before,kept,lost_yes,seen=[0,0],[0,0],[0,0],[0,0]
    broad,fine=[F(),F()],[F(),F()]
    for a,b,k in row["edges"][m]:
        x,y=data[a],data[b]
        for w,z,wa,za,v,r in zip(x[0],y[0],x[1],y[1],x[2],y[2],strict=True):
            old,new=w*z,v*r
            hit=wa*za
            if old in (0,1):
                assert new==old==hit
                continue
            before[k]+=1
            if new in (0,1):
                assert new==hit
                lost_yes[k]+=hit
                continue
            kept[k]+=1
            seen[k]+=hit
            broad[k]+=old
            fine[k]+=new
    return before,kept,lost_yes,seen,broad,fine


def assessment(ledger,m,audit,seed):
    data={g:group_matched(row,m) for g,row in ledger.items()}
    evaluated={}
    for k,mode in enumerate(previous.MODES):
        support=previous.support(data,k)
        scoreable={g:row for g,row in data.items() if row[1][k]}
        out=evaluated[mode]=dict(support=support,status="UNASSESSABLE",
                prior_mobile=sum(x[0][k] for x in data.values()),lost_observed=sum(x[2][k] for x in data.values()))
        if scoreable:
            out["points"]={name:float(sum(x)/len(x)) for name,x in (
                ("observed",[F(1000*r[3][k],r[1][k]) for r in scoreable.values()]),
                ("width",[1000*r[4][k]/r[1][k] for r in scoreable.values()]),
                ("full_shape",[1000*r[5][k]/r[1][k] for r in scoreable.values()]))}
        if not support["passes"]:
            continue
        contrasts={}
        for i,name in enumerate(MODELS):
            scores={}
            for g,(_,n,_,seen,broad,fine) in scoreable.items():
                z = (seen[k]-fine[k],seen[k]-broad[k],fine[k]-broad[k])[i]
                scores[g]=packing.pack(1000*z/n[k])
            effect=previous.previous.roles.statistic(scores,seed+10*k+i,audit,F(5))
            contrasts[name]=dict(effect=effect,status=previous.previous.replacement.decision(effect))
        statuses=[contrasts[x]["status"] for x in MODELS]
        if statuses==["EQUIVALENT","POSITIVE","POSITIVE"]:
            status="ABSORBED"
        elif statuses[:2]==["POSITIVE","POSITIVE"]:
            status="PERSISTS"
        elif statuses[:2]==["NEGATIVE","POSITIVE"]:
            status="REVERSED"
        else:
            status="OPEN"
        out.update(status=status,contrasts=contrasts)
    return evaluated


def verdict(views):
    focus=(views["ZL_EVA"]["panels"]["TYPED"]["REPLACE"]["status"],
           views["IT_EVA"]["panels"]["TYPED"]["INSERT"]["status"])
    if all(x=="ABSORBED" for x in focus):
        return "PAGE_ENDPOINTS_SUFFICIENT"
    if all(x=="PERSISTS" for x in focus):
        return "PAGE_ENDPOINTS_INSUFFICIENT"
    if "UNASSESSABLE" in focus:
        return "UNASSESSABLE"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            words=row["tokens"]
            bridge.remember(zip(words,row["units"],strict=True),canonical,inverse)
            groups[row["group"]][row["page"]].extend((w,0 if i==0 else 2 if i==len(words)-1 else 1)
                                                    for i,w in enumerate(words))
        words=sum(len(z) for pg in groups.values() for z in pg.values())
        if not owned:
            assert (len(entries[v]),words)==((682,5682),(1575,14251))[vi]
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger={}
        for g,book in sorted(groups.items()):
            ledger[g]=group_record(book,widths,units,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book),tokens=ledger[g]["tokens"]))
        panels={}
        for i,m in enumerate(MAPS):
            baseline=previous.assessment(ledger,m,audit,2058000+100*vi+10*i)
            panels[m]=assessment(ledger,m,audit,2059000+100*vi+25*i)
            if not owned:
                cells=baseline["counts"]
                actual=tuple(cells[k][z] for z in ("possible","observed") for k in previous.MODES)
                assert actual==ANCHORS[vi*2+i]
            assert all(panels[m][k]["prior_mobile"]==baseline["counts"][k]["possible"] for k in previous.MODES)
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=words)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    words=("abc","axc","axyc","azc","bbbc","bxbc")
    seq={w:tuple(w) for w in words}
    widths={w:(len(w),len(w)) for w in words}
    book={"one":[("abc",0),("axc",0),("axyc",0),("azc",0),("bbbc",0)],
          "two":[("abc",0),("axc",0),("bxbc",0),("azc",0)]}
    a=group_record(book,widths,(seq,seq),False,lambda:None)
    assert a==group_record(book,widths,(seq,seq),True,lambda:None)
    narrow=finer_stock(book,widths,(seq,seq),["one","two"],False)
    assert narrow[sha256(encode("bbbc")).hexdigest()]==[F(1,2),F(1,2)]
    assert narrow[sha256(encode("axyc")).hexdigest()]==[F(1),F(0)]
    small={
        "pages":["a","b"],
        "types":[["a",["1/2","1/2"],[1,0],["2/3","1/3"]],
                 ["b",["1/2","1/2"],[1,0],["3/4","1/4"]]],
        "edges":{m:[[0,1,0]] for m in MAPS}}
    seen=group_matched(small,MAPS[0])
    assert seen==([2,0],[2,0],[0,0],[1,0],[F(1,2),F()],[F(7,12),F()])
    anchors=[[0,1,0]]*52
    cases={str(g):small|dict(edges={m:anchors for m in MAPS}) for g in range(20)}
    q=assessment(cases,MAPS[0],False,2059000)["REPLACE"]
    assert q["contrasts"]["WIDTH_MATCHED"]["status"]=="POSITIVE"
    assert q["contrasts"]["REDUCTION"]["status"]=="POSITIVE"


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
                for i,word in enumerate(("abc","axyc","abxc","rts")):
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
        assert all(p["REPLACE"]["prior_mobile"]>0 for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact conditional endpoint cell allocation and same opportunity support",
                "coarse and narrow expectations, known partial reduction and independent paths",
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
