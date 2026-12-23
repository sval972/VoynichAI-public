"""Evaluate literal context inside words at fixed two-sign ends and vocabulary."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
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
from tools import E2098 as typed

grouped,memory=typed.grouped,typed.memory
base,page,encode,markers=grouped.base,grouped.page,grouped.encode,grouped.markers
spelling=grouped.spelling
SOURCE,VIEWS=grouped.SOURCE,grouped.VIEWS
OUT="results/E2105"
REG="data/metadata/E2105_registration.json"
PROTOCOL="experiments/E2105_FIXED_TWO_SIGN_ENDS_PROTOCOL.md"
CODE="tools/E2105.py"
HARD_SECONDS=240
PANELS=("FULL","UNFAMILIAR","FAMILIAR","REMAINDER")
MARGIN=F(1,50)
LIMITS={"FULL":(300,20),"UNFAMILIAR":(150,15),"FAMILIAR":(150,15),"REMAINDER":(150,15)}


def ends(word):
    return len(word),word[:2],word[-2:]


def known_cells(stock):
    result=defaultdict(list)
    for word in sorted(stock):
        if len(word)>=5:
            result[ends(word)].append(word)
    return result


def path_mass(word,laws,index,audit):
    w=[index[c] for c in word]
    steps=np.array([laws[:,a,b,c] for a,b,c in zip(w,w[1:],w[2:])])
    assert len(steps)==len(w)-2
    return np.prod(steps[::-1] if audit else steps,axis=0)


def masses(laws,index,audit):
    """Sum the unfixed middle and transitions into the fixed ending."""
    m=len(index)
    legal=laws[:,:m,:,:m]

    @lru_cache(maxsize=5000)
    def tail(suffix,extra):
        a,b=map(index.__getitem__,suffix)
        if extra==0:
            return legal[:,:,:,a] * legal[:,:,a,b][:,None,:]
        return np.einsum("kabc,kbc->kab",legal,tail(suffix,extra-1))

    @lru_cache(maxsize=6000)
    def forward(prefix,extra,first):
        f,g=map(index.__getitem__,prefix)
        state=np.zeros((2,m,m))
        if first is None:
            state[:,f,g]=1.
        else:
            c=index[first]
            state[:,g,c]=legal[:,f,g,c]
            extra-=1
        for _ in range(extra):
            state=np.einsum("kab,kabc->kbc",state,legal)
        return state

    @lru_cache(maxsize=10000)
    def both(cell,first):
        n,prefix,suffix=cell
        f,g=map(index.__getitem__,prefix)
        count=n-4
        assert count>=1
        if audit:
            endpoint=tail(suffix,0)
            return (np.sum(forward(prefix,count,None)*endpoint,axis=(1,2)),
                    np.sum(forward(prefix,count,first)*endpoint,axis=(1,2)))
        c=index[first]
        return (tail(suffix,count)[:,f,g],
                legal[:,f,g,c]*tail(suffix,count-1)[:,g,c])
    return both


def subtract_known(total,known,remaining):
    if not remaining:
        assert np.max(np.abs(total-known))<max(total)*1e-9
        return np.zeros_like(total)
    result=total-known
    assert np.all(result>0.)
    return result


def fit_role(laws,by_ends,stock,index,audit):
    raw=masses(laws,index,audit)
    m=len(index)

    @lru_cache(maxsize=12000)
    def original(word):
        return path_mass(word,laws,index,audit)

    @lru_cache(maxsize=10000)
    def known_mass(cell,first):
        words=by_ends.get(cell,())
        filtered=[w for w in words if w[2]==first]
        def reduce(entries):
            weighted=[original(w) for w in entries]
            return np.array([fsum(p[j] for p in weighted) for j in range(2)])
        return (len(words),len(filtered)),(reduce(words),reduce(filtered))

    def compare(word):
        cell=ends(word)
        potential=(m**(cell[0]-4),m**(cell[0]-5))
        count, known=known_mass(cell,word[2])
        nums=original(word)
        familiar=word in stock
        if familiar:
            support=count
            denom=known
        else:
            support=tuple(p-k for p,k in zip(potential,count,strict=True))
            denom=tuple(subtract_known(p,k,n) for p,k,n in zip(raw(cell,word[2]),known,support,strict=True))
        full_n, tail_n=support
        assert full_n>=tail_n>=1
        marginal, specific=denom
        assert np.all(nums<=specific*(1.+1e-9)) and np.all(specific<=marginal*(1.+1e-9))
        full=tuple(log2(min(1.,u/v)) for u,v in zip(nums,marginal,strict=True))
        first=tuple(log2(min(1.,u/v)) for u,v in zip(specific,marginal,strict=True))
        rest=tuple(log2(min(1.,u/v)) for u,v in zip(nums,specific,strict=True))
        assert max(abs(x-y-z) for x,y,z in zip(full,first,rest,strict=True))<1e-9
        if full_n==1:
            assert max(map(abs,full))<1e-9
            full=(0.,0.)
            first=(0.,0.)
            rest=(0.,0.)
        elif tail_n==1:
            assert max(map(abs,rest))<1e-9
            rest=(0.,0.)
        return full,first,rest,(full_n,tail_n)
    return compare


def fit(rows,audit,budget):
    stock={r["word"] for r in rows}
    cells=known_cells(stock)
    alphabet,index=typed.ALPHABET,typed.INDEX
    by_role=defaultdict(list)
    for r in rows:
        by_role[r["role"]].append(tuple(index[c] for c in r["word"]))
    models={}
    for role,words in sorted(by_role.items()):
        _,laws=grouped.transitions(words,alphabet,audit)
        models[role]=fit_role(laws,cells,stock,index,audit)
        budget()
    evidence=dict(stock_size=len(stock),end_class_count=len(cells),role_counts={r:len(w) for r,w in by_role.items()})
    return models,stock,evidence
PARTS=("full","first","rest")


def group_record(rows,models,stock,budget):
    data=defaultdict(list)
    counts=dict(short=0,unique=0,informative=0,unfamiliar=0,familiar=0,single_after_first=0)
    identity=sha256()
    for i,r in enumerate(rows):
        if i%256==0:
            budget()
        w=r["word"]
        if len(w)<5:
            counts["short"]+=1
            continue
        full,first,rest,(n,m)=models[r["role"]](w)
        if n==1:
            counts["unique"]+=1
            continue
        unfamiliar=w not in stock
        category="UNFAMILIAR" if unfamiliar else "FAMILIAR"
        counts["informative"]+=1
        counts[category.lower()]+=1
        row=(full,first,rest)
        data["FULL"].append(row)
        data[category].append(row)
        if m>=2:
            data["REMAINDER"].append(row)
        else:
            counts["single_after_first"]+=1
        identity.update(encode([r["locus"],r["i"],r["role"],len(w),sha256(encode(w)).hexdigest(),n,m,unfamiliar]))
    result={}
    for tag in PANELS:
        points=data[tag]
        sums={name:[fsum(x[j][k] for x in points) for k in range(2)] for j,name in enumerate(PARTS)}
        assert all(abs(sums["full"][k]-sums["first"][k]-sums["rest"][k])<1e-9 for k in range(2))
        result[tag]=dict(n=len(points),sums=sums)
    assert counts["short"]+counts["unique"]+counts["informative"]==len(rows)
    assert counts["informative"]==counts["unfamiliar"]+counts["familiar"]
    return dict(panels=result,counts=counts,all_words=len(rows),identity_sha256=identity.hexdigest())


def assess(book,tag,seed,audit):
    cells={g:r["panels"][tag] for g,r in book.items() if r["panels"][tag]["n"]}
    n=sum(r["n"] for r in cells.values())
    min_words,min_groups=LIMITS[tag]
    ok=n>=min_words and len(cells)>=min_groups
    support=dict(slots=n,groups=len(cells),passes=ok)
    results={}
    for j,k in enumerate(PARTS):
        weights={g:(v["sums"][k][1]-v["sums"][k][0])/v["n"] for g,v in cells.items()}
        results[k]=memory.infer(weights,seed+j,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
    return dict(support=support,tests=results)


def verdict(views):
    statuses=[x["panels"]["FULL"]["tests"]["full"]["status"] for x in views.values()]
    if statuses==["POSITIVE"]*2:
        return "LONGER_CONTEXT_INSIDE_FIXED_ENDS"
    if statuses==["NEGATIVE"]*2:
        return "SHORT_CONTEXT_INSIDE_FIXED_ENDS"
    if statuses==["EQUIVALENT"]*2:
        return "PRACTICAL_INTERIOR_PARITY"
    return "UNASSESSABLE" if "UNASSESSABLE" in statuses else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2105000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    from itertools import product

    alphabet=tuple("abcd")
    index={c:i for i,c in enumerate(alphabet)}
    examples=["abaca","abbca","cbcca","cbdca","abbbca","abacca","cbbccca","abbddca"]*30
    rows=[tuple(index[c] for c in w) for w in examples]
    alternatives=["ab"+"".join(w)+"ca" for n in (1,2,3) for w in product(alphabet,repeat=n)]
    stock=set(alternatives[::3])
    bins=known_cells(stock)
    seen_gain=False
    for audit in (False,True):
        _,laws=grouped.transitions(rows,alphabet,audit)
        components=fit_role(laws,bins,stock,index,audit)
        literal=masses(laws,index,audit)
        for w in alternatives:
            k,c=ends(w),w[2]
            options=[x for x in alternatives if ends(x)==k]
            match=[x for x in options if (x in stock)==(w in stock)]
            prefix=[x for x in match if x[2]==c]
            q=np.array([path_mass(x,laws,index,audit) for x in options])
            qfirst=np.array([path_mass(x,laws,index,audit) for x in options if x[2]==c])
            m,m3=literal(k,c)
            assert np.max(np.abs(q.sum(axis=0)-m)) < 1e-14
            assert np.max(np.abs(qfirst.sum(axis=0)-m3)) < 1e-14
            full,first,rest,support=components(w)
            assert support==(len(match),len(prefix))
            for j in range(2):
                density=lambda x:path_mass(x,laws,index,audit)[j]
                assert abs(2.**full[j]-density(w)/fsum(map(density,match))) < 1e-13
                assert abs(2.**first[j]-fsum(map(density,prefix))/fsum(map(density,match))) < 1e-13
                assert abs(2.**rest[j]-density(w)/fsum(map(density,prefix))) < 1e-13
            seen_gain=seen_gain or full[1]>full[0]+1e-5
        same=np.stack((laws[0],laws[0]))
        equal=fit_role(same,bins,stock,index,audit)
        assert all(p[0]==p[1] for w in alternatives for p in equal(w)[:3])
    assert seen_gain
    assert assess({},"FULL",2105000,True)["tests"]["full"]["status"]=="UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR","REMAINDER"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact conditioned endpoints and finite stock partitions",
                     "independent forward and backward scoring, first interior versus remainder",
                     "both full-volume disjoint physical-group fits"]))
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
