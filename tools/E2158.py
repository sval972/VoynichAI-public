"""Compare repeat placements inside the exact three-word multiset."""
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
from tools import E2093 as previous, E2096 as memory

base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
whole=previous.whole
SOURCE,VIEWS,HARD_SECONDS=previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT="results/E2158"
REG="data/metadata/E2158_registration.json"
PROTOCOL="experiments/E2158_EXACT_REPEAT_PLACEMENT_PROTOCOL.md"
CODE="tools/E2158.py"
PANELS={"EXACT_BAG":(120,20),"SAME_SHAPE":(60,12),"SAME_LINE":(60,12),"THREE_LINES":(60,12)}
ORDERS=("FIRST_PAIR","SEPARATED","LAST_PAIR")
METRICS=("ADJACENCY","DIRECTION")
MARGIN=F(1,20)


def category(words,audit):
    a,b,c=words
    if audit:
        counts=Counter(words)
        if len(counts)==1:
            return "THREE"
        if len(counts)==3:
            return "ALL_DIFFERENT"
        single=next(w for w,n in counts.items() if n==1)
        return ("LAST_PAIR","SEPARATED","FIRST_PAIR")[words.index(single)]
    if a==b:
        return "THREE" if a==c else "FIRST_PAIR"
    if a==c:
        return "SEPARATED"
    return "LAST_PAIR" if b==c else "ALL_DIFFERENT"


def count_page(rows,audit):
    tapes=defaultdict(list)
    for r in rows:
        tapes[r["role"]].append(r)
    records={}
    for role,rows in sorted(tapes.items()):
        cells={panel:Counter() for panel in PANELS}
        totals=Counter()
        if audit:
            windows=zip(rows,rows[1:],rows[2:])
        else:
            def rolling():
                track=deque(maxlen=3)
                for r in rows:
                    track.append(r)
                    if len(track)==3:
                        yield tuple(track)
            windows=rolling()
        for rr in windows:
            words=tuple(r["word"] for r in rr)
            state=category(words,audit)
            totals[state]+=1
            if state in ORDERS:
                cells["EXACT_BAG"][state]+=1
                shapes={(len(w),*memory.flags(w)) for w in words}
                lines={r["locus"] for r in rr}
                if len(shapes)==1:
                    cells["SAME_SHAPE"][state]+=1
                if len(lines)==1:
                    cells["SAME_LINE"][state]+=1
                if len(lines)==3:
                    cells["THREE_LINES"][state]+=1
        assert totals.total()==max(0,len(rows)-2)
        records[role]=dict(words=len(rows),windows=totals.total(),classes=dict(totals),
                       panels={p:[cells[p][v] for v in ORDERS] for p in PANELS})
    digest=sha256(encode([(r["locus"],r["source_line_start"],r["i"],r["role"],
                    sha256(r["word"].encode("ascii")).hexdigest()) for tape in tapes.values() for r in tape])).hexdigest()
    return dict(roles=records,identity_sha256=digest)


def panels_by_group(ledger,panel):
    counts={}
    for g,pages in ledger.items():
        roles=[r for p in pages.values() for r in p["roles"].values()]
        counts[g]=[sum(r["panels"][panel][i] for r in roles) for i in range(3)]
    return counts


def assess(ledger,panel,seed,audit):
    counts=panels_by_group(ledger,panel)
    values={g:r for g,r in counts.items() if sum(r)}
    groups=len(values)
    slots=sum(sum(r) for r in values.values())
    threshold,spread=PANELS[panel]
    ready=slots>=threshold and groups>=spread
    a={g:F(r[0]+r[2],sum(r))-F(2,3) for g,r in values.items()}
    b={g:F(r[0]-r[2],sum(r)) for g,r in values.items()}
    tests={key:memory.infer(x,seed+j,audit,MARGIN) if ready else dict(status="UNASSESSABLE")
           for j,(key,x) in enumerate(zip(METRICS,(a,b),strict=True))}
    total=[sum(r[i] for r in counts.values()) for i in range(3)]
    return dict(support=dict(slots=slots,groups=groups,passes=ready),tests=tests,totals=total)


