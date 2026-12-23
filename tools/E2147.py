"""Evaluate real sign combinations across spaces with both whole words retained."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, groupby
from math import fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2141 as previous
from src.statistics.continuous_line import ContinuousLine

grouped,memory = previous.grouped,previous.memory
base,page,encode,markers = previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS,HARD_SECONDS = grouped.SOURCE,grouped.VIEWS,previous.HARD_SECONDS
OUT = "results/E2147"
REG = "data/metadata/E2147_registration.json"
PROTOCOL = "experiments/E2147_ORDINARY_SPACE_WORD_ASSIGNMENT_PROTOCOL.md"
CODE = "tools/E2147.py"
PANELS = {"NONMARKERS": (140,18), "ALL_FLAG_MATCHED": (200,22), "EXACT_POSITION": (90,15)}
MODELS = ("POSITION", "FINAL", "POSITION_PLUS_FINAL", "CONTINUOUS", "FAIR")
CONTRASTS = {
    "JOINT_OVER_POSITION": (2,0),
    "JOINT_OVER_FAIR": (2,4),
    "POSITION_OVER_FAIR": (0,4),
    "CONTINUOUS_OVER_FAIR": (3,4),
    "CONTINUOUS_OVER_POSITION": (3,0),
    "FINAL_OVER_POSITION": (1,0),
    "JOINT_OVER_CONTINUOUS": (2,3),
}
SMOOTH = 20
LOG2 = log(2.)


def original_gaps(rows):
    lines = defaultdict(list)
    for r in rows:
        lines[r["locus"]].append(r)
    result = []
    for _,words in sorted(lines.items()):
        words.sort(key=lambda r:r["i"])
        assert [r["i"] for r in words]==list(range(1,len(words)+1))
        result.extend(zip(words,words[1:]))
    return result


def frame(gap):
    a,b=gap
    return a["role"],b["role"],len(a["word"]),len(b["word"])


def sources(gap):
    return gap[0]["word"][-1],gap[1]["word"][0]


def shape(fa,fb,ha,hb):
    return sorted(((fa=="y",ha=="q"),(fb=="y",hb=="q")))


def candidate_pairs(gaps,audit,budget):
    cells=defaultdict(list)
    for a,b in gaps:
        assert a["page"]==b["page"] and a["locus"]==b["locus"]
        cells[(a["page"],*frame((a,b)))].append((a,b))
    counts=Counter(gaps=len(gaps),pairs=0,same_line=0,same_sign=0,marker_change=0,eligible=0)
    for _,items in sorted(cells.items()):
        pairs=((items[i],items[j]) for i in range(len(items)) for j in range(i+1,len(items))) if audit else combinations(items,2)
        for first,second in pairs:
            counts["pairs"]+=1
            if counts["pairs"] % 256==0:
                budget()
            if first[0]["locus"]==second[0]["locus"]:
                counts["same_line"]+=1
                continue
            fa,ha=sources(first)
            fb,hb=sources(second)
            if fa==fb or ha==hb:
                counts["same_sign"]+=1
                continue
            if shape(fa,fb,ha,hb)!=shape(fa,fb,hb,ha):
                counts["marker_change"]+=1
                continue
            counts["eligible"]+=1
            yield first,second
    assert counts["pairs"]==sum(counts[k] for k in ("same_line","same_sign","marker_change","eligible"))
    yield dict(counts)


def fit_output(rows,audit,budget):
    gaps=original_gaps(rows)
    observations=[]
    for gap in gaps:
        tail,head=sources(gap)
        k=frame(gap)
        ordinal=gap[1]["i"]
        observations.append(((k,(*k,ordinal),(*k,tail),(*k,ordinal,tail)),head))
    all_heads=Counter(head for _,head in observations)
    assert all_heads and set(all_heads)<=set(grouped.ALPHABET)
    n_all=all_heads.total()
    layers=[]
    for j in range(4):
        if audit:
            s=sorted((keys[j],h) for keys,h in observations)
            layer={k:Counter(h for _,h in coll) for k,coll in groupby(s,key=lambda r:r[0])}
        else:
            layer=defaultdict(Counter)
            for keys,h in observations:
                layer[keys[j]][h]+=1
        sizes={k:c.total() for k,c in layer.items()}
        assert sum(sizes.values())==n_all
        layers.append((layer,sizes))
        budget()

    @lru_cache(maxsize=40000)
    def table(k,ordinal,tail,head):
        pooled=(all_heads[head]+Fraction(1,len(grouped.ALPHABET)))/(n_all+1)
        values=[]
        keys=(k,(*k,ordinal),(*k,tail),(*k,ordinal,tail))
        for j,((layer,sizes),key) in enumerate(zip(layers,keys,strict=True)):
            if j==0:
                prior=pooled
            elif j==3:
                prior=(values[1]+values[2])/2
            else:
                prior=values[0]
            count=layer.get(key)
            n,m=(0,0) if count is None else (sizes[key],count[head])
            values.append((m+SMOOTH*prior)/(n+SMOOTH))
        return tuple(values[1:])

    lines=previous.wordfit.training_lines(rows)
    continuous=ContinuousLine([tuple(" ".join(ws)) for ws in lines],grouped.ALPHABET)
    meta=dict(fit_gaps=n_all,fit_lines=len(lines),fit_cells=[len(layer) for layer,_ in layers],
              continuous_sha256=sha256(encode(continuous.snapshot())).hexdigest(),
              context_counts_sha256=sha256(encode([
                  [(key,sorted(c.items())) for key,c in sorted(layer.items())] for layer,_ in layers])).hexdigest())
    return table,continuous,meta


def normalized(actual,other,audit):
    if audit:
        high=max(actual,other)
        return actual-high-log2(fsum((2.**(actual-high),2.**(other-high))))
    return -float(np.logaddexp2(0.,other-actual))


def group_record(cases,table,continuous,audit,budget):
    @lru_cache(maxsize=18000)
    def whole(left,right):
        return continuous.log_probability(tuple(left+" "+right))/LOG2

    sums={name:[0.]*len(MODELS) for name in PANELS}
    counts=Counter()
    proof=sha256()
    for i,(a,b) in enumerate(cases):
        k=frame(a)
        assert k==frame(b) and a[0]["page"]==b[0]["page"]
        fa,ha=sources(a)
        fb,hb=sources(b)
        ia,ib=a[1]["i"],b[1]["i"]
        own1,own2=table(k,ia,fa,ha),table(k,ib,fb,hb)
        cross1,cross2=table(k,ia,fa,hb),table(k,ib,fb,ha)
        result=[normalized(log2(p*r),log2(q*s),audit)
                for p,r,q,s in zip(own1,own2,cross1,cross2,strict=True)]
        ca,cb=continuous.row_logs((fa," ")),continuous.row_logs((fb," "))
        own,other=(ca[ha]+cb[hb])/LOG2,(ca[hb]+cb[ha])/LOG2
        if audit:
            la,ra,lb,rb=(r["word"] for r in (*a,*b))
            direct,flipped=whole(la,ra)+whole(lb,rb),whole(la,rb)+whole(lb,ra)
            assert abs((direct-flipped)-(own-other))<1e-10
            own,other=direct,flipped
        result.extend((normalized(own,other,audit),-1.))
        assert all(np.isfinite(p) and p<=1e-10 for p in result)
        tags=["ALL_FLAG_MATCHED"]
        if "y" not in (fa,fb) and "q" not in (ha,hb):
            tags.append("NONMARKERS")
            if ia==ib:
                tags.append("EXACT_POSITION")
                assert own1[0]*own2[0]==cross1[0]*cross2[0] and abs(result[0]+1.)<1e-10
                result[0]=-1.
        for tag in tags:
            counts[tag]+=1
            sums[tag]=[x+y for x,y in zip(sums[tag],result,strict=True)]
        proof.update(encode([[(r["locus"],r["i"]) for r in (*a,*b)],tags,(ia,ib),
                             sha256(encode([r["word"] for r in (*a,*b)])).hexdigest()]))
        if i%128==0:
            budget()
    return dict(panels={p:dict(n=counts[p],scores=sums[p]) for p in PANELS},
                candidate_sha256=proof.hexdigest())


def assess(book,name,seed,audit):
    active={g:r["panels"][name] for g,r in book.items() if r["panels"][name]["n"]}
    n=sum(r["n"] for r in active.values())
    a,b=PANELS[name]
    ready=n>=a and len(active)>=b
    tests={}
    for i,(label,(x,y)) in enumerate(CONTRASTS.items()):
        values={g:(r["scores"][x]-r["scores"][y])/r["n"] for g,r in active.items()}
        tests[label]=memory.infer(values,seed+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=len(active),passes=ready),tests=tests)


def verdict(views):
    local=[c["panels"]["NONMARKERS"]["tests"] for c in views.values()]
    if any(s["JOINT_OVER_POSITION"]["status"]=="UNASSESSABLE" for s in local):
        return "UNASSESSABLE_ORDINARY_WORD_ASSIGNMENT"
    if all(s["JOINT_OVER_POSITION"]["status"]==s["JOINT_OVER_FAIR"]["status"]=="POSITIVE" for s in local):
        return "FINAL_SIGN_ADDS_OVER_POSITION"
    if all(s["JOINT_OVER_POSITION"]["status"] in ("EQUIVALENT","NEGATIVE") and
           s["POSITION_OVER_FAIR"]["status"]=="POSITIVE" for s in local):
        return "POSITION_SUFFICIENT_FOR_COMPARISON"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        census,roster={},{}
        for g,members in sorted(groups.items()):
            records=list(candidate_pairs(original_gaps(members),audit,budget))
            census[g]=dict(records.pop(),words=len(members))
            assert len(records)==census[g]["eligible"]
            if records:
                roster[g]=records
        assert sum(x["gaps"] for x in census.values())==(4318,11101)[vi]
        book,fits={},{}
        checkpoint(dict(stage="CANDIDATE_CENSUS",view=v,n=sum(map(len,roster.values())),groups=len(roster)))
        for fold in range(5):
            held=sorted(g for g in roster if folds[g]==fold)
            if not held:
                continue
            training=[r for r in rows if r["fold"]!=fold]
            train={r["group"] for r in training}
            assert train and not train.intersection(held)
            table,continuous,info=fit_output(training,audit,budget)
            fits[str(fold)]=dict(train=sorted(train),held=held,train_words=len(training),model=info)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g]=group_record(roster[g],table,continuous,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(roster[g])))
        assert set(book)==set(roster)
        views[v]=dict(census=census,ledger=book,fits=fits,
                      panels={p:assess(book,p,2147000+1000*vi+100*j,audit)
                              for j,p in enumerate(PANELS)})
    return dict(outcome=verdict(views),views=views,models=MODELS,
                source_policy_counts=policy,protected_access=False)


def qualify():
    assert shape("r","s","a","b")==shape("r","s","b","a")
    assert shape("y","s","q","a")!=shape("y","s","a","q")
    for audit in (False,True):
        p,q=normalized(-2.,-4.,audit),normalized(-4.,-2.,audit)
        assert abs(p-log2(.8))<1e-12 and abs(2.**p+2.**q-1.)<1e-12
        assert not assess({},"NONMARKERS",2147000,audit)["support"]["passes"]


def owned_records():
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        words,units,spans=map(list,(row["tokens"],row["units"],row["spans"]))
        line=int(row["locus_id"].rsplit(".",1)[1])
        if len(words)>=6:
            near=("tokar","abode") if line%2 else ("tokas","cbode")
            for i,w in enumerate(near,2):
                words[i]=w
                units[i]=[literals[c] for c in w]
                spans[i]=[dict(start=j,end=j+1,code=literals[c],rule_line=1) for j,c in enumerate(w)]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert result["outcome"] == "FINAL_SIGN_ADDS_OVER_POSITION"
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["joint marker shape and neutral or discriminating proper choices",
                     "full two-word probabilities reduce independently to the crossing context",
                     "both full invented paths with exact-position support and planted predecessor gain"]))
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
