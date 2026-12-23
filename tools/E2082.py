"""Bound the unavoidable diagonal of stationary within-family spelling reuse."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2079 as sequence

base,page,encode=sequence.base,sequence.page,sequence.encode
inventory,markers,prior,ref=sequence.inventory,sequence.markers,sequence.prior,sequence.ref
SOURCE,VIEWS,ALPHABET=sequence.SOURCE,sequence.VIEWS,sequence.ALPHABET
OUT="results/E2082"
REG="data/metadata/E2082_registration.json"
PROTOCOL="experiments/E2082_STATIONARY_REPEAT_FLOOR_PROTOCOL.md"
CODE="tools/E2082.py"
HARD_SECONDS=360
LIMIT=16
DEDUCTION=1e-8
MARGIN=F(2,1000)
PANELS=("SHAPE","BEGINNING","ENDING")


def family_key(word,axis):
    shape=(len(word),*sequence.marker(word))
    if axis=="SHAPE":
        return shape
    retained=word[2:] if axis=="BEGINNING" else word[:-2]
    return *shape,retained


def deficit(values):
    z=list(values)
    return max(0.,2*max(z,default=0.)-fsum(z))


def stock_groups(known,axis):
    groups=defaultdict(list)
    for w,q in known.items():
        groups[family_key(w,axis)].append((w,q))
    return groups


def enumerate_family(key,axis,audit):
    w,q,y,fragment=key
    n=min(2,w)
    if audit:
        # Enumerate full allowed changed positions directly.
        candidates=set()
        for letters in product(ALPHABET,repeat=n):
            lead,trail=("".join(letters),fragment) if axis=="BEGINNING" else (fragment,"".join(letters))
            word=lead+trail
            if len(word)==w and sequence.marker(word)==(q,y):
                candidates.add(word)
        words=sorted(candidates)
    else:
        guess=lambda a:a+fragment if axis=="BEGINNING" else fragment+a
        words=[word for combo in product(ALPHABET,repeat=n)
                      if family_key(word:=guess("".join(combo)),axis)==key]
    assert len(words)==len(set(words)) and all(family_key(word,axis)==key for word in words)
    return words


def coarse(groups,unknown):
    known=fsum(deficit(p for w,p in words) for words in groups.values())
    return known,max(0.,known-unknown)


def refine(known,unknown,groups,axis,law,role,union,audit,budget):
    positive={key:deficit(p for w,p in words) for key,words in groups.items()}
    eligible=[k for k,d in positive.items() if round(d,12)>0.]
    selected=sorted(eligible,key=lambda k:(-round(positive[k],12),k))[:LIMIT]
    book=[]
    for key in selected:
        budget()
        source=dict(groups[key])
        words=enumerate_family(key,axis,audit)
        assert source.keys()<=set(words)
        tagged={}
        for w in words:
            if w not in known:
                if w not in union:
                    union[w]=2**law(w,role)
                tagged[w]=union[w]
        full=source|tagged
        mass=fsum(full.values())
        assert 0<mass<=1.
        book.append(dict(key_sha=sha256(encode(key)).hexdigest(),support=len(words),known=len(source),
                         total_mass=mass,largest=max(full.values()),unknown=fsum(tagged.values()),
                         known_deficit=positive[key],deficit=deficit(full.values())))
    before=fsum(positive.values())
    leftover_known=fsum(v for k,v in positive.items() if k not in selected)
    consumed=fsum(r["unknown"] for r in book)
    assert consumed<=unknown+DEDUCTION
    left=max(0.,unknown-consumed)
    lower=fsum(r["deficit"] for r in book)+max(0.,leftover_known-left)
    return dict(known_deficit=before,coarse=max(0.,before-unknown),
                unresolved_known=leftover_known,unresolved_unknown=left,
                enumerated_unknown=consumed,refined=lower,families=book)


def role_terms(fit,role,law,audit,budget):
    known={w:2**law(w,role) for w in sorted(fit["stock"])}
    unseen=fsum(c["class_mass"]*fit["calibration"][role][k]["unseen"]
                for k,c in fit["cells"][role].items())
    mass=fsum(known.values())
    assert abs(mass+unseen-1.)<DEDUCTION
    deficit_shape,low_shape=coarse(stock_groups(known,"SHAPE"),unseen)
    ideas={"SHAPE":dict(known_deficit=deficit_shape,coarse=low_shape,refined=low_shape,
                         unresolved_known=deficit_shape,unresolved_unknown=unseen,
                         enumerated_unknown=0.,families=[])}
    union={}
    for k in PANELS[1:]:
        table=stock_groups(known,k)
        ideas[k]=refine(known,unseen,table,k,law,role,union,audit,budget)
    known_sq=fsum(p*p for p in known.values())
    fresh=known_sq+fsum(p*p for p in union.values())
    u_mass=fsum(union.values())
    assert u_mass<=unseen+DEDUCTION and 0<fresh<=1.
    eta=fit["eta"]
    for row in ideas.values():
        row["memory_floor"]=max(low_shape,row["coarse"],row["refined"])
        assert 0<=row["memory_floor"]<=1
        row["lower"]=max(0.,(1-eta)*fresh+eta*row["memory_floor"]-DEDUCTION)
    return dict(known_mass=mass,known_types=len(known),unseen_mass=unseen,known_fresh=known_sq,
                fresh=fresh,union_types=len(union),union_unknown_mass=u_mass,eta=eta,panels=ideas)


def repeat_counts(rows,audit):
    if audit:
        groups=defaultdict(list)
        for r in rows:
            groups[r["role"]].append(r["word"])
        return {k:[len(tape),sum(a==b for a,b in zip(tape,tape[1:]))] for k,tape in sorted(groups.items())}
    counts=defaultdict(lambda:[0,0])
    past={}
    for r in rows:
        role,w=r["role"],r["word"]
        counts[role][0]+=1
        counts[role][1]+=int(past.get(role)==w)
        past[role]=w
    return dict(sorted(counts.items()))


def assess(ledger,profiles,groups_fold,audit,seed):
    results={}
    counts={}
    for g,pages in ledger.items():
        c=defaultdict(lambda:[0,0])
        for row in pages.values():
            for role,(slots,exact) in row["repeats"].items():
                c[role][0]+=slots-1
                c[role][1]+=exact
        counts[g]=c
    for scope in PANELS:
        observed={}
        bound={}
        total=Counter()
        for g,t in counts.items():
            pairs=sum(r[0] for r in t.values())
            exact=sum(r[1] for r in t.values())
            if not pairs:
                continue
            lower=fsum(profiles[str(groups_fold[g])]["roles"][r]["panels"][scope]["lower"]*n
                       for r,(n,_) in t.items())
            observed[g]=F(exact,pairs)
            bound[g]=F(str(lower))/pairs
            total.update(pairs=pairs,exact=exact)
        n=len(bound)
        positive=sum(q>0 for q in bound.values())
        ok=total["pairs"]>=500 and n>=20 and positive>=10
        a=results[scope]=dict(status="UNASSESSABLE",
            support=dict(pairs=total["pairs"],exact=total["exact"],groups=n,positive=positive,passes=ok),
            means=[float(sum(r.values())/n) if n else None for r in (observed,bound)])
        if ok:
            values={g:[q-observed[g]-ref.EPS,q-observed[g]+ref.EPS] for g,q in bound.items()}
            estimate=inventory.roles.statistic(values,seed,audit,MARGIN)
            status=inventory.replacement.decision(estimate)
            estimate["conservative_bounds"]=[float(F(q)) for q in estimate["conservative_bounds"]]
            estimate["packing_guard"]=float(F(estimate["packing_guard"]))
            a.update(status=status,effect=estimate)
    return results


def verdict(panels):
    supported={p:all(q[p]["status"]=="POSITIVE" for q in panels) for p in PANELS}
    if supported["SHAPE"]:
        assert supported["BEGINNING"] and supported["ENDING"]
        return "STATIONARY_SHAPE_EXCLUDED"
    if supported["BEGINNING"] and supported["ENDING"]:
        return "BOTH_EDGE_CLASSES_EXCLUDED"
    if supported["BEGINNING"]:
        return "BEGINNING_CLASS_EXCLUDED"
    if supported["ENDING"]:
        return "ENDING_CLASS_EXCLUDED"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=prior.whole.project(entries[v],audit,budget)
        assert len(rows)==(5000,12676)[vi]
        grouped=defaultdict(lambda:defaultdict(list))
        for r in rows:
            grouped[r["group"]][r["page"]].append(r)
        profiles={}
        for k in sorted({r["fold"] for r in rows}):
            train=[r for r in rows if r["fold"]!=k]
            fit,diagnostic=prior.fit(train,audit,budget)
            seen={r["group"] for r in train}
            held={g for g in grouped if folds[g]==k}
            assert not seen&held and len(seen)+len(held)==len(grouped)
            q=ref.word_law(fit,audit)
            roles={}
            for role in sorted(fit["base"]):
                roles[role]=role_terms(fit,role,q,audit,budget)
            profiles[str(k)]=dict(roles=roles,fit=diagnostic,fit_groups=sorted(seen),
                                  held_groups=sorted(held),training_slots=len(train))
            checkpoint(dict(stage="FOLD_COMPLETE",view=v,fold=k,roles=len(roles)))
        ledger={}
        for g,book in sorted(grouped.items()):
            ledger[g]={p:dict(repeats=repeat_counts(z,audit),
                   identity_sha=sha256(encode([(r["locus"],r["i"],r["role"]) for r in z])).hexdigest())
                       for p,z in sorted(book.items())}
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(book)))
        a=assess(ledger,profiles,folds,audit,2082000+100*vi)
        views[v]=dict(panels=a,ledger=ledger,profiles=profiles,folds={g:folds[g] for g in sorted(ledger)},
                      slots=len(rows))
    return dict(outcome=verdict([r["panels"] for r in views.values()]),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    q=(F(3,5),F(1,5),F(1,5))
    pair=((F(1,5),F(1,5),F(1,5)),(F(1,5),0,0),(F(1,5),0,0))
    assert tuple(sum(r) for r in pair)==q
    assert tuple(sum(r[i] for r in pair) for i in range(3))==q
    assert sum(pair[i][i] for i in range(3))==2*max(q)-sum(q)
    known={"abcde":.4,"fbcde":.1,"abcdf":.27,"abczz":.14}
    new={"ghcde":.04,"hbcdf":.03,"qfghy":.02}
    total=known|new
    for axis in PANELS[1:]:
        memo={}
        book=stock_groups(known,axis)
        best=refine(known,.09,book,axis,
                    lambda w,r:log2(new.get(w,1e-100)),0,memo,True,lambda:None)
        exact=fsum(deficit(p for w,p in z) for z in stock_groups(total,axis).values())
        assert best["coarse"]<=best["refined"]+1e-12 and best["refined"]<=exact+1e-12
        keys=[family_key(s,axis) for s in ("a","q","y","at","ay","abc","qbc","abcdy","xyzxyz")]
        for key in keys:
            assert enumerate_family(key,axis,False)==enumerate_family(key,axis,True)


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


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
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in prior.whole.fixture():
                f.write(encode(r))
        digest=base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert any(len(s["panels"]["BEGINNING"]["families"])==LIMIT
                   for v in result["views"].values() for f in v["profiles"].values() for s in f["roles"].values())
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact rational heavy-atom optimum and conservative unknown mass",
            "full mirrored family enumeration, strongest allowed selection and shapes",
            "independent full-size normal law, rate and observed repeat launch paths"]))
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
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
