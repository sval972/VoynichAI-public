"""Distinguish exact and shape retention by distinct same-shape lag hits."""
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2158 as previous

base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
whole,memory=previous.whole,previous.memory
SOURCE,VIEWS,HARD_SECONDS=previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT="results/E2159"
REG="data/metadata/E2159_registration.json"
PROTOCOL="experiments/E2159_DISTINCT_SHAPE_LAG_PROTOCOL.md"
CODE="tools/E2159.py"
PANELS=("JOINT_SHAPE","WIDTH","MARKERS","SAME_LINE")
METRICS=("DISTINCT","EXACT","SHAPE")
MARGIN=F(3,1000)


def bitmasks(window,audit):
    u,*later=window
    s=memory.flags(u["word"])
    n=len(u["word"])
    if audit:
        pairs=[(w["word"]==u["word"],len(w["word"])==n,memory.flags(w["word"])==s) for w in later]
        exact,width,marks=(sum(1<<j for j,z in enumerate(pairs) if z[i]) for i in range(3))
    else:
        exact=width=marks=0
        for j,w in enumerate(later):
            word=w["word"]
            exact |= (word==u["word"])<<j
            width |= (len(word)==n)<<j
            marks |= (memory.flags(word)==s)<<j
    assert not (exact & ~width or exact & ~marks)
    return exact,width,marks


def count_page(rows,audit):
    tapes=defaultdict(list)
    for r in rows:
        tapes[r["role"]].append(r)
    roles={}
    for role,tape in sorted(tapes.items()):
        cards={p:Counter() for p in PANELS}
        if audit:
            windows=zip(tape,tape[1:],tape[2:],tape[3:],tape[4:])
        else:
            def rolling():
                values=deque(maxlen=5)
                for r in tape:
                    values.append(r)
                    if len(values)==5:
                        yield tuple(values)
            windows=rolling()
        for group in windows:
            exact,width,marks=bitmasks(group,audit)
            joint=width&marks
            cards["JOINT_SHAPE"][exact,joint]+=1
            cards["WIDTH"][exact,width]+=1
            cards["MARKERS"][exact,marks]+=1
            if len({r["locus"] for r in group})==1:
                cards["SAME_LINE"][exact,joint]+=1
        assert cards["JOINT_SHAPE"].total()==max(0,len(tape)-4)
        roles[role]=dict(words=len(tape),
            panels={k:[[e,s,n] for (e,s),n in sorted(p.items())] for k,p in cards.items()})
    digest=sha256(encode([(r["locus"],r["source_line_start"],r["i"],r["role"],
                    sha256(r["word"].encode("ascii")).hexdigest()) for tape in tapes.values() for r in tape])).hexdigest()
    return dict(roles=roles,identity_sha256=digest)


def aggregate(ledger,panel):
    groups={}
    for g,pages in ledger.items():
        anchors=variable=0
        totals=[[0]*4 for _ in METRICS]
        for page in pages.values():
            for r in page["roles"].values():
                for e,s,n in r["panels"][panel]:
                    distinct=s^e
                    anchors+=n
                    variable+=n*int(0<distinct<15)
                    for i,v in enumerate((distinct,e,s)):
                        for d in range(4):
                            totals[i][d]+=n*((v>>d)&1)
        groups[g]=dict(anchors=anchors,variable=variable,totals=totals)
    return groups


def assess(ledger,panel,seed,audit):
    d={g:r for g,r in aggregate(ledger,panel).items() if r["anchors"]}
    n=sum(r["anchors"] for r in d.values())
    v=sum(r["variable"] for r in d.values())
    g,h=len(d),sum(r["variable"]>0 for r in d.values())
    limits=(500,15,50,10) if panel=="SAME_LINE" else (1000,20,80,12)
    ready=all(x>=y for x,y in zip((n,g,v,h),limits,strict=True))
    tests={}
    for i,k in enumerate(METRICS):
        sums={g:r["totals"][i] for g,r in d.items()}
        rates=[fsum(r[j]/d[g]["anchors"] for g,r in sums.items())/len(d) for j in range(4)] if d else None
        dist={g:F(3*r[0]-sum(r[1:]),3*d[g]["anchors"]) for g,r in sums.items()}
        tests[k]=dict(rates=rates,counts=[sum(r[j] for r in sums.values()) for j in range(4)],
            effect=memory.infer(dist,seed+i,audit,MARGIN) if ready else dict(status="UNASSESSABLE"))
    return dict(support=dict(slots=n,groups=g,variable=v,variable_groups=h,passes=ready),tests=tests)