def verdict(views):
    states=[v["panels"]["EXACT_BAG"]["tests"]["ADJACENCY"]["status"] for v in views.values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    if len(set(states))==1:
        return {"POSITIVE":"ADJACENT_EXCESS","NEGATIVE":"SEPARATED_EXCESS",
                "EQUIVALENT":"EQUIVALENT_PLACEMENT"}.get(states[0],"OPEN_OR_MIXED")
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
        for group,pages in sorted(book.items()):
            ledger[group]={p:count_page(rows,audit) for p,rows in sorted(pages.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=group,pages=len(pages)))
        counts=Counter()
        for pages in ledger.values():
            for p in pages.values():
                for r in p["roles"].values():
                    counts.update(r["classes"])
        if not owned:
            assert counts.total()==(4514,12121)[i]
            assert tuple(counts[k] for k in ("FIRST_PAIR","LAST_PAIR","THREE"))==((63,61,4),(140,138,8))[i]
        panels={p:assess(ledger,p,2158000+1000*i+100*j,audit) for j,p in enumerate(PANELS)}
        views[v]=dict(words=len(rows),ledger=ledger,census=dict(counts),panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    for word in product(("abc","abd","abe"),repeat=3):
        x=category(word,False)
        y=category(tuple(reversed(word)),False)
        assert x==category(word,True)
        assert y=={"FIRST_PAIR":"LAST_PAIR","LAST_PAIR":"FIRST_PAIR"}.get(x,x)
    for mass,a,b in product((F(1,5),F(1,2),F(4,5)),(F(0),F(1,10),F(4,5)),(F(0),F(1,4),F(3,5))):
        p=(mass,1-mass)
        law=lambda seq:p[seq[0]]*((1-a)*p[seq[1]]+a*(seq[0]==seq[1]))*((1-b)*p[seq[2]]+b*(seq[1]==seq[2]))
        m1,m2,m3=(law(seq) for seq in ((0,0,1),(0,1,0),(1,0,0)))
        assert m1/m2==1+a/((1-a)*mass) and m3/m2==1+b/((1-b)*mass)
        assert (m1+m3)/(m1+m2+m3)>=F(2,3)
        assert (m1==m3)==(a==b)
    sample=[dict(word=w,locus="a" if i<3 else "b",role="I",source_line_start=1,i=i)
            for i,w in enumerate(("abc","abd","abc","abc","abe","abe"))]
    x,y=(count_page(sample,audit) for audit in (False,True))
    assert x==y and x["roles"]["I"]["panels"]["EXACT_BAG"]==[1,1,2]
    assert x["roles"]["I"]["panels"]["SAME_LINE"]==[0,1,1]
    assert not assess({},"EXACT_BAG",2158000,True)["support"]["passes"]


def owned_records():
    forms = ("abc", "abd", "abe")
    chars = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    progress = Counter()
    for row, split, folds in whole.fixture():
        words, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        page = row["locus_id"].rsplit(".", 1)[0]
        for i in range(1, len(words)):
            role = whole.prior.prefix.role(i, len(words))
            k = row["view"], page, role
            w = forms[(progress[k] // 2) % len(forms)]
            progress[k] += 1
            words[i] = w
            units[i] = [chars[c] for c in w]
            spans[i] = [dict(start=j, end=j + 1, code=u, rule_line=1) for j, u in enumerate(units[i])]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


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
        assert result["outcome"] == "ADJACENT_EXCESS"
        assert all(abs(v["panels"]["EXACT_BAG"]["tests"]["ADJACENCY"]["effect"]["mean"]-1/3)<1e-12 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact mixture-independent equal odds and two-gate retain-or-redraw ratios",
                     "finite exact-bag and reversal equivalence proof cases", "cross-line support and exact same-shape counts",
                     "both full-volume clumped and exact support phase routes"]))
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
