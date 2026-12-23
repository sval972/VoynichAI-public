"""Compare exact and shape memory at a common complete spelling marginal."""
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2097 as previous

memory,grouped=previous.memory,previous.grouped
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS,HARD_SECONDS=previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT="results/E2160"
REG="data/metadata/E2160_registration.json"
PROTOCOL="experiments/E2160_JOINT_EXACT_SHAPE_REUSE_PROTOCOL.md"
CODE="tools/E2160.py"
CAP=48
MODELS=("FRESH","EXACT","SHAPE","JOINT")
REFERENCES=("EXACT","SHAPE","FRESH")
PANELS={"FULL":(1000,20),"UNFAMILIAR":(150,15)}
EVENTS={"EXACT1":F(5,1000),"EXACT3":F(5,1000),"SHAPE1":F(2,100),"SHAPE3":F(2,100),
        "DISTINCT1":F(1,100),"DISTINCT3":F(1,100),"SUBSTITUTION1":F(5,1000)}


def shape(word):
    return len(word),*memory.flags(word)


def event_probability(base,restricted,contains,t,r,lag,audit):
    x,y=t**lag,r**lag
    if audit:
        return base+x*(restricted-base)+y*(contains-restricted)
    return (1-x)*base+(x-y)*restricted+y*contains


def observations(rows):
    prior=defaultdict(lambda:deque(maxlen=3))
    for row in rows:
        tape=prior[row["page"],row["role"]]
        yield row,tape
        tape.append(row["word"])


def calibration_geometry(groups):
    counts={}
    for g, rows in groups.items():
        inside=Counter((r["page"],r["role"]) for r in rows)
        n=sum(x-1 for x in inside.values())
        if n:
            counts[g]=n
    return dict(opportunities=sum(counts.values()),groups=counts,
                passes=sum(counts.values())>=300 and len(counts)>=6)


def solve(cal,slots):
    observed_shape,observed_exact,b,q,shift,inside=cal
    assert 0.<b<1. and 0.<inside<=1. and 0.<q<1.
    scale=slots/(slots+1)
    raw_t=scale*(observed_shape-b)/(1.-b)
    total=min(scale,max(0.,raw_t))
    raw_r=(scale*(observed_exact-q)-total*shift)/inside
    exact=min(total,max(0.,raw_r))
    assert 0.<=exact<=total<1.
    return dict(t=total,r=exact,raw_t=raw_t,raw_r=raw_r,prior_fraction=1.-scale,
        width_marker_residual=observed_shape-(b+(1.-b)*total),
        exact_residual=observed_exact-(q+total*shift+exact*inside))


def calibrate(groups,geometry,q,budget):
    totals=[]
    for g in sorted(geometry["groups"]):
        entries=[]
        for row,past in observations(groups[g]):
            if not past:
                continue
            u,w,role=past[-1],row["word"],row["role"]
            mass,s=q(u,role)
            a=mass/s
            entries.append((int(shape(w)==shape(u)),int(w==u),s,mass,(1.-s)*a,1.-a))
        n=geometry["groups"][g]
        assert len(entries)==n
        totals.append(tuple(fsum(x[i] for x in entries)/n for i in range(6)))
        budget()
    values=tuple(fsum(x[i] for x in totals)/len(totals) for i in range(6))
    return solve(values,geometry["opportunities"]) | dict(geometry=geometry,observed_and_coefficients=values)


def fitted(build,audit,budget):
    q,novel,shapes,_,_=previous.fitted(build,CAP,audit,budget)
    distinct={}
    overflow={}
    for role,table in shapes.items():
        available={k[:3] for k in table}
        distinct[role]={k:fsum(table[(*k,b)] for b in (False,True)) for k in sorted(available)}
        tail=1.-fsum(distinct[role].values())
        assert tail>=-1e-10
        overflow[role]=max(0.,tail)
    def scored(word,role):
        p,b=q(word,role),distinct[role][shape(word)]
        assert 0.<p<=b+1e-12 and 0.<b<1.
        return p,b
    stock={r["word"] for r in build}
    assert all(0.<x<1. for x in novel.values())
    return scored,stock,dict(overflow=overflow,
        shapes={r:[[*k,p] for k,p in table.items()] for r,table in distinct.items()},
        novel=novel,stock_sha256=sha256(encode(sorted(stock))).hexdigest())


