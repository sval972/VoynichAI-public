"""Compare literal and grouped interior laws at the exact same typed endpoints."""
from collections import defaultdict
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
from tools import E2105 as literal

typed,grouped,memory=literal.typed,literal.grouped,literal.memory
base,page,encode,markers=literal.base,literal.page,literal.encode,literal.markers
spelling=literal.spelling
SOURCE,VIEWS=literal.SOURCE,literal.VIEWS
OUT="results/E2106"
REG="data/metadata/E2106_registration.json"
PROTOCOL="experiments/E2106_GROUPED_FIXED_ENDS_PROTOCOL.md"
CODE="tools/E2106.py"
HARD_SECONDS=240
MODELS=("TYPED2","GROUP1","GROUP2")
CONTRASTS=((1,0),(2,1),(2,0))
PANELS=("FULL","UNFAMILIAR","FAMILIAR","AMBIGUOUS")
MARGIN=literal.MARGIN


def intersects(part,offset,anchor,letters):
    first=max(offset,anchor)
    last=min(offset+len(part),anchor+len(letters))
    return first>=last or part[first-offset:last-offset]==letters[first-anchor:last-anchor]


def boundary_mass(start,laws,parts,cap,audit):
    """Normalize over all paths, including parts which cross measured edges."""
    m=len(start)
    groups={d:[j for j,p in enumerate(parts) if len(p)==d] for d in sorted(set(map(len,parts)))}
    index={p:j for j,p in enumerate(parts)}

    @lru_cache(maxsize=24)
    def backwards(suffix):
        tails=np.zeros((cap+1,2,m+1,m))
        tails[0]=laws[:,:,:,m]
        for left in range(1,cap+1):
            for d,choices in groups.items():
                if d>left:
                    break
                picks=[j for j in choices if intersects(parts[j],0,left-2,suffix)]
                if picks:
                    transition=np.take(laws,picks,axis=3)
                    continuations=np.take(tails[left-d,:,:m,:],picks,axis=2)
                    tails[left]+=np.einsum("kabj,kbj->kab",transition,continuations)
        return tails

    @lru_cache(maxsize=24)
    def onwards(prefix):
        front=np.zeros((cap+1,2,m+1,m))
        for j,part in enumerate(parts):
            if len(part)<=cap and intersects(part,0,0,prefix):
                front[len(part),:,m,j]=start[j]
        for used in range(1,cap):
            for d,choices in groups.items():
                if used+d>cap:
                    break
                picks=choices if used>=2 else [j for j in choices if intersects(parts[j],used,0,prefix)]
                if picks:
                    transition=np.take(laws,picks,axis=3)
                    computed=np.einsum("kab,kabj->kbj",front[used],transition)
                    target=front[used+d,:,:m,:]
                    target[:,:,picks]+=computed
        return front

    def backward_sum(n,prefix,suffix):
        values=backwards(suffix)
        terms=[]
        for j,part in enumerate(parts):
            extent=len(part)
            if extent>n or not intersects(part,0,0,prefix) or not intersects(part,0,n-2,suffix):
                continue
            if extent>=2:
                terms.append(start[j]*values[n-extent,:,m,j])
            else:
                for k,second in enumerate(parts):
                    end=extent+len(second)
                    if end<=n and intersects(second,extent,0,prefix) and intersects(second,extent,n-2,suffix):
                        terms.append(start[j]*laws[:,m,j,k]*values[n-end,:,j,k])
        return terms

    def forward_sum(n,prefix,suffix):
        front=onwards(prefix)

        def incoming(used,j):
            result=np.zeros((2,m+1))
            if intersects(parts[j],used,0,prefix):
                if used==0:
                    result[:,m]=start[j]
                else:
                    result[:,:m]=np.einsum("kab,kab->kb",front[used],laws[:,:,:,j])
            return result

        terms=[]
        last=index[suffix[1]]
        for j,part in enumerate(parts):
            d=len(part)
            # The atom covering the penultimate sign also covers the last.
            if 2<=d<=n and part.endswith(suffix):
                terms.append(np.sum(incoming(n-d,j)*laws[:,:,j,m],axis=1))
            # The penultimate sign ends an atom, then a singleton emits the last sign.
            if d<=n-1 and part.endswith(suffix[0]):
                terms.append(np.sum(incoming(n-1-d,j)*laws[:,:,j,last],axis=1)*laws[:,j,last,m])
        return terms

    @lru_cache(maxsize=12000)
    def exact(cell):
        n,prefix,suffix=cell
        assert 5<=n<=cap and len(prefix)==len(suffix)==2
        terms=(forward_sum if audit else backward_sum)(n,prefix,suffix)
        mass=np.array([fsum(p[k] for p in terms) for k in range(2)])
        assert np.all(mass>0.) and np.all(mass<=1.+1e-12)
        return mass
    return exact


