"""Forecast optional cut choices recorded by the other transcription."""
from collections import defaultdict, Counter
from math import fsum, log2, comb
import numpy as np
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2124 as fragments

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2129"
REG = "data/metadata/E2129_registration.json"
PROTOCOL = "experiments/E2129_OPTIONAL_CUT_PROJECTION_PROTOCOL.md"
CODE = "tools/E2129.py"
PANELS = {"ALL": (120,15,30), "INTERNAL": (100,15,20)}
MODELS = ("STOP","ONSET","PAIR","EDGES","FULL","FAIR")
CONTRASTS = {"FULL_OVER_EDGES":(4,3), "FULL_OVER_FAIR":(4,5), "EDGES_OVER_FAIR":(3,5),
             "STOP_OVER_FAIR":(0,5), "ONSET_OVER_FAIR":(1,5), "PAIR_OVER_FAIR":(2,5)}


def optional_projection(raw,split,folds,budget):
    original=fragments.alternatives(raw,split,folds,budget)
    strict,apart,merged=[original["ZL_EVA"][p] for p in fragments.POLICIES]
    it=original["IT_EVA"]["strict-v1"]
    assert original["IT_EVA"]["uncertain-split-v1"]==it==original["IT_EVA"]["uncertain-join-v1"]
    matching=apart.keys()&merged.keys()
    census=Counter()
    groups=defaultdict(list)
    mismatches=[]
    for locus in sorted(matching):
        budget()
        a,b=merged[locus],apart[locus]
        if a==b:
            census["unchanged_zl"]+=1
            continue
        census["changed_zl"]+=1
        tape="".join(a[-1])
        lower=set(fragments.offsets(a[-1])[1:-1])
        upper=set(fragments.offsets(b[-1])[1:-1])
        if a[:4]!=b[:4] or tape!="".join(b[-1]) or not lower<upper or locus in strict:
            reason="unusable_zl"
        elif locus not in it:
            reason="missing_it"
        else:
            target=it[locus]
            assert target[:3]==a[:3]
            if tape!="".join(target[-1]):
                reason="different_tape"
            else:
                truth=set(fragments.offsets(target[-1])[1:-1])
                if not lower<=truth:
                    reason="missing_shared"
                elif not truth<=upper:
                    reason="extra_it"
                else:
                    reason="eligible"
        census[reason]+=1
        if reason!="eligible":
            mismatches.append([locus,reason])
            continue
        for at in sorted(upper-lower):
            assert 1<=at<len(tape)
            left=sum(at>k for k in lower)
            right=len(lower)-left
            groups[a[0]].append(dict(locus=locus,page=a[1],fold=a[2],at=at,
                pair=(tape[at-1],tape[at]),target=at in truth,interior=left>=2 and right>=1))
    assert len(matching)==census["unchanged_zl"]+census["changed_zl"]
    assert census["changed_zl"]==len(mismatches)+census["eligible"]
    return groups,dict(counts=dict(census),only_split=sorted(apart.keys()-matching),
                       only_join=sorted(merged.keys()-matching),mismatches=mismatches)


def fit(rows,audit):
    alphabet,index=cuts.fixed.typed.ALPHABET,cuts.fixed.typed.INDEX
    chosen=[tuple(index[c] for c in r["word"]) for r in rows if r["role"]=="INTERIOR"]
    assert chosen
    start,laws=grouped.transitions(chosen,alphabet,audit)
    n=len(start)
    if audit:
        counter=Counter(x for w in chosen for x in w[1:])
        counts=np.array([counter[x] for x in range(n)])
    else:
        counts=np.bincount([x for w in chosen for x in w[1:]],minlength=n)
    pooled=(counts+1./n)/(counts.sum()+1.)
    one=laws[0,0]
    stop,onset,pair=cuts.factors(start,one,pooled)

    def score(left,right):
        a,b=index[left],index[right]
        s,u,p=stop[a],onset[b],pair[a,b]
        total=s+u+p
        if audit:
            direct=log2(one[a,n])+log2(start[b])-log2(one[a,b])
            assert abs(total-direct)<1e-10
            total=direct
        return (s,u,p,s+u,total,0.)

    return score,dict(interior_words=len(chosen),pooled_counts=counts.tolist())


