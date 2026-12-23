"""Check recorded word masks under documented and frequency fragment dictionaries."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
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
from tools import E2122 as covers, E2136 as dictionaries

fixed,grouped,memory = covers.fixed,covers.grouped,covers.memory
base,page,encode,markers = covers.base,covers.page,covers.encode,covers.markers
SOURCE,VIEWS,HARD_SECONDS = covers.SOURCE,covers.VIEWS,covers.HARD_SECONDS
OUT = "results/E2138"
REG = "data/metadata/E2138_registration.json"
PROTOCOL = "experiments/E2138_DICTIONARY_BOUNDARY_COMPATIBILITY_PROTOCOL.md"
CODE = "tools/E2138.py"
PANELS={"FULL":(300,20),"MATCHED_PRUNING":(100,15)}
MODELS=("documented","frequency")
MARGIN=.01
FIELDS=("n","words","signs","genuine","possible","doc_violations","freq_violations",
        "both","doc_only","freq_only","doc_pruned","freq_pruned","doc_lost","freq_lost",
        "doc_excess","freq_excess","doc_joint_only","freq_joint_only")


def indices(pieces,audit):
    def bucket(strings):
        if not audit:
            return covers.fragments.buckets(strings)
        lut=defaultdict(list)
        for s in sorted(strings):
            lut[s[-1]].append(s)
        return lut
    return bucket(pieces),bucket([s[::-1] for s in pieces])


def cover_result(words, indices_pair, audit):
    tape="".join(words)
    cuts=list(accumulate(map(len,words[:-1])))
    left_index,right_index=indices_pair
    prefix_min=covers.reverse_levels if audit else covers.fragments.assemble
    left=prefix_min(tape,left_index)
    right=prefix_min(tape[::-1],right_index)
    optimum=left[-1]
    assert optimum==right[-1] and 0<optimum<=len(tape)
    rejected=[i for i in range(1,len(tape)) if left[i]+right[len(tape)-i]>optimum]
    forced=sum(prefix_min(w,left_index)[-1] for w in words)
    excess=forced-optimum
    lost=sorted(set(rejected)&set(cuts))
    assert excess>=0 and (not lost or excess>0) and len(rejected)<=len(tape)-optimum
    return dict(shortest=optimum,extra=excess,pruned=rejected,recorded_lost=lost)


def row_summary(record):
    doc=record["documented"]
    freq=record["frequency"]
    d,f=doc["extra"]>0,freq["extra"]>0
    return dict(n=1,words=len(record["cuts"])+1,signs=record["length"],
                genuine=len(record["cuts"]),possible=record["length"]-1,
                doc_violations=int(d),freq_violations=int(f),both=int(d and f),
                doc_only=int(d and not f),freq_only=int(f and not d),
                doc_pruned=len(doc["pruned"]),freq_pruned=len(freq["pruned"]),
                doc_lost=len(doc["recorded_lost"]),freq_lost=len(freq["recorded_lost"]),
                doc_excess=doc["extra"],freq_excess=freq["extra"],
                doc_joint_only=int(d and not doc["recorded_lost"]),
                freq_joint_only=int(f and not freq["recorded_lost"]))


def case_book(rows, fitted, audit, budget):
    by_line=defaultdict(list)
    for r in rows:
        by_line[r["locus"]].append(r)
    panels={name:Counter() for name in PANELS}
    ledger=[]
    proof=sha256()
    for line,value in sorted(by_line.items()):
        budget()
        material=sorted(value,key=lambda r:r["i"])
        assert [r["i"] for r in material]==list(range(1,len(value)+1))
        words=tuple(r["word"] for r in material)
        widths=list(map(len,words))
        record=dict(locus=line,length=sum(widths),cuts=list(accumulate(widths[:-1])))
        for name,index in zip(MODELS,fitted,strict=True):
            record[name]=cover_result(words,index,audit)
        tally=row_summary(record)
        if tally["genuine"]:
            panels["FULL"].update(tally)
            if tally["doc_pruned"]==tally["freq_pruned"]:
                panels["MATCHED_PRUNING"].update(tally)
        else:
            assert tally["doc_violations"]==tally["freq_violations"]==0
        proof.update(encode(record))
        ledger.append(record)
    assert sum(len(z["cuts"])+1 for z in ledger)==len(rows)
    return dict(lines=ledger,all_words=len(rows),roster_sha256=proof.hexdigest(),
                panels={p:{key:c[key] for key in FIELDS} for p,c in panels.items()})


def assess(book,panel,seed,audit):
    active={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    counts=Counter()
    for material in active.values():
        counts.update(material)
    n,g=counts["n"],len(active)
    m,k=PANELS[panel]
    support=dict(slots=n,groups=g,passes=n>=m and g>=k)
    diff={j:(r["freq_violations"]-r["doc_violations"])/r["n"] for j,r in active.items()}
    test=memory.infer(diff,seed,audit,MARGIN) if support["passes"] else dict(status="UNASSESSABLE")
    rate={label:(fsum(r[label+"_violations"]/r["n"] for r in active.values())/g if g else None)
          for label in ("doc","freq")}
    return dict(support=support,counts={key:counts[key] for key in FIELDS},test=test,group_rates=rate)


def verdict(views):
    if any(not z["fit"]["passes"] for v in views.values() for z in v["fits"].values()):
        return "UNASSESSABLE_DICTIONARY_SEPARATION"
    records=[v["panels"]["FULL"] for v in views.values()]
    states=[r["test"]["status"] for r in records]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    doc=all(r["counts"]["doc_violations"]==0 for r in records)
    freq=all(r["counts"]["freq_violations"]==0 for r in records)
    if doc and freq:
        return "BOTH_EXACTLY_KEEP_RECORDED_MASKS"
    if states==["POSITIVE"]*2:
        return "DOCUMENTED_BOUNDARY_CONSTRAINT_SURVIVES" if doc else "DOCUMENTED_RELATIVE_ONLY"
    if states==["NEGATIVE"]*2:
        return "FREQUENCY_BOUNDARY_CONSTRAINT_SURVIVES" if freq else "FREQUENCY_RELATIVE_ONLY"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=grouped.input_rows(raw,entries,audit,budget)
    views,plans={},{}
    for vi,view in enumerate(VIEWS):
        rows=original[view]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        fits,maps={},{}
        for fold in range(5):
            build=[r for r in rows if r["fold"]!=fold]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==fold}
            assert train and held and not train&held and train|held==set(groups)
            (freq,doc),proof=dictionaries.prepare(build,audit,budget)
            fits[str(fold)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=proof)
            maps[fold]=(indices(doc,audit),indices(freq,audit))
            checkpoint(dict(stage="FIT_SEALED",view=view,fold=fold,replaced=proof["replaced"]))
        views[view]=dict(full_words=len(rows),source_lines=len(entries[view]),fits=fits,ledger={},panels={})
        plans[view]=(maps,groups)
    if all(f["fit"]["passes"] for v in views.values() for f in v["fits"].values()):
        for vi,view in enumerate(VIEWS):
            maps,groups=plans[view]
            book={}
            for group,rows in sorted(groups.items()):
                book[group]=case_book(rows,maps[folds[group]],audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=group,lines=len(book[group]["lines"])))
            views[view]["ledger"]=book
            assert sum(len(r["lines"]) for r in book.values())==views[view]["source_lines"]
            if not owned:
                assert views[view]["source_lines"]==(682,1575)[vi]
            views[view]["panels"]={p:assess(book,p,2138000+1000*vi+100*i,audit)
                                    for i,p in enumerate(PANELS)}
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    dictionaries.qualify()
    for audit in (False,True):
        doc=indices(("a","b","c","ab"),audit)
        freq=indices(("a","b","c","bc"),audit)
        a,b=(cover_result(("ab","c"),f,audit) for f in (doc,freq))
        assert a==dict(shortest=2,extra=0,pruned=[1],recorded_lost=[])
        assert b==dict(shortest=2,extra=1,pruned=[2],recorded_lost=[2])
        combined=indices(("a","b","c","ab","bc"),audit)
        assert cover_result(("a","b","c"),combined,audit)==dict(
            shortest=2,extra=1,pruned=[],recorded_lost=[])
        assert cover_result(("abc",),combined,audit)["extra"]==0
    cases=(("POSITIVE",0,20,"DOCUMENTED_BOUNDARY_CONSTRAINT_SURVIVES"),
           ("POSITIVE",1,20,"DOCUMENTED_RELATIVE_ONLY"),
           ("NEGATIVE",20,0,"FREQUENCY_BOUNDARY_CONSTRAINT_SURVIVES"),
           ("EQUIVALENT",0,0,"BOTH_EXACTLY_KEEP_RECORDED_MASKS"),
           ("EQUIVALENT",1,1,"OPEN_OR_MIXED"),("UNASSESSABLE",0,0,"UNASSESSABLE"))
    for outcome,d,f,answer in cases:
        x=dict(fits={"0":dict(fit=dict(passes=True))},panels={"FULL":dict(
            test=dict(status=outcome),counts=dict(doc_violations=d,freq_violations=f))})
        assert verdict({v:x for v in VIEWS})==answer


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            for r,split,folds in grouped.owned_records():
                stream.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["FULL"]["support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
               protected_payload_reads=0,complete=receipt,checks=["matched dictionary capacities",
                   "independent whole-tail shortest recurrences", "equal pruning but different cuts",
                   "joint-only incompatibility, exact primary branches and both full invented routes"]))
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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