def fit_grouped(start,laws,parts,cap,bins,stock,audit,alphabet=typed.ALPHABET):
    total=boundary_mass(start,laws,parts,cap,audit)
    indexed={c:[j for j,p in enumerate(parts) if p.startswith(c)] for c in alphabet}

    @lru_cache(maxsize=16000)
    def score(w):
        raw, paths=grouped.surface(w,start,laws,parts,indexed,audit)
        return np.array(raw),paths

    @lru_cache(maxsize=10000)
    def known(cell):
        words=[score(w)[0] for w in bins.get(cell,())]
        return np.array([fsum(x[k] for x in words) for k in range(2)])

    def probabilities(w):
        cell=literal.ends(w)
        basis,paths=score(w)
        k=known(cell)
        seen=w in stock
        support=len(bins.get(cell,()))
        if not seen:
            support=len(alphabet)**(len(w)-4)-support
        assert support>0
        denominator=k if seen else literal.subtract_known(total(cell),k,support)
        assert np.all(basis<=denominator*(1.+1e-9))
        out=tuple(log2(min(1.,p/d)) for p,d in zip(basis,denominator,strict=True))
        if support==1:
            assert max(map(abs,out))<1e-9
            out=(0.,0.)
        return out, support, paths
    return probabilities
def fit(rows,cap,audit,budget):
    stock={r["word"] for r in rows}
    bins=literal.known_cells(stock)
    keys,parts,fallback=grouped.fragment_inventory(rows,typed.ALPHABET)
    assert len(keys)<=96
    group_index={a:i for i,a in enumerate(keys)}
    by_role=defaultdict(list)
    for r in rows:
        by_role[r["role"]].append(r)
    fits={}
    for role,data in sorted(by_role.items()):
        surface=[tuple(typed.INDEX[c] for c in r["word"]) for r in data]
        units=[tuple(group_index[u] for u in r["units"]) for r in data]
        _,chars=grouped.transitions(surface,typed.ALPHABET,audit)
        start,laws=grouped.transitions(units,parts,audit)
        fits[role]=(literal.fit_role(chars,bins,stock,typed.INDEX,audit),
                    fit_grouped(start,laws,parts,cap,bins,stock,audit))
        budget()
    evidence=dict(stock_size=len(stock),end_classes=len(bins),units=len(keys),
                  inventory_hash=sha256(encode(list(zip(keys,parts,strict=True)))).hexdigest(),
                  literal_fallback=sorted(fallback),max_part_width=max(map(len,parts)),
                  role_counts={r:len(x) for r,x in by_role.items()})
    return fits,stock,evidence


def group_record(rows,models,stock,budget):
    values=defaultdict(list)
    counts=dict(short=0,unique=0,informative=0,familiar=0,unfamiliar=0,ambiguous=0)
    proof=sha256()
    for i,r in enumerate(rows):
        if i%128==0:
            budget()
        w,role=r["word"],r["role"]
        if len(w)<5:
            counts["short"]+=1
            continue
        char,group=models[role]
        t,_,_,(sz,_)=char(w)
        g,support,paths=group(w)
        assert support==sz
        if sz==1:
            counts["unique"]+=1
            continue
        unfamiliar=w not in stock
        scope="UNFAMILIAR" if unfamiliar else "FAMILIAR"
        predicted=(t[1],*g)
        counts["informative"]+=1
        counts[scope.lower()]+=1
        values["FULL"].append(predicted)
        values[scope].append(predicted)
        if paths>1:
            counts["ambiguous"]+=1
            values["AMBIGUOUS"].append(predicted)
        proof.update(encode([r["locus"],r["i"],role,len(w),sha256(encode(w)).hexdigest(),sz,paths,unfamiliar]))
    assert counts["short"]+counts["unique"]+counts["informative"]==len(rows)
    assert counts["unfamiliar"]+counts["familiar"]==counts["informative"]
    book={k:dict(n=len(values[k]),sums=[fsum(p[j] for p in values[k]) for j in range(len(MODELS))]) for k in PANELS}
    return dict(panels=book,counts=counts,all_words=len(rows),identity_sha256=proof.hexdigest())


