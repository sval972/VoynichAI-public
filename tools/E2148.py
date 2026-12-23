"""Bound the whole-word direction advantage over intact recorded reading choices."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2096 as memory, E2133 as previous

grouped = previous.grouped
base,page,encode,markers = previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS,HARD_SECONDS = previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT = "results/E2148"
REG = "data/metadata/E2148_registration.json"
PROTOCOL = "experiments/E2148_WHOLE_WORD_DIRECTION_READING_FLOOR_PROTOCOL.md"
CODE = "tools/E2148.py"
CAP = 48
PANELS = {"FULL": (1500,25,200), "CHANGED_ONLY": (80,15,30), "DISAGREEING_LINES": (250,15,30)}
LEVELS = ("ZL", "IT", "LINE_MIN", "LINE_MAX", "POSITION_MIN")
CONTRASTS = {
    "DIRECTION": (1,0),
    "DIRECTED_OVER_CAL_CLOCK": (1,5),
    "DIRECTED_OVER_TYPED2": (1,4),
    "NONCYCLIC_OVER_DIRECTED": (3,1),
}


def lines_of(rows):
    by_locus=defaultdict(list)
    for r in rows:
        by_locus[r["locus"]].append(r)
    for line in by_locus.values():
        line.sort(key=lambda r:r["i"])
        assert [r["i"] for r in line]==list(range(1,len(line)+1))
    return by_locus


def align(material,audit,budget):
    left,right=(lines_of(material[v]) for v in VIEWS)
    assert VIEWS==("ZL_EVA","IT_EVA")
    counts=Counter(left_only=len(left.keys()-right.keys()),right_only=len(right.keys()-left.keys()),
                   common=len(left.keys()&right.keys()),count_mismatch=0,width_mismatch=0,
                   matched=0,matched_words=0,unchanged_words=0,typed_disagreeing_lines=0,
                   changed_words=0,canonical_only_lines=0)
    result=defaultdict(list)
    other=[]
    for locus in sorted(left.keys()&right.keys()):
        a,b=left[locus],right[locus]
        for key in ("page","group","fold"):
            assert {x[key] for x in (*a,*b)}=={a[0][key]}
        if len(a)!=len(b):
            counts["count_mismatch"]+=1
            continue
        if tuple(len(r["word"]) for r in a)!=tuple(len(r["word"]) for r in b):
            counts["width_mismatch"]+=1
            continue
        assert all((x["i"],x["role"])==(y["i"],y["role"]) for x,y in zip(a,b,strict=True))
        if audit:
            left_words={r["i"]:r["word"] for r in a}
            changed=tuple(r["i"]-1 for r in b if left_words[r["i"]]!=r["word"])
        else:
            changed=tuple(j for j,(x,y) in enumerate(zip(a,b,strict=True)) if x["word"]!=y["word"])
        unit_change=any(x["units"]!=y["units"] for x,y in zip(a,b,strict=True))
        counts["matched"]+=1
        counts["matched_words"]+=len(a)
        counts["changed_words"]+=len(changed)
        counts["unchanged_words"]+=len(a)-len(changed)
        counts["typed_disagreeing_lines"]+=bool(changed)
        counts["canonical_only_lines"]+=unit_change and not changed
        result[a[0]["group"]].append((locus,a,b,changed))
        other.append((locus,len(a),changed,unit_change))
        budget()
    assert counts["common"]==counts["matched"]+counts["count_mismatch"]+counts["width_mismatch"]
    assert counts["matched_words"]==counts["changed_words"]+counts["unchanged_words"]
    return result,dict(counts),sha256(encode(other)).hexdigest()


def readings(left,right,audit):
    assert len(left)==len(right) and left
    a,b=fsum(left),fsum(right)
    token=fsum(min(x,y) for x,y in zip(left,right,strict=True))
    if audit:
        floor=a+min(0.,b-a)
        ceiling=a+max(0.,b-a)
        alternate=a+fsum(min(0.,y-x) for x,y in zip(left,right,strict=True))
        assert abs(alternate-token)<1e-10
        token=alternate
    else:
        floor,ceiling=sorted((a,b))
    assert token<=floor+1e-10 and floor<=ceiling
    return dict(zip(LEVELS,(a,b,floor,ceiling,token),strict=True))


def score_group(lines,forecast,audit,budget):
    evidence=[]
    for loc,a,b,changed in lines:
        actual=tuple(tuple(forecast(x["word"],x["role"])[0]) for x in a)
        other=tuple(tuple(forecast(x["word"],x["role"])[0]) for x in b)
        panels={"FULL": tuple(range(len(a)))}
        if changed:
            panels["CHANGED_ONLY"]=changed
            panels["DISAGREEING_LINES"]=panels["FULL"]
        terms={}
        for panel,ix in panels.items():
            contrasts={k:readings([actual[j][x]-actual[j][y] for j in ix],
                                  [other[j][x]-other[j][y] for j in ix],audit)
                       for k,(x,y) in CONTRASTS.items()}
            terms[panel]=dict(n=len(ix),contrasts=contrasts)
        evidence.append(dict(locus=loc,panels=terms,changed=list(changed),
                             witness_sha256=[sha256(encode([(r["word"],r["units"]) for r in words])).hexdigest()
                                             for words in (a,b)]))
        budget()
    summary={}
    for name in PANELS:
        match=[r["panels"][name] for r in evidence if name in r["panels"]]
        totals={k:{level:fsum(r["contrasts"][k][level] for r in match) for level in LEVELS}
                for k in CONTRASTS}
        summary[name]=dict(n=sum(r["n"] for r in match),lines=len(match),contrasts=totals)
    return dict(panels=summary,lines=evidence)


def assess(book,panel,seed,audit):
    scope={g:v["panels"][panel] for g,v in book.items() if v["panels"][panel]["n"]}
    n,groups,lines=sum(r["n"] for r in scope.values()),len(scope),sum(r["lines"] for r in scope.values())
    a,b,c=PANELS[panel]
    ready=n>=a and groups>=b and lines>=c
    tests={}
    for j,k in enumerate(CONTRASTS):
        tests[k]={}
        for i,name in enumerate(LEVELS):
            by_group={g:r["contrasts"][k][name]/r["n"] for g,r in scope.items()}
            tests[k][name]=memory.infer(by_group,seed+10*j+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=groups,lines=lines,passes=ready),tests=tests)


def verdict(views):
    statuses=[v["panels"][p]["tests"]["DIRECTION"]["LINE_MIN"]["status"]
              for v in views.values() for p in ("FULL","CHANGED_ONLY")]
    if "UNASSESSABLE" in statuses:
        return "UNASSESSABLE_CHANGED_READING_SCOPE"
    absolute=[v["panels"]["FULL"]["tests"]["DIRECTED_OVER_CAL_CLOCK"]["LINE_MIN"]["status"]
              for v in views.values()]
    if all(s=="POSITIVE" for s in (*statuses,*absolute)):
        return "DIRECTION_SURVIVES_INTACT_READING_CHOICES"
    if all(s in ("EQUIVALENT","NEGATIVE") for s in statuses):
        return "DIRECTION_NOT_RETAINED_AFTER_READING_FLOOR"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    by_group,census,digest=align(material,audit,budget)
    if not owned:
        assert [len(material[v]) for v in VIEWS]==[5000,12676]
        assert census["common"]==679
    checkpoint(dict(stage="MATCHED_ROSTER",**census))
    views={}
    for vi,v in enumerate(VIEWS):
        book,fits={},{}
        for fold in range(5):
            held=sorted(g for g in by_group if folds[g]==fold)
            if not held:
                continue
            train=sorted(set(by_group)-set(held))
            assert train and not set(held)&set(train)
            data=[r for g in train for line in by_group[g] for r in line[vi+1]]
            assert all(r["fold"]!=fold for r in data)
            forecast,_novel,info=previous.fitted_laws(data,CAP,audit,budget)
            fits[str(fold)]=dict(train=train,held=held,train_words=len(data),model=info)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g]=score_group(by_group[g],forecast,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",fit_view=v,group=g,lines=len(by_group[g])))
        assert set(book)==set(by_group)
        views[v]=dict(ledger=book,fits=fits,panels={k:assess(book,k,2148000+1000*vi+100*j,audit)
                                                  for j,k in enumerate(PANELS)})
    return dict(outcome=verdict(views),census=census,alignment_sha256=digest,views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    for audit in (False,True):
        assert readings((-2.,3.),(4.,-1.),audit)==dict(ZL=1.,IT=3.,LINE_MIN=1.,LINE_MAX=3.,POSITION_MIN=-3.)
        assert readings((1.,2.),(1.,2.),audit)=={k:3. for k in LEVELS}
        assert not assess({},"FULL",2148000,audit)["support"]["passes"]


def owned_records():
    saved=list(grouped.owned_records())
    left={r["locus_id"]:r for r,_,_ in saved if r["source"]=="ZL"}
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for r,split,folds in saved:
        loc=r["locus_id"]
        if r["source"]=="IT" and loc in left:
            original=left[loc]
            words,units,spans=map(list,(original["tokens"],original["units"],original["spans"]))
            index=int(loc.rsplit(".",1)[1])
            if len(words)>=6 and index%3==0:
                w=words[3]
                word=("b" if w[0]!="b" else "c")+w[1:]
                words[3]=word
                units[3]=[literals[c] for c in word]
                spans[3]=[dict(start=j,end=j+1,code=literals[c],rule_line=1) for j,c in enumerate(word)]
            r=r|dict(tokens=words,units=units,spans=spans)
        yield r,split,folds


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
        assert all(panel["support"]["passes"] for view in result["views"].values()
                   for panel in view["panels"].values())
        assert result["census"]["changed_words"]>=80
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["different exact whole-line and positionwise envelope controls",
                     "fixed per-witness complete-flow fits with preserved roles and widths",
                     "both full invented paired paths with disagreement coverage"]))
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