def group_record(rows,q,stock,fit,audit,budget):
    t,r=fit["t"],fit["r"]
    lanes=((0.,0.),(t,t),(t,0.),(t,r))
    values=defaultdict(list)
    events=defaultdict(list)
    variants=memory.neighbors(stock,audit)
    ident=sha256()

    def predicted(base_mass,within,self_hit,lag):
        vals=[event_probability(base_mass,within,self_hit,t,r,lag,audit) for t,r in lanes]
        assert all(-1e-12 <= v <= 1.+1e-12 for v in vals)
        return vals

    for i,(row,past) in enumerate(observations(rows)):
        w,role=row["word"],row["role"]
        p,_=q(w,role)
        if past:
            anchor=past[-1]
            b=q(anchor,role)[1]
            same=shape(w)==shape(anchor)
            probs=predicted(p,p/b if same else 0.,int(w==anchor),1)
        else:
            probs=[p]*len(MODELS)
        logs=tuple(log2(x) for x in probs)
        values["FULL"].append(logs)
        if w not in stock:
            values["UNFAMILIAR"].append(logs)
        if len(past)==3:
            for d in (1,3):
                u=past[-d]
                mass,b=q(u,role)
                exact=predicted(mass,mass/b,1,d)
                same=predicted(b,1.,1,d)
                difference=predicted(b-mass,1.-mass/b,0,d)
                assert max(same[1:])-min(same[1:])<1e-12
                assert all(abs(s-e-h)<1e-12 for s,e,h in zip(same,exact,difference,strict=True))
                hit=int(w==u)
                same_shape=int(shape(w)==shape(u))
                events[f"EXACT{d}"].append((hit,exact))
                events[f"SHAPE{d}"].append((same_shape,same))
                events[f"DISTINCT{d}"].append((same_shape-hit,difference))
        if past and past[-1] in stock:
            candidates=variants(past[-1])
            if candidates:
                b=q(past[-1],role)[1]
                mass=fsum(q(c,role)[0] for c in candidates)
                expected=predicted(mass,mass/b,0,1)
                events["SUBSTITUTION1"].append((int(w in candidates),expected))
        ident.update(encode([row["locus"],row["i"],role,w not in stock,len(past),sha256(w.encode("ascii")).hexdigest()]))
        if i%128==0:
            budget()
    scores={k:dict(n=len(values[k]),sum=[fsum(row[j] for row in values[k]) for j in range(len(MODELS))])
            for k in PANELS}
    rates={k:dict(n=len(events[k]),obs=sum(x[0] for x in events[k]),
                  expected=[fsum(x[1][j] for x in events[k]) for j in range(len(MODELS))]) for k in EVENTS}
    return dict(panels=scores,events=rates,identity_sha256=ident.hexdigest())


def score_panel(book,panel,seed,audit):
    group={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(x["n"] for x in group.values())
    count=len(group)
    gate=PANELS[panel]
    ready=n>=gate[0] and count>=gate[1]
    out={}
    for i,name in enumerate(REFERENCES):
        k=MODELS.index(name)
        values={g:(r["sum"][3]-r["sum"][k])/r["n"] for g,r in group.items()}
        out[name]=memory.infer(values,seed+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=count,passes=ready),tests=out)


def rate_panel(book,event,seed,audit):
    groups={g:r["events"][event] for g,r in book.items() if r["events"][event]["n"]}
    n=sum(x["n"] for x in groups.values())
    group=len(groups)
    ready=n>=500 and group>=20
    actual=fsum(r["obs"]/r["n"] for r in groups.values())/group if group else None
    out={}
    for i,k in enumerate(MODELS):
        values={g:(r["obs"]-r["expected"][i])/r["n"] for g,r in groups.items()}
        out[k]=dict(estimate=fsum(r["expected"][i]/r["n"] for r in groups.values())/group if group else None,
                    test=memory.infer(values,seed+i,audit,EVENTS[event]) if ready else dict(status="UNASSESSABLE"))
    return dict(support=dict(slots=n,groups=group,passes=ready),observed=actual,models=out)


