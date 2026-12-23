"""Compare complete-word and local probabilities at optional same-tape cuts."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb, fsum, log2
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
from tools import E2129 as earlier, E2139 as wordfit

base,page,encode,markers=earlier.base,earlier.page,earlier.encode,earlier.markers
grouped,fragments,memory=earlier.grouped,earlier.fragments,earlier.memory
SOURCE,HARD_SECONDS=earlier.SOURCE,earlier.HARD_SECONDS
OUT="results/E2140"
REG="data/metadata/E2140_registration.json"
PROTOCOL="experiments/E2140_OPTIONAL_COMPLETE_WORD_PROTOCOL.md"
CODE="tools/E2140.py"
CAP=48
MODELS=("DOC","FREQ","AWARE","TYPED2","LOCAL","FAIR")
PANELS={"ALL":(120,15,30),"MULTI_OPTION":(100,15,20)}
CONTRASTS={"DOC_OVER_LOCAL":(0,4),"DOC_OVER_FAIR":(0,5),"LOCAL_OVER_FAIR":(4,5),
           "AWARE_OVER_DOC":(2,0),"FREQ_OVER_DOC":(1,0),"DOC_OVER_TYPED2":(0,3),
           "AWARE_OVER_FAIR":(2,5),"FREQ_OVER_FAIR":(1,5),"TYPED2_OVER_FAIR":(3,5)}


def optional_projection(raw,split,folds,budget):
    original=fragments.alternatives(raw,split,folds,budget)
    strict,apart,merged=[original["ZL_EVA"][p] for p in fragments.POLICIES]
    it=original["IT_EVA"]["strict-v1"]
    assert original["IT_EVA"]["uncertain-split-v1"]==it==original["IT_EVA"]["uncertain-join-v1"]
    matching=apart.keys()&merged.keys()
    census=Counter()
    groups=defaultdict(list)
    mismatches=[]
    attributions=Counter()
    new_exclusions=[]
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
        optional=sorted(upper-lower)
        attributions["old_optional"]+=len(optional)
        first=min(lower,default=0)
        if first==0 or min(upper)!=first:
            why="first_boundary_can_change"
        else:
            required=sorted(lower-{first})
            ordered=[first,*required,len(tape)]
            why="width_cap" if max(q-p for p,q in zip(ordered,ordered[1:]))>CAP else None
        if why:
            attributions[why]+=1
            attributions[why+"_sites"]+=len(optional)
            new_exclusions.append([locus,why])
            continue
        assert optional and min(optional)>first
        groups[a[0]].append(dict(locus=locus,page=a[1],fold=a[2],tape=tape[first:],
            required=tuple(c-first for c in required),optional=tuple(c-first for c in optional),
            target=tuple(c-first for c in optional if c in truth),first_width=first))
        attributions["accepted_lines"]+=1
        attributions["accepted_sites"]+=len(optional)
    assert len(matching)==census["unchanged_zl"]+census["changed_zl"]
    assert census["changed_zl"]==len(mismatches)+census["eligible"]
    return groups,dict(counts=dict(census),only_split=sorted(apart.keys()-matching),
                       only_join=sorted(merged.keys()-matching),mismatches=mismatches,
        tail_screen=dict(attributions),tail_exclusions=new_exclusions)


def lattice(line,forecast,local):
    tape=line["tape"]
    end=len(tape)
    required=line["required"]
    optional=set(line["optional"])
    vertices=(0,*sorted(set(required)|optional),end)
    edges=[[] for _ in vertices]
    for i,left in enumerate(vertices[:-1]):
        next_required=bisect_right(required,left)
        limit=required[next_required] if next_required<len(required) else end
        for j in range(i+1,len(vertices)):
            right=vertices[j]
            if right>limit:
                break
            role="SECOND" if i==0 else "LAST" if right==end else "INTERIOR"
            w=tape[left:right]
            assert 1<=len(w)<=CAP
            pred=forecast(w,role)[0]
            k=int(right in optional)
            loc=local(tape[right-1],tape[right])[4] if k else 0.
            weight=np.array((pred[2],pred[0],pred[1],pred[3],loc,0.))
            assert np.all(np.isfinite(weight))
            edges[i].append((j,k,weight))
    assert all(edges[:-1])
    return vertices,edges


def line_coefficients(edges,maximum,audit):
    shape=(len(edges),maximum+1,len(MODELS))
    terms=np.full(shape,-np.inf)
    if audit:
        terms[-1,0]=0.
        for i in range(len(edges)-2,-1,-1):
            for j,k,weight in reversed(edges[i]):
                terms[i,k:]=np.logaddexp2(terms[i,k:],terms[j,:maximum+1-k]+weight)
        return terms[0]
    terms[0,0]=0.
    for i,neighbors in enumerate(edges):
        for j,k,weight in neighbors:
            terms[j,k:]=np.logaddexp2(terms[j,k:],terms[i,:maximum+1-k]+weight)
    return terms[-1]


def line_scores(line,forecast,local,audit):
    vertices,edges=lattice(line,forecast,local)
    steps={at:i for i,at in enumerate(vertices)}
    trail=[0,*sorted((*line["required"],*line["target"])),len(line["tape"])]
    weighted=[]
    reference_role=grouped.prior.whole.prior.prefix.role
    for word_i,(left,right) in enumerate(zip(trail,trail[1:]),1):
        j=steps[right]
        _,k,w=next(x for x in edges[steps[left]] if x[0]==j)
        assert k==int(right in line["target"])
        role="SECOND" if left==0 else "LAST" if j==len(vertices)-1 else "INTERIOR"
        assert role==reference_role(word_i,len(trail))
        weighted.append(w)
    expected=np.array([fsum(w[m] for w in weighted) for m in range(len(MODELS))])
    m=len(line["optional"])
    normal=line_coefficients(edges,m,audit)
    assert np.all(np.isfinite(normal))
    assert max(abs(normal[k,-1]-log2(comb(m,k))) for k in range(m+1))<1e-9
    return normal,expected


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


def group_record(events,forecast,local,audit,budget):
    tested=[]
    for event in events:
        budget()
        p,value=line_scores(event,forecast,local,audit)
        tested.append((event,p,value))
    panels={}
    for panel in PANELS:
        fits=tested if panel=="ALL" else [x for x in tested if len(x[0]["optional"])>=2]
        n=sum(len(x[0]["optional"]) for x in fits)
        k=sum(len(x[0]["target"]) for x in fits)
        scores=[0.]*len(MODELS)
        if 0<k<n:
            z=convolve_lines([p for _,p,_ in fits],audit)
            assert z.shape==(n+1,len(MODELS)) and np.all(np.isfinite(z))
            scores=[fsum(x[2][i] for x in fits)-float(z[k,i]) for i in range(len(MODELS))]
            assert max(scores)<=1e-8 and abs(scores[-1]+log2(comb(n,k)))<1e-8
            scores[-1]=-log2(comb(n,k))
        panels[panel]=dict(n=n,k=k,informative=0<k<n,scores=scores,lines=len(fits),
                            pages=len({x[0]["page"] for x in fits}))
    fingerprints=[[r["locus"],r["first_width"],len(r["tape"]),r["required"],r["optional"],r["target"]] for r in events]
    return dict(panels=panels,identity_sha256=sha256(encode(fingerprints)).hexdigest(),events=fingerprints)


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
    main=tests["DOC_OVER_LOCAL"]["status"]
    doc=tests["DOC_OVER_FAIR"]["status"]
    local=tests["LOCAL_OVER_FAIR"]["status"]
    if main=="UNASSESSABLE":
        return "UNASSESSABLE"
    if main==doc=="POSITIVE":
        return "COMPLETE_WORD_CUES_PREFERRED"
    if main=="NEGATIVE" and local=="POSITIVE":
        return "LOCAL_CUES_PREFERRED"
    if main=="EQUIVALENT" and local=="POSITIVE":
        return "LOCAL_CUES_SUFFICIENT"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    zl=material["ZL_EVA"]
    assert len(zl)==5000 and len(material["IT_EVA"])==12676
    candidates,source=optional_projection(raw,split,folds,budget)
    if not owned:
        assert source["counts"]["eligible"]==300 and source["tail_screen"]["old_optional"]==432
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
        fits[str(fold)]=dict(train=sorted(train),held=sorted(held),train_slots=len(training),
                             dictionary=known,aware=extra,word=meta,local=local_meta)
        checkpoint(dict(stage="FIT_SEALED",fold=fold))
        for g in sorted(held):
            trials=candidates[g]
            assert all(r["fold"]==fold for r in trials) and g not in book
            book[g]=group_record(trials,forecast,local,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",group=g,lines=len(trials)))
    assert set(book)==set(candidates)
    panels={p:assess(book,p,2140000+100*j,audit) for j,p in enumerate(PANELS)}
    return dict(outcome=verdict(panels),panels=panels,ledger=book,fits=fits,correspondence=source,
                source_policy_counts=policy,protected_access=False)


def qualify():
    earlier.qualify()
    from itertools import combinations

    def forecast(w,role):
        a=-float(len(w))*(1. if role=="SECOND" else .4)
        return ((a-.2,a-.1,a,a+.2,a),0,0.,0.)

    def local(a,b):
        return (0.,0.,0.,0.,float(a!=b)/3.,0.)

    line=dict(tape="abhbbc",required=(3,),optional=(1,2,4),target=(1,4))
    alt=dict(tape="baca",required=(),optional=(1,3),target=(3,))
    explicit=[]
    for event in (line,alt):
        vertices,edges=lattice(event,forecast,local)
        table={(vertices[i],vertices[j]):w for i,s in enumerate(edges) for j,k,w in s}
        complete=[]
        for k in range(len(event["optional"])+1):
            choices=[]
            for picks in combinations(event["optional"],k):
                order=[0,*sorted((*event["required"],*picks)),len(event["tape"])]
                choices.append(np.sum([table[a,b] for a,b in zip(order,order[1:])],axis=0))
            complete.append(choices)
        exact=np.array([np.logaddexp2.reduce(w,axis=0) for w in complete])
        for audit in (False,True):
            actual,_=line_scores(event,forecast,local,audit)
            assert max(abs(actual-exact).ravel())<1e-12
        explicit.append(complete)
    first,second=explicit
    pairs=defaultdict(list)
    for n,roots in enumerate(first):
        for k,leaves in enumerate(second):
            pairs[n+k].extend(a+b for a in roots for b in leaves)
    truth=np.array([np.logaddexp2.reduce(pairs[k],axis=0) for k in sorted(pairs)])
    terms=[np.array([np.logaddexp2.reduce(v,axis=0) for v in w]) for w in explicit]
    for audit in (False,True):
        found=convolve_lines(terms,audit)
        assert max(abs(found-truth).ravel())<1e-12
    assert verdict({p:assess({},p,2140000,True) for p in PANELS})=="UNASSESSABLE"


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
                 complete=receipt, checks=["exact same-tape cross-transcription cut mapping",
                     "shared first boundary, original prospective word roles and conditional count",
                     "independent forward/backward line and group weights with exhaustive planted masks",
                     "the complete original invented source, fit and verification routes"]))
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