def log_partition(weights,k,audit):
    n=len(weights)
    assert 0<=k<=n
    if audit:
        # Selecting k items is equivalent to omitting the other n-k.
        vals=[0.]+[-np.inf]*(n-k)
        for j,x in enumerate(reversed(weights)):
            new=vals[:]
            for r in range(1,min(n-k,j+1)+1):
                new[r]=np.logaddexp2(vals[r],vals[r-1]-x)
            vals=new
        return fsum(weights)+vals[-1]
    vals=[0.]+[-np.inf]*k
    for j,x in enumerate(weights):
        for r in range(min(k,j+1),0,-1):
            vals[r]=np.logaddexp2(vals[r],vals[r-1]+x)
    return vals[k]


def masked_scores(weights,selected,audit):
    n,k=len(weights),sum(selected)
    assert n==len(selected)
    if k==0 or k==n:
        return (0.,)*len(MODELS)
    columns=tuple(zip(*weights,strict=True))
    scores=[fsum(x for x,i in zip(ct,selected,strict=True) if i)-log_partition(ct,k,audit) for ct in columns]
    assert abs(scores[-1]+log2(comb(n,k)))<1e-9 and max(scores)<1e-9
    scores[-1]=-log2(comb(n,k))
    return tuple(scores)


def group_record(events,model,audit):
    panels={}
    for panel in PANELS:
        rows=events if panel=="ALL" else [r for r in events if r["interior"]]
        values=[model(*r["pair"]) for r in rows]
        targets=[r["target"] for r in rows]
        scores=masked_scores(values,targets,audit)
        n,k=len(rows),sum(targets)
        panels[panel]=dict(n=n,k=k,informative=0<k<n,scores=scores,
            lines=len({r["locus"] for r in rows}),pages=len({r["page"] for r in rows}))
    return dict(panels=panels,identity_sha256=sha256(encode(
        [[r["locus"],r["at"],r["target"],r["interior"]] for r in events])).hexdigest())


def assess(book,panel,seed,audit):
    entire={g:q["panels"][panel] for g,q in book.items() if q["panels"][panel]["n"]}
    informative={g:q for g,q in entire.items() if q["informative"]}
    n=sum(q["n"] for q in informative.values())
    k=sum(q["k"] for q in informative.values())
    m,groups,min_label=PANELS[panel]
    okay=n>=m and len(informative)>=groups and min(k,n-k)>=min_label
    tests={}
    for j,(name,(win,lose)) in enumerate(CONTRASTS.items()):
        values={g:(q["scores"][win]-q["scores"][lose])/q["n"] for g,q in informative.items()}
        tests[name]=memory.infer(values,seed+j,audit,cuts.MARGIN) if okay else dict(status="UNASSESSABLE")
    return dict(support=dict(sites=n,kept=k,not_kept=n-k,groups=len(informative),passes=okay),
                 total_sites=sum(q["n"] for q in entire.values()),total_groups=len(entire),tests=tests)