def verdict(views):
    scores=[x["status"] for v in views.values() for p in v["panels"].values() for x in p["tests"].values()]
    if "UNASSESSABLE" in scores:
        return "UNASSESSABLE"
    if all(x=="POSITIVE" for x in scores):
        good=all(r["models"]["JOINT"]["test"]["status"]=="EQUIVALENT"
                 for v in views.values() for r in v["events"].values())
        return "JOINT_ADEQUATE" if good else "PREDICTIVE_ONLY"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    rosters={}
    for vi,v in enumerate(VIEWS):
        groups=defaultdict(list)
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        for r in rows:
            groups[r["group"]].append(r)
        supports={f:calibration_geometry({g:rs for g,rs in groups.items() if folds[g]==(f+1)%5})
                  for f in range(5)}
        rosters[v]=groups,supports
    available=all(x["passes"] for _,s in rosters.values() for x in s.values())
    views={}
    for vi,v in enumerate(VIEWS):
        groups,supports=rosters[v]
        summary=dict(calibration_support=supports,words=len(material[v]),groups=len(groups))
        if not available:
            views[v]=summary
            continue
        book,models={},{}
        for fold in range(5):
            cal=(fold+1)%5
            a={g for g in groups if folds[g] not in (cal,fold)}
            b={g for g in groups if folds[g]==cal}
            c={g for g in groups if folds[g]==fold}
            assert a and b and c and len(a|b|c)==len(a)+len(b)+len(c)==len(groups)
            train=[r for r in material[v] if r["group"] in a]
            q,stock,proof=fitted(train,audit,budget)
            estimates=calibrate(groups,supports[fold],q,budget)
            models[str(fold)]=dict(train=sorted(a),cal=sorted(b),held=sorted(c),
                train_slots=len(train),fit=estimates,base=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in sorted(c):
                book[g]=group_record(groups[g],q,stock,estimates,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert set(book)==set(groups)
        cards={p:score_panel(book,p,2160000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        rates={k:rate_panel(book,k,2160500+1000*vi+10*j,audit) for j,k in enumerate(EVENTS)}
        views[v]=dict(**summary,ledger=book,fits=models,panels=cards,events=rates)
    result=verdict(views) if available else "UNASSESSABLE_CALIBRATION"
    return dict(outcome=result,views=views,source_policy_counts=source,protected_access=False)


def qualify():
    q=(F(1,4),F(2,5),F(7,20))
    shape_ids=(0,0,1)
    for t,r in ((F(0),F(0)),(F(2,5),F(1,10)),(F(3,5),F(0)),(F(3,5),F(3,5))):
        shape_mass=[sum(p for j,p in enumerate(q) if shape_ids[i]==shape_ids[j]) for i in range(3)]
        grouped=[[q[j]/shape_mass[i] if shape_ids[i]==shape_ids[j] else F(0)
                  for j in range(3)] for i in range(3)]
        k=[[event_probability(q[j],grouped[i][j],int(i==j),t,r,1,False)
            for j in range(3)] for i in range(3)]
        p=[[F(int(i==j)) for j in range(3)] for i in range(3)]
        assert all(sum(q[i]*k[i][j] for i in range(3))==q[j] for j in range(3))
        assert all(q[i]*k[i][j]==q[j]*k[j][i] for i,j in product(range(3),repeat=2))
        for d in range(1,5):
            p=[[sum(p[i][x]*k[x][j] for x in range(3)) for j in range(3)] for i in range(3)]
            assert all(sum(row)==1 for row in p)
            for i,j in product(range(3),repeat=2):
                for audit in (False,True):
                    assert p[i][j]==event_probability(q[j],grouped[i][j],int(i==j),t,r,d,audit)
    a=solve((.36,.06,.2,.05,.2,.75),1000)
    assert 0.<a["t"]<.21 and a["r"]==0. and a["raw_r"]<0.
    b=solve((.15,.06,.2,.05,.2,.75),1000)
    assert b["t"]==b["r"]==0. and b["raw_t"]<0.
    c=solve((.36,.17,.2,.05,.2,.75),1000)
    assert 0.<c["r"]<c["t"]<1.
    assert not calibration_geometry({})["passes"]


def owned_records():
    yield from grouped.owned_records()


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
        assert result["outcome"] != "UNASSESSABLE_CALIBRATION"
        assert all(all(f["fit"]["geometry"]["passes"] for f in v["fits"].values())
                   for v in result["views"].values())
        assert all(v["panels"]["FULL"]["support"]["passes"] and v["panels"]["UNFAMILIAR"]["support"]["passes"]
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["independent exact matrix power, commuting kernel and boundary calibration proofs",
                     "distinct exact, shape and one-sign complete probability events", "three fit, one calibration and one held fold per view",
                     "both full nested invented strict paths with all four laws"]))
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