def verdict(views):
    status=[v["panels"]["JOINT_SHAPE"]["tests"]["DISTINCT"]["effect"]["status"] for v in views.values()]
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    if len(set(status))==1:
        return {"POSITIVE":"SHAPE_DIRECTION","NEGATIVE":"EXACT_DIRECTION",
                "EQUIVALENT":"PRACTICAL_EQUIVALENCE"}.get(status[0],"OPEN_OR_MIXED")
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        rows=whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[i]
        book=defaultdict(lambda:defaultdict(list))
        for r in rows:
            book[r["group"]][r["page"]].append(r)
        ledger={}
        for g,pages in sorted(book.items()):
            ledger[g]={p:count_page(tape,audit) for p,tape in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(pages)))
        before=sum(max(0,r["words"]-3) for pages in ledger.values() for p in pages.values() for r in p["roles"].values())
        if not owned:
            assert before==(4310,11868)[i]
        panels={p:assess(ledger,p,2159000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        views[v]=dict(words=len(rows),four_position_windows=before,ledger=ledger,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    q=(F(1,4),F(2,5),F(7,20))
    shape_total=q[0]+q[1]
    for rates in product((F(0),F(1,5),F(4,5)),repeat=4):
        exact=[F(1),F(0),F(0)]
        shaped=exact[:]
        retained=F(1)
        old_exact,old_shape=F(0),F(1)
        for r in rates:
            exact=[(1-r)*p+r*x for p,x in zip(q,exact,strict=True)]
            both=shaped[0]+shaped[1]
            shaped=[(1-r)*q[0]+r*both*q[0]/shape_total,
                    (1-r)*q[1]+r*both*q[1]/shape_total,
                    (1-r)*q[2]+r*shaped[2]]
            retained*=r
            assert sum(exact)==sum(shaped)==1
            beta=q[1]
            eta=(1-shape_total)*q[1]/shape_total
            assert exact[1]==beta*(1-retained) and shaped[1]==beta+eta*retained
            assert old_exact<=exact[1] and old_shape>=shaped[1]
            old_exact,old_shape=exact[1],shaped[1]
    words=("abc","abc","abd","abcc","abe")
    rows=tuple(dict(word=w,locus="p.1",role="I",i=i,source_line_start=1) for i,w in enumerate(words))
    assert bitmasks(rows,False)==bitmasks(rows,True)==(1,11,15)
    a,b=(count_page(rows,audit) for audit in (False,True))
    assert a==b and a["roles"]["I"]["panels"]["JOINT_SHAPE"]==[[1,11,1]]
    assert not assess({},"JOINT_SHAPE",2159000,True)["support"]["passes"]


def owned_records():
    forms={"ZL":("abc","abc","abc","abd","abd","abd"),"IT":("abc","abd","abec","abed")}
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    progress=Counter()
    for row,split,folds in whole.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        p=row["locus_id"].rsplit(".",1)[0]
        tape=forms[row["source"]]
        for i in range(1,len(tokens)):
            role=whole.prior.prefix.role(i,len(tokens))
            key=row["view"],p,role
            w=tape[progress[key]%len(tape)]
            progress[key]+=1
            tokens[i]=w
            units[i]=[literal[c] for c in w]
            spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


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
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert result["outcome"] == "OPEN_OR_MIXED"
        assert [result["views"][v]["panels"]["JOINT_SHAPE"]["tests"]["DISTINCT"]["effect"]["status"]
                for v in VIEWS]==["NEGATIVE","POSITIVE"]
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["rational lag laws with arbitrary nonnegative scheduled rates",
                     "exact nested hit masks and original role/page eligibility", "four matched lags, all empty and nonempty cohorts",
                     "two full-volume opposite-sign strict fixtures and both audits"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