def assess(book,tag,seed,audit):
    roster={g:v["panels"][tag] for g,v in book.items() if v["panels"][tag]["n"]}
    n=sum(v["n"] for v in roster.values())
    min_words,min_groups=(300,20) if tag=="FULL" else (150,15)
    passed=n>=min_words and len(roster)>=min_groups
    tests={}
    for i,(a,b) in enumerate(CONTRASTS):
        name=MODELS[a]+"_OVER_"+MODELS[b]
        effects={g:(v["sums"][a]-v["sums"][b])/v["n"] for g,v in roster.items()}
        tests[name]=memory.infer(effects,seed+i,audit,MARGIN) if passed else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=len(roster),passes=passed),tests=tests)


def verdict(views):
    rows=[v["panels"]["FULL"]["tests"] for v in views.values()]
    def both(t,flag):
        return all(r[t]["status"]==flag for r in rows)
    if all(both(t,"POSITIVE") for t in ("GROUP2_OVER_GROUP1","GROUP2_OVER_TYPED2")):
        return "GROUPED_TWO_WINS_FIXED_ENDS"
    if any(both("GROUP1_OVER_TYPED2",s) for s in ("POSITIVE","EQUIVALENT")):
        return "GROUPED_ONE_COMPETITIVE_FIXED_ENDS"
    if both("GROUP2_OVER_GROUP1","POSITIVE") and both("GROUP1_OVER_TYPED2","NEGATIVE"):
        return "LONGER_CONTEXT_PERSISTS_AFTER_GROUPING"
    return "UNASSESSABLE" if any(t["status"]=="UNASSESSABLE" for r in rows for t in r.values()) else "OPEN"
def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        cap=max(len(r["word"]) for r in rows)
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
            models,stock,evidence=fit(build,cap,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2106000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    alphabet=tuple("abc")
    parts=("a","b","c","ab","ba","ac","abc","abaca","cacbc","babc")
    by_part={w:i for i,w in enumerate(parts)}
    observed=[("a","b","ac","a"),("ab","ac","a"),("abaca",),("cacbc",),
              ("b","abc","ba"),("c","a","babc"),("ab","b","c","a")]
    rows=[tuple(by_part[p] for p in xs) for xs in observed for _ in range(3)]
    cap=6
    n=len(parts)
    inventory={c:[j for j,p in enumerate(parts) if p.startswith(c)] for c in alphabet}
    for audit in (True,False):
        start,law=grouped.transitions(rows,parts,audit)
        total=boundary_mass(start,law,parts,cap,audit)
        surfaces=defaultdict(lambda:np.zeros(2))

        def paths(w, a,b,p):
            if len(w)>=5:
                surfaces[w]+=p*law[:,a,b,n]
            for j,s in enumerate(parts):
                if len(w)+len(s)<=cap:
                    paths(w+s,b,j,p*law[:,a,b,j])

        for j,p in enumerate(parts):
            paths(p,n,j,np.repeat(start[j],2))
        by_ends=defaultdict(list)
        for w,score in sorted(surfaces.items()):
            by_ends[literal.ends(w)].append(score)
            joint, _=grouped.surface(w,start,law,parts,inventory,audit)
            assert max(abs(a-b) for a,b in zip(joint,score,strict=True))<1e-14
        for cell,word_masses in by_ends.items():
            assert np.max(np.abs(np.sum(word_masses,axis=0)-total(cell)))<1e-14
        stock=set(sorted(surfaces)[::4])
        choices=fit_grouped(start,law,parts,cap,literal.known_cells(stock),stock,audit,alphabet)
        report=defaultdict(list)
        for w in surfaces:
            score,count,paths_n=choices(w)
            assert paths_n>=1
            report[literal.ends(w),w in stock].append((score,count))
        for data in report.values():
            assert all(count==len(data) for _,count in data)
            assert all(abs(fsum(2.**q[j] for q,_ in data)-1.)<1e-12 for j in range(2))
        assert choices("abaca")[2]>1
    assert assess({},"FULL",2106000,True)["tests"]["GROUP1_OVER_TYPED2"]["status"]=="UNASSESSABLE"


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR","AMBIGUOUS"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exhaustive typed endpoint paths including long atoms crossing both edges",
                     "exact forward and backward denominator, known and unknown classes",
                     "both full-volume paths and common literal endpoint support"]))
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
