"""Compare continuous and independent word probabilities at the same optional cuts."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb, fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2140 as previous
from src.statistics.continuous_line import ContinuousLine, render

earlier,wordfit=previous.earlier, previous.wordfit

base,page,encode,markers=earlier.base,earlier.page,earlier.encode,earlier.markers
grouped,fragments,memory=earlier.grouped,earlier.fragments,earlier.memory
SOURCE,HARD_SECONDS=earlier.SOURCE,earlier.HARD_SECONDS
OUT="results/E2141"
REG="data/metadata/E2141_registration.json"
PROTOCOL="experiments/E2141_CONTINUOUS_OPTIONAL_SPACE_PROTOCOL.md"
CODE="tools/E2141.py"
CAP=48
MODELS=(*previous.MODELS,"CONTINUOUS","ISOLATED")
PANELS={**previous.PANELS,"ADJACENT":(100,15,20)}
CONTRASTS={"CONTINUOUS_OVER_DOC":(6,0),"CONTINUOUS_OVER_FAIR":(6,5),
           "CONTINUOUS_OVER_ISOLATED":(6,7),"ISOLATED_OVER_LOCAL":(7,4),
           "ISOLATED_OVER_FAIR":(7,5),"DOC_OVER_FAIR":(0,5),
           "TYPED2_OVER_FAIR":(3,5),"LOCAL_OVER_FAIR":(4,5),
           "CONTINUOUS_OVER_TYPED2":(6,3)}
LOG2=log(2.)


def has_adjacent(line):
    offsets=line["optional"]
    return any(b-a==1 for a,b in zip(offsets,offsets[1:]))


def continuous_weights(model,line,audit):
    tape=line["tape"]
    required=set(line["required"])
    optional=set(line["optional"])
    chosen=set(line["target"])
    m=len(optional)
    answer=model.predict_mask(tape)
    first=answer["initial_log_factor"]/LOG2
    ends=np.asarray(answer["terminal_logs"])/LOG2
    matrices=np.asarray(answer["potentials"])/LOG2
    states=np.full((m+1,2),-np.inf)
    gap_states=[(1,) if i in required else (0,1) if i in optional else (0,)
                for i in range(1,len(tape))]
    if audit:
        states[0]=ends
        for i in range(len(gap_states)-1,-1,-1):
            result=np.full_like(states,-np.inf)
            for b in gap_states[i]:
                extra=int(b and i+1 in optional)
                result[extra:]=np.logaddexp2(result[extra:],states[:m+1-extra,b,None]+matrices[i,:,b])
            states=result
        mass=states[:,1]+first
    else:
        states[0,1]=first
        for i,allowed in enumerate(gap_states):
            result=np.full_like(states,-np.inf)
            for b in allowed:
                extra=int(b and i+1 in optional)
                values=states[:m+1-extra]+matrices[i,:,b]
                result[extra:,b]=np.logaddexp2(values[:,0],values[:,1])
            states=result
        mass=np.logaddexp2(states[:,0]+ends[0],states[:,1]+ends[1])
    assert np.all(np.isfinite(mass))
    current=1
    terms=[first]
    for i,weights in enumerate(matrices,1):
        observed=int(i in required or i in chosen)
        assert observed in gap_states[i-1]
        terms.append(weights[current,observed])
        current=observed
    terms.append(ends[current])
    direct=model.log_probability(render(tape,sorted(required|chosen)))/LOG2
    assert abs(direct-fsum(terms))<1e-9
    return mass,direct


def line_scores(line,forecast,local,model,audit):
    word,held=previous.line_scores(line,forecast,local,audit)
    mass,direct=continuous_weights(model,line,audit)
    tape,required=line["tape"],set(line["required"])
    all_omitted=model.log_probability(render(tape,sorted(required)))/LOG2
    cuts={i:model.log_probability(render(tape,sorted(required|{i})))/LOG2-all_omitted
          for i in line["optional"]}
    solo=np.asarray([all_omitted+earlier.log_partition(list(cuts.values()),k,audit)
                     for k in range(len(cuts)+1)])
    selected=all_omitted+fsum(cuts[i] for i in line["target"])
    if not has_adjacent(line):
        assert np.max(np.abs(mass-solo))<1e-8 and abs(direct-selected)<1e-8
    return np.column_stack((word,mass,solo)),np.concatenate((held,[direct,selected]))


def convolve_lines(terms,audit):
    current=np.zeros((1,len(MODELS)))
    order=list(reversed(terms)) if audit else terms
    for item in order:
        combined=np.full((len(current)+len(item)-1,len(MODELS)),-np.inf)
        if audit:
            for j,a in enumerate(item):
                combined[j:j+len(current)]=np.logaddexp2(combined[j:j+len(current)],current+a)
        else:
            for k,b in enumerate(current):
                combined[k:k+len(item)]=np.logaddexp2(combined[k:k+len(item)],item+b)
        current=combined
    return current


def group_record(events,forecast,local,model,audit,budget):
    tested=[]
    for event in events:
        budget()
        p,value=line_scores(event,forecast,local,model,audit)
        tested.append((event,p,value))
    panels={}
    for panel in PANELS:
        if panel=="ALL":
            fits=tested
        elif panel=="MULTI_OPTION":
            fits=[x for x in tested if len(x[0]["optional"])>=2]
        else:
            fits=[x for x in tested if has_adjacent(x[0])]
        n=sum(len(x[0]["optional"]) for x in fits)
        k=sum(len(x[0]["target"]) for x in fits)
        scores=[0.]*len(MODELS)
        if 0<k<n:
            z=convolve_lines([p for _,p,_ in fits],audit)
            assert z.shape==(n+1,len(MODELS)) and np.all(np.isfinite(z))
            scores=[fsum(x[2][i] for x in fits)-float(z[k,i]) for i in range(len(MODELS))]
            fair=MODELS.index("FAIR")
            assert max(scores)<=1e-8 and abs(scores[fair]+log2(comb(n,k)))<1e-8
            scores[fair]=-log2(comb(n,k))
        panels[panel]=dict(n=n,k=k,informative=0<k<n,scores=scores,lines=len(fits),
                            pages=len({x[0]["page"] for x in fits}))
    fingerprints=[[r["locus"],r["first_width"],len(r["tape"]),r["required"],r["optional"],r["target"]] for r in events]
    return dict(panels=panels,identity_sha256=sha256(encode(fingerprints)).hexdigest(),events=fingerprints,
                adjacent_lines=sum(has_adjacent(e) for e in events))


def assess(book,panel,seed,audit):
    all_={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    live={g:r for g,r in all_.items() if r["informative"]}
    n=sum(r["n"] for r in live.values())
    k=sum(r["k"] for r in live.values())
    a,b,c=PANELS[panel]
    ready=n>=a and len(live)>=b and min(k,n-k)>=c
    tests={}
    for i,(label,(plus,minus)) in enumerate(CONTRASTS.items()):
        delta={g:(r["scores"][plus]-r["scores"][minus])/r["n"] for g,r in live.items()}
        tests[label]=memory.infer(delta,seed+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    support=dict(slots=n,groups=len(live),retained=k,omitted=n-k,passes=ready,
                 offered=sum(r["n"] for r in all_.values()),all_groups=len(all_))
    return dict(support=support,tests=tests)


def verdict(panels):
    tests=panels["ALL"]["tests"]
    main=tests["CONTINUOUS_OVER_DOC"]["status"]
    continuous=tests["CONTINUOUS_OVER_FAIR"]["status"]
    doc=tests["DOC_OVER_FAIR"]["status"]
    if main=="UNASSESSABLE":
        return "UNASSESSABLE"
    if main==continuous=="POSITIVE":
        return "CONTINUOUS_CUES_PREFERRED"
    if main=="NEGATIVE" and doc=="POSITIVE":
        return "COMPLETE_WORD_CUES_PREFERRED"
    if main=="EQUIVALENT" and doc=="POSITIVE":
        return "COMPLETE_WORD_CUES_SUFFICIENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    zl=material["ZL_EVA"]
    assert len(zl)==5000 and len(material["IT_EVA"])==12676
    candidates,source=previous.optional_projection(raw,split,folds,budget)
    if not owned:
        assert source["counts"]["eligible"]==300 and source["tail_screen"]["old_optional"]==432
        assert source["tail_screen"]["accepted_lines"]==246 and source["tail_screen"]["accepted_sites"]==338
    fits,book={},{}
    for fold in range(5):
        training=[r for r in zl if r["fold"]!=fold]
        train={r["group"] for r in training}
        held={g for g in candidates if folds[g]==fold}
        assert train and not train&held
        (freq,doc),known=wordfit.dictionaries.prepare(training,audit,budget)
        aware,extra=wordfit.ranked_aware(wordfit.training_lines(training),doc,freq,audit,budget)
        forecast,_,meta=wordfit.fitted_laws(training,(freq,aware,doc),CAP,audit,budget)
        local,local_meta=earlier.fit(training,audit)
        train_lines=wordfit.training_lines(training)
        model=ContinuousLine([tuple(" ".join(ws)) for ws in train_lines],grouped.ALPHABET)
        model_snapshot=sha256(encode(model.snapshot())).hexdigest()
        fits[str(fold)]=dict(train=sorted(train),held=sorted(held),train_slots=len(training),
                             dictionary=known,aware=extra,word=meta,local=local_meta,
                             continuous_sha256=model_snapshot,train_lines=len(train_lines))
        checkpoint(dict(stage="FIT_SEALED",fold=fold))
        for g in sorted(held):
            trials=candidates[g]
            assert all(r["fold"]==fold for r in trials) and g not in book
            book[g]=group_record(trials,forecast,local,model,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",group=g,lines=len(trials)))
    assert set(book)==set(candidates)
    panels={p:assess(book,p,2141000+100*j,audit) for j,p in enumerate(PANELS)}
    return dict(outcome=verdict(panels),panels=panels,ledger=book,fits=fits,correspondence=source,
                source_policy_counts=policy,protected_access=False)


def qualify():
    previous.qualify()
    from itertools import combinations
    words=("ab aba bab","a baa bb","baba ab ab","aa ba abb","baa ab","aba bba","abab","ab a b")
    model=ContinuousLine([tuple(s) for s in words],"ab")
    adjacent=dict(tape="abababba",required=(5,),optional=(1,2,6),target=(2,6))
    isolated=dict(tape="abababba",required=(5,),optional=(1,3,6),target=(1,6))
    for line in (adjacent,isolated):
        choices=line["optional"]
        required=set(line["required"])
        sums=[]
        empty=model.log_probability(render(line["tape"],sorted(required)))/LOG2
        individual={i:model.log_probability(render(line["tape"],sorted(required|{i})))/LOG2-empty
                    for i in choices}
        largest=0.
        for k in range(len(choices)+1):
            values=[]
            for selected in combinations(choices,k):
                z=model.log_probability(render(line["tape"],sorted(required|set(selected))))/LOG2
                largest=max(largest,abs(z-empty-fsum(individual[i] for i in selected)))
                values.append(z)
            sums.append(float(np.logaddexp2.reduce(values)))
        for audit in (False,True):
            mass,_=continuous_weights(model,line,audit)
            assert np.max(np.abs(mass-sums))<1e-12
        assert largest>1e-3 if line is adjacent else largest<1e-12
    assert verdict({p:assess({},p,2141000,True) for p in PANELS})=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    earlier.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in earlier.owned_records():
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
                 complete=receipt, checks=["same optional target and independent word likelihood replay",
                     "proper continuous separator potentials and stopped path sums",
                     "all tiny count coefficients and exact nonadjacent factorization",
                     "original full invented phase pipelines and independent receipt checks"]))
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
