"""Test three spelling-type presences beyond independent singletons and pairs."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2059 as endpoint, E2058 as width, E2053 as packing, E2037 as invented

base,page,encode=width.base,width.page,width.encode
bridge,markers=width.bridge,width.markers
SOURCE,VIEWS,MAPS=width.SOURCE,width.VIEWS,width.MAPS
OUT="results/E2060"
REG="data/metadata/E2060_registration.json"
PROTOCOL="experiments/E2060_THREE_TYPE_PAGE_PRESENCE_PROTOCOL.md"
CODE="tools/E2060.py"
HARD_SECONDS=360
MODES=("REPLACEMENT_CHAIN","INSERTION_CHAIN")


def presence_vectors(row):
    values=[]
    for _,w,y,s in row["types"]:
        fine=tuple(map(F,s))
        available=tuple(j for j,p in enumerate(fine) if p)
        # A stock type occurs somewhere. Expected page count exactly one
        # therefore forces one page in every possible assignment.
        mask=available if len(available)==2 and sum(fine)==1 and all(0<fine[j]<1 for j in available) else ()
        values.append((tuple(y),tuple(map(F,w)),fine,mask))
    return values


def simultaneous(a,b,p):
    return sum(x[0][p] for x in a)*sum(x[0][p] for x in b)


def centered_product(a,b,p,i):
    x=sum((v[0][p]-v[i][p] for v in a),F())
    y=sum((v[0][p]-v[i][p] for v in b),F())
    return x*y


def group_stats(row,m,audit,budget):
    values=presence_vectors(row)
    incoming,outgoing=defaultdict(list),defaultdict(list)
    for a,b,mode in row["edges"][m]:
        incoming[b,mode].append(a)
        outgoing[a,mode].append(b)
    score=[[0,0,0,0,F(),F(),0] for _ in MODES]
    n_pages=len(row["pages"])
    for (center,mode),left in sorted(incoming.items()):
        right=outgoing[center,mode]
        if not right:
            continue
        budget()
        line=score[mode]
        line[0]+=len(left)*len(right)
        observed,coarse,fine,mask=values[center]
        for p in range(n_pages):
            if not 0<fine[p]<1:
                continue
            assert 0<coarse[p]<1
            prev=[values[i] for i in left if 0<values[i][2][p]<1]
            next_=[values[i] for i in right if 0<values[i][2][p]<1]
            remove_left=[v for v in prev if mask and v[3]==mask]
            remove_right=[v for v in next_ if mask and v[3]==mask]
            removed=len(remove_left)*len(remove_right)
            n=len(prev)*len(next_)-removed
            line[6]+=removed
            if not n:
                continue
            line[1]+=n
            hit=observed[p]
            cy,cw=hit-fine[p],hit-coarse[p]
            if audit:
                kept=simultaneous(prev,next_,p)-simultaneous(remove_left,remove_right,p)
                line[2]+=hit*kept
                line[3]+=1
                for col,i in ((4,2),(5,1)):
                    keep=centered_product(prev,next_,p,i)-centered_product(remove_left,remove_right,p,i)
                    line[col]+=(cy if i==2 else cw)*keep
            else:
                line[3]+=1
                actual_n=0
                for a,b in product(prev,next_):
                    if mask and a[3]==b[3]==mask:
                        continue
                    actual_n+=1
                    line[2]+=hit*a[0][p]*b[0][p]
                    line[4]+=cy*(a[0][p]-a[2][p])*(b[0][p]-b[2][p])
                    line[5]+=cw*(a[0][p]-a[1][p])*(b[0][p]-b[1][p])
                assert actual_n==n
    assert all(0<=hits<=mobile and support<=mobile for _,mobile,hits,support,_,_,_ in score)
    return score


def assessment(group_summaries,audit,seed):
    out={}
    for j,mode in enumerate(MODES):
        full=[z[j] for z in group_summaries.values()]
        active={g:z[j] for g,z in group_summaries.items() if z[j][1]}
        paths,mobile,events,center_page_cells=[sum(r[i] for r in full) for i in range(4)]
        n=len(active)
        event_groups=sum(r[2]>0 for r in active.values())
        passes=(n>=15 and event_groups>=12 and mobile>=1000 and events>=100)
        q=out[mode]=dict(status="UNASSESSABLE",support=dict(paths=paths,mobile=mobile,
            observed_triples=events,groups=n,groups_with_events=event_groups,passes=passes,
            center_page_cells=center_page_cells,cancelled=sum(r[6] for r in full)))
        if n:
            q["point"]=[float(sum((1000*r[i]/r[1] for r in active.values()),F())/n) for i in (4,5)]
        if passes:
            tests={}
            for i in (4,5):
                k=("ENDPOINT","WIDTH")[i-4]
                sample={g:packing.pack(1000*r[i]/r[1]) for g,r in active.items()}
                effect=width.previous.roles.statistic(sample,seed+10*j+i-4,audit,F(1))
                tests[k]=dict(effect=effect,status=width.previous.replacement.decision(effect))
            q.update(status=tests["ENDPOINT"]["status"],tests=tests)
    return out


def verdict(panels):
    labels=[p[MODES[0]]["status"] for p in panels]
    for value,label in (("POSITIVE","THREE_TYPE_POSITIVE"),("NEGATIVE","THREE_TYPE_NEGATIVE"),
                        ("EQUIVALENT","THREE_TYPE_EQUIVALENT")):
        if all(q==value for q in labels):
            return label
    return "UNASSESSABLE" if "UNASSESSABLE" in labels else "OPEN"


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
        nwords=sum(map(len,(line for pg in groups.values() for line in pg.values())))
        if not owned:
            assert (len(entries[v]),nwords)==((682,5682),(1575,14251))[vi]
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        ledger,summaries={}, {m:{} for m in MAPS}
        for g,book in sorted(groups.items()):
            row=ledger[g]=endpoint.group_record(book,widths,units,audit,budget)
            for m in MAPS:
                summaries[m][g]=group_stats(row,m,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book),tokens=row["tokens"]))
        panels={}
        for i,m in enumerate(MAPS):
            pane=panels[m]=assessment(summaries[m],audit,2060000+100*vi+25*i)
            if not owned:
                compare=width.assessment(ledger,m,audit,2058000+100*vi+10*i)
                counts=compare["counts"]
                assert tuple(counts[k][a] for a in ("possible","observed") for k in width.MODES)==endpoint.ANCHORS[vi*2+i]
        views[v]=dict(panels=panels,ledger=ledger,strict_lines=len(entries[v]),strict_words=nwords)
    return dict(outcome=verdict([p for z in views.values() for p in z["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    p=(F(1,3),F(1,2),F(2,3))
    reference=[]
    alternative=[]
    values=[]
    for s in product(range(2),repeat=3):
        mass=F(1)
        t=F(1)
        for x,a in zip(s,p,strict=True):
            mass*=a if x else 1-a
            t*=x-a
        reference.append((s,mass))
        alternative.append((s,mass*(1+t)))
        values.append(t)
    for law in (reference,alternative):
        assert sum(q for _,q in law)==1
        assert [sum(m for s,m in law if s[i]) for i in range(3)]==list(p)
        assert [sum(m for s,m in law if s[i] and s[j]) for i,j in ((0,1),(0,2),(1,2))]==[
            p[0]*p[1],p[0]*p[2],p[1]*p[2]]
    assert sum(q*t for (_,q),t in zip(reference,values,strict=True))==0
    assert sum(q*t for (_,q),t in zip(alternative,values,strict=True))>0
    toy = dict(types=[["a",["1/3","2/3"],[1,0],["3/4","1/4"]],
                      ["b",["1/2","1/2"],[1,0],["1/2","1/2"]],
                      ["c",["2/3","1/3"],[1,0],["1/3","2/3"]]],
               pages=["a","b"],edges={m:[[0,1,0],[1,2,0]] for m in MAPS})
    got=group_stats(toy,MAPS[0],False,lambda:None)
    assert got==group_stats(toy,MAPS[0],True,lambda:None)
    assert got[0]==[1,0,0,0,F(),F(),2]
    toy["types"][0][3]=["3/4","1/2"]
    got=group_stats(toy,MAPS[0],False,lambda:None)
    assert got==group_stats(toy,MAPS[0],True,lambda:None)
    assert got[0]==[1,2,1,2,F(-1,12),F(),0]
    for audit in (False,True):
        summary={str(i):[[20,100,10,10,F(1),F(0),0],[10,100,10,10,F(),F(),0]] for i in range(15)}
        z=assessment(summary,audit,2060000)
        assert z[MODES[0]]["status"]=="POSITIVE" and z[MODES[1]]["status"]=="EQUIVALENT"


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
                for i,word in enumerate(("abc","axyc","axytt","abcff")):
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
        assert all(p[MODES[0]]["support"]["paths"]>0
                   for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["pair-marginal preserving exact positive three-type law",
                "independent path enumeration and factorization, exact paired-page cancellation, signed support",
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