def verdict(panels):
    a=panels["ALL"]["tests"]
    new,full,edges=(a[k]["status"] for k in ("FULL_OVER_EDGES","FULL_OVER_FAIR","EDGES_OVER_FAIR"))
    if new=="UNASSESSABLE":
        return "UNASSESSABLE"
    if new=="POSITIVE" and full=="POSITIVE":
        return "OPTIONAL_PAIRED_CUT_GAIN"
    if new=="NEGATIVE" and edges=="POSITIVE":
        return "OPTIONAL_EDGE_LAW_FAVORED"
    if new=="EQUIVALENT" and edges=="POSITIVE":
        return "OPTIONAL_SINGLE_EDGE_SUFFICIENCY"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source_counts=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    projected=grouped.input_rows(raw,entries,audit,budget)
    zl=projected["ZL_EVA"]
    assert len(zl)==5000 and len(projected["IT_EVA"])==12676
    candidates,correspondence=optional_projection(raw,split,folds,budget)
    fits,book={},{}
    for fold in range(5):
        training=[r for r in zl if r["fold"]!=fold]
        train={r["group"] for r in training}
        held={g for g in candidates if folds[g]==fold}
        assert not (train&held)
        fitted,evidence=fit(training,audit)
        fits[str(fold)]=dict(train=sorted(train),held=sorted(held),fit=evidence,train_slots=len(training))
        checkpoint(dict(stage="FIT_SEALED",fold=fold))
        for g in sorted(held):
            trials=candidates[g]
            assert all(r["fold"]==fold for r in trials) and g not in book
            book[g]=group_record(trials,fitted,audit)
            checkpoint(dict(stage="GROUP_COMPLETE",group=g,n=len(trials)))
    assert set(candidates)==set(book)
    panels={key:assess(book,key,2129000+100*j,audit) for j,key in enumerate(PANELS)}
    return dict(outcome=verdict(panels),panels=panels,ledger=book,fits=fits,correspondence=correspondence,
                source_policy_counts=source_counts,protected_access=False)


def qualify():
    from itertools import combinations
    for n in range(1,9):
        weights=[(i*i-2*i+3)/5 for i in range(n)]
        for k in range(n+1):
            options=list(combinations(range(n),k))
            expected=log2(fsum(2.**fsum(weights[j] for j in opt) for opt in options))
            assert abs(log_partition(weights,k,False)-expected)<1e-10
            assert abs(log_partition(weights,k,True)-expected)<1e-10
    plate=[(0.,0.,x,0.,x,0.) for x in (-3,-2,2,3)]
    for auditor in (False,True):
        scores=masked_scores(plate,[False,False,True,True],auditor)
        assert scores[-2]>scores[3]
        assert masked_scores(plate,[True,True,False,False],auditor)[-2]<scores[3]
        assert masked_scores(plate,[False]*4,auditor)==(0.,)*len(MODELS)
        assert masked_scores(plate,[True]*4,auditor)==(0.,)*len(MODELS)
    assert verdict({p:assess({},p,2129000,True) for p in PANELS})=="UNASSESSABLE"


def owned_records():
    saved=list(grouped.owned_records())
    template=next(row for row,_,_ in saved if row["source"]=="ZL")
    for row,split,folds in saved:
        written=row["tokens"]
        if row["source"]=="ZL":
            for p in fragments.POLICIES:
                yield row|dict(view="ZL|"+p),split,folds
            continue
        page_id,line=row["locus_id"].rsplit(".",1)
        offset=int(line)
        chosen=None
        if len(written)>=6:
            if offset%2==0:
                merged=written[:3]+[written[3]+written[4]]+written[5:]
                chosen=(written,merged)
            elif len(written[3])>=2:
                separated=written[:3]+[written[3][:1],written[3][1:]]+written[4:]
                chosen=(separated,written)
        if chosen:
            row=row|dict(locus_id=page_id+"."+str(offset+40000),
                         source_line_start=row["source_line_start"]+40000,
                         source_line_end=row["source_line_end"]+40000)
        for p in fragments.POLICIES:
            yield row|dict(view="IT|"+p),split,folds
        if chosen:
            for p,words in zip(fragments.POLICIES[1:],chosen,strict=True):
                yield row|dict(source="ZL",source_sha256=template["source_sha256"],
                              alphabet=template["alphabet"],view="ZL|"+p,tokens=words),split,folds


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
        assert result["panels"]["ALL"]["support"]["passes"]
        assert result["correspondence"]["counts"]["eligible"]>300
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact same-tape cross-transcription optional cut mapping",
                     "independent conditional masks using selection and omission normalizers",
                     "planted cue directions, empty and full masks and both full invented routes"]))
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
