"""Test direction with identical stationary ordered-pair probabilities."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2096 as memory, E2133 as previous, E2149 as bridge

grouped, category, spelling = previous.grouped,previous.category,previous.spelling
base,page,encode,markers = previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS,HARD_SECONDS = previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT = "results/E2150"
REG = "data/metadata/E2150_registration.json"
PROTOCOL = "experiments/E2150_SHARED_STATIONARY_PAIR_DIRECTION_PROTOCOL.md"
CODE = "tools/E2150.py"
CAP = 48
MAX_ITERATIONS = 768
FIT_RELATIVE_TOLERANCE = 2e-13
MODELS = ("REV_PAIR", "DIR_PAIR", "REV_PROJECTED", "REV_MIN", "DIR_MIN",
          "DIR_NONCYCLIC", "TYPED2", "CAL_CLOCK")
PANELS = {"FULL": (1000,20), "UNFAMILIAR": (150,15)}
CONTRASTS = {
    "DIR_PAIR_OVER_REV_PAIR": (1,0),
    "DIR_PAIR_OVER_REV_PROJECTED": (1,2),
    "DIR_PAIR_OVER_CAL_CLOCK": (1,7),
    "REV_PAIR_OVER_CAL_CLOCK": (0,7),
    "REV_PROJECTED_OVER_CAL_CLOCK": (2,7),
    "DIR_MIN_OVER_REV_MIN": (4,3),
    "DIR_PAIR_OVER_DIR_MIN": (1,4),
    "REV_PROJECTED_OVER_REV_PAIR": (2,0),
    "DIR_NONCYCLIC_OVER_DIR_PAIR": (5,1),
    "DIR_PAIR_OVER_TYPED2": (1,6),
}


def pair_budget(edges):
    n=len(edges)
    weight=(edges+edges.T)*.5+1./n
    target=weight/fsum(map(float,weight.ravel()))
    assert np.array_equal(target,target.T) and abs(target.sum()-1.)<1e-12
    return target


def flow_errors(flow,target):
    return float(np.max(np.abs(flow.sum(axis=2)/target-1.))),float(
        np.max(np.abs(flow.sum(axis=0)/target-1.)))


def fit_flow(raw,target,audit,budget):
    """KL project each pivot matrix to the two prescribed marginals."""
    assert raw.min()>0. and target.min()>0.
    assert np.array_equal(target,target.T)
    if audit:
        source=np.log(raw)
        log_target=np.log(target)
        column=np.zeros_like(target)
        for step in range(MAX_ITERATIONS):
            row=log_target-np.logaddexp.reduce(source+column[None,:,:],axis=2)
            column=log_target-np.logaddexp.reduce(source+row[:,:,None],axis=0)
            flow=np.exp(source+row[:,:,None]+column[None,:,:])
            if max(flow_errors(flow,target))<=FIT_RELATIVE_TOLERANCE:
                break
            if step%32==0:
                budget()
        else:
            raise ArithmeticError("Log scaling did not reach the common margins")
    else:
        flow=raw.copy()
        for step in range(MAX_ITERATIONS):
            flow*= (target/flow.sum(axis=2))[:,:,None]
            flow*= (target/flow.sum(axis=0))[None,:,:]
            if max(flow_errors(flow,target))<=FIT_RELATIVE_TOLERANCE:
                break
            if step%32==0:
                budget()
        else:
            raise ArithmeticError("Direct scaling did not reach the common margins")
    return flow


def certified_law(flow,raw,target,stopped_law,reversible):
    if reversible:
        assert np.max(np.abs(flow-flow.transpose(2,1,0)))<1e-12
        flow=(flow+flow.transpose(2,1,0))*.5
        assert np.array_equal(flow,flow.transpose(2,1,0))
    row_error,column_error=flow_errors(flow,target)
    assert max(row_error,column_error)<=FIT_RELATIVE_TOLERANCE
    kkt=None
    if raw is not None:
        log_scale=np.log(flow/raw)
        cross=log_scale-log_scale[:,:,:1]-log_scale[:1,:,:]+log_scale[:1,:,:1]
        kkt=float(np.max(np.abs(cross)))
        assert kkt<5e-11
    assert flow.min()>0.
    n=len(target)
    rows=flow.sum(axis=2)
    law=stopped_law.copy()
    law[:n,:,:n]=flow/rows[:,:,None]*(1.-stopped_law[:n,:,n,None])
    assert np.array_equal(law[:,:,n],stopped_law[:,:,n]) and np.array_equal(law[n],stopped_law[n])
    weights=law[:n,:,:n]/(1.-law[:n,:,n,None])
    replay=target[:,:,None]*weights
    assert max(flow_errors(replay,target))<3*FIT_RELATIVE_TOLERANCE
    assert law.min()>0. and np.max(np.abs(law.sum(axis=2)-1.))<1e-12
    stats=dict(row_error=row_error,column_error=column_error,kkt=kkt,
               reverse_gap=float(np.max(np.abs(flow-flow.transpose(2,1,0)))),
               replay_error=max(flow_errors(replay,target)))
    return law,stats


def fitted_laws(training,cap,audit,budget):
    typed,stock,old_novel,typed_info=spelling.fitted_laws(training,cap,audit,budget)
    ids,pieces,fallback=grouped.fragment_inventory(training,grouped.ALPHABET)
    assert len(ids)<=96 and all(set(x)<=set(grouped.ALPHABET) for x in pieces)
    index={u:i for i,u in enumerate(ids)}
    prefix={c:[i for i,s in enumerate(pieces) if s.startswith(c)] for c in grouped.ALPHABET}
    roles={}
    fit_meta={}
    for role,types in typed_info["widths"].items():
        sequences=[tuple(index[u] for u in r["units"]) for r in training if r["role"]==role]
        start,orders=grouped.transitions(sequences,pieces,audit)
        start_check,first=previous.direction.fit_grouped(sequences,pieces,audit)
        assert np.array_equal(start,start_check) and np.array_equal(orders[0],first[1])
        actual,edges=bridge.open_counts(sequences,len(ids),audit)
        target=pair_budget(edges)
        prior,strength=bridge.symmetric_prior(edges)
        assert max(flow_errors(prior,target))<1e-12
        raw=actual+strength*prior
        symmetric=(raw+raw.transpose(2,1,0))*.5
        directed=fit_flow(raw,target,audit,budget)
        projected=fit_flow(symmetric,target,audit,budget)
        matched=(directed+directed.transpose(2,1,0))*.5
        antisymmetric=directed-matched
        match_error=float(np.max(np.abs(antisymmetric+antisymmetric.transpose(2,1,0))))
        assert match_error<1e-12
        dl,dstats=certified_law(directed,raw,target,orders[1],False)
        rl,rstats=certified_law(projected,symmetric,target,orders[1],True)
        ml,mstats=certified_law(matched,None,target,orders[1],True)
        minimum,mass=bridge.balanced_completion(actual,audit)
        min_laws,min_meta=bridge.transition_pair(minimum,prior,strength,orders[1])
        tables=(np.stack((ml,dl)),np.stack((rl,min_laws[0])),np.stack((min_laws[1],orders[1])))
        widths=tuple(grouped.output_width(start,p,pieces,cap,audit).tolist() for pair in tables for p in pair)
        roles[role]=(start,tables,widths)
        fit_meta[role]=dict(open=int(actual.sum()),adjacent=int(edges.sum()),prior_mass=strength,
                            completion=mass,minimum_flow=min_meta,symmetric_match_error=match_error,
                            pair_flow=dict(reversible=mstats,projected=rstats,directed=dstats),
                            shared_pair_sha256=sha256(target.astype("<f8").tobytes()).hexdigest(),
                            common_width=types[2],group_widths=widths)
        budget()

    @lru_cache(maxsize=18000)
    def raw_bits(word,role):
        start,tables,widths=roles[role]
        surface=[]
        for p in tables:
            probability,_=grouped.surface(word,start,p,pieces,prefix,audit)
            surface.extend(probability)
        width=len(word)
        common=log2(typed_info["widths"][role][2][width])
        bits=tuple(common+log2(p/w[width]) for p,w in zip(surface,widths,strict=True))
        _,typed2,clock=typed(word,role)
        assert all(x<=common+1e-9 for x in (*bits,typed2,clock))
        return (*bits,typed2,clock)

    grouped_stock=defaultdict(list)
    for word in sorted(stock):
        grouped_stock[len(word)].append(word)
    category_masses,common_novel={},{}
    for role in roles:
        widths=typed_info["widths"][role][2]
        masses=[(0.,)*len(MODELS)]
        for n in range(1,cap+1):
            values=[raw_bits(w,role) for w in grouped_stock[n]]
            if audit:
                seen=[fsum(exp2(s[i]) for s in values)/widths[n] for i in range(len(MODELS))]
            else:
                seen=[fsum(exp2(s[i]-log2(widths[n])) for s in values) for i in range(len(MODELS))]
            masses.append(category.category_fractions(seen,len(grouped.ALPHABET)**n,len(values)))
        novel=1.-fsum(p[-1]*w for p,w in zip(masses,widths,strict=True))
        assert 0.<novel<1. and abs(novel-old_novel[role][2])<1e-10
        category_masses[role]=masses
        common_novel[role]=novel
        budget()

    @lru_cache(maxsize=18000)
    def predict(word,role):
        raw=raw_bits(word,role)
        unfamiliar=word not in stock
        n=len(word)
        bits,allocation=previous.parent.equalize(raw,category_masses[role][n],unfamiliar,
                                                 log2(typed_info["widths"][role][2][n]))
        return bits,unfamiliar,raw[1]-raw[0],allocation

    return predict,common_novel,dict(roles=fit_meta,common_novel=common_novel,
        stock_sizes={str(n):len(grouped_stock[n]) for n in range(1,cap+1)},
        category_masses=category_masses,stock_sha256=sha256(encode(sorted(stock))).hexdigest(),
        inventory_sha256=sha256(encode(list(zip(ids,pieces,strict=True)))).hexdigest(),fallback=fallback)


def group_record(rows,predict,common_novel,budget):
    values=defaultdict(list)
    previous_word={}
    repeats=[]
    proof=sha256()
    for i,r in enumerate(rows):
        word,role,p=r["word"],r["role"],r["page"]
        current,unfamiliar,raw,shift=predict(word,role)
        point=(current,raw,shift)
        values["FULL"].append(point)
        values["NOVELTY"].append(int(unfamiliar)-common_novel[role])
        if unfamiliar:
            values["UNFAMILIAR"].append(point)
        key=p,role
        if key in previous_word:
            anchor=previous_word[key]
            expected=tuple(exp2(x) for x in predict(anchor,role)[0])
            repeats.append((word==anchor,expected))
        previous_word[key]=word
        proof.update(encode([r["locus"],r["i"],role,unfamiliar,sha256(word.encode("ascii")).hexdigest()]))
        if i%128==0:
            budget()
    panels={}
    for name in PANELS:
        points=values[name]
        panels[name]=dict(n=len(points),sums={k:fsum(x[0][a]-x[0][b] for x in points)
                                         for k,(a,b) in CONTRASTS.items()},
                          raw=fsum(x[1] for x in points),allocation=fsum(x[2] for x in points))
    assert all(abs(v["raw"]-v["sums"]["DIR_PAIR_OVER_REV_PAIR"]-v["allocation"])<1e-8 for v in panels.values())
    return dict(panels=panels,novelty=fsum(values["NOVELTY"]),repeat=dict(n=len(repeats),actual=sum(x[0] for x in repeats),
        expected=[fsum(x[1][i] for x in repeats) for i in range(len(MODELS))]),identity_sha256=proof.hexdigest())


def assess(book,panel,seed,audit):
    groups={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n=sum(r["n"] for r in groups.values())
    a,b=PANELS[panel]
    ready=n>=a and len(groups)>=b
    tests={}
    for j,k in enumerate(CONTRASTS):
        effect={g:r["sums"][k]/r["n"] for g,r in groups.items()}
        tests[k]=memory.infer(effect,seed+j,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=len(groups),passes=ready),tests=tests)


def repeat_checks(book,seed,audit):
    groups={g:r["repeat"] for g,r in book.items() if r["repeat"]["n"]}
    ready=len(groups)>=20 and sum(r["n"] for r in groups.values())>=500
    result={}
    for j,k in enumerate(MODELS):
        delta={g:(v["actual"]-v["expected"][j])/v["n"] for g,v in groups.items()}
        result[k]=memory.infer(delta,seed+j,audit,.005) if ready else dict(status="UNASSESSABLE")
    return result


def verdict(views):
    tests=[v["panels"][name]["tests"] for v in views.values() for name in PANELS]
    main=[t["DIR_PAIR_OVER_REV_PAIR"]["status"] for t in tests]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if all(t["DIR_PAIR_OVER_REV_PAIR"]["status"]==t["DIR_PAIR_OVER_REV_PROJECTED"]["status"]
           ==t["DIR_PAIR_OVER_CAL_CLOCK"]["status"]=="POSITIVE"
           for t in tests):
        return "DIRECTION_SURVIVES_IDENTICAL_STATIONARY_PAIRS"
    if all(t["DIR_PAIR_OVER_REV_PAIR"]["status"] in ("EQUIVALENT","NEGATIVE") and
           t["DIR_PAIR_OVER_REV_PROJECTED"]["status"] in ("EQUIVALENT","NEGATIVE") and
           t["REV_PROJECTED_OVER_CAL_CLOCK"]["status"]=="POSITIVE" for t in tests):
        return "REVERSIBLE_SHARED_PAIR_SUFFICIENT_FOR_COMPARISON"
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
        book,fits={},{}
        for fold in range(5):
            train=[r for r in rows if r["fold"]!=fold]
            held=sorted(g for g in groups if folds[g]==fold)
            other={r["group"] for r in train}
            assert held and other and not other.intersection(held)
            predict,novel,info=fitted_laws(train,CAP,audit,budget)
            fits[str(fold)]=dict(train=sorted(other),held=held,train_words=len(train),model=info)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g]=group_record(groups[g],predict,novel,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert set(book)==set(groups)
        panels={name:assess(book,name,2150000+1000*vi+100*j,audit)
                for j,name in enumerate(PANELS)}
        checks=repeat_checks(book,2150500+1000*vi,audit)
        novelty=memory.infer({g:r["novelty"]/r["panels"]["FULL"]["n"] for g,r in book.items()},
                             2150600+1000*vi,audit,.05)
        views[v]=dict(ledger=book,panels=panels,fits=fits,repeat=checks,novelty=novelty)
    return dict(outcome=verdict(views),views=views,models=MODELS,source_policy_counts=policy,protected_access=False)


def qualify():
    target=np.full((3,3),1./9)
    base=np.full((3,3,3),1./27)
    antisymmetric=np.array(((0.,1.,-1.),(-1.,0.,1.),(1.,-1.,0.)))
    alternative=base+.005*antisymmetric[:,None,:]
    scale1=np.array(((2.,4.,5.),(1.,3.,3.),(6.,2.,2.)))
    scale2=np.array(((1.,2.,3.),(4.,2.,3.),(2.,1.,5.)))
    raw=alternative*scale1[:,:,None]*scale2[None,:,:]
    stable=base*scale1[:,:,None]*scale2[None,:,:]
    for audit in (False,True):
        fit=fit_flow(raw,target,audit,lambda:None)
        assert np.max(np.abs(fit-alternative))<1e-12
        assert np.max(np.abs(fit_flow(stable,target,audit,lambda:None)-base))<1e-12
        sym=(raw+raw.transpose(2,1,0))*.5
        rev=fit_flow(sym,target,audit,lambda:None)
        assert np.max(np.abs(rev-rev.transpose(2,1,0)))<1e-12
        bk=np.full((4,3,4),.25)
        d,stats=certified_law(fit,raw,target,bk,False)
        r,rs=certified_law(rev,sym,target,bk,True)
        matched=(fit+fit.transpose(2,1,0))*.5
        m,ms=certified_law(matched,None,target,bk,True)
        assert stats["reverse_gap"]>.005 and rs["reverse_gap"]==0.
        assert ms["reverse_gap"]==0. and np.max(np.abs(matched-base))<1e-12
        assert np.array_equal(d[-1],r[-1]) and np.array_equal(d[:,:,-1],r[:,:,-1])
        assert np.array_equal(m[-1],d[-1]) and np.array_equal(m[:,:,-1],d[:,:,-1])
        assert not assess({},"FULL",2150000,audit)["support"]["passes"]


def owned_records():
    yield from grouped.owned_records()


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out,freeze,expected_path)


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
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["independent direct and log-domain scaling with planted optimum",
                     "certificate for the two common pair margins, shared stopped edges and exact reversible symmetry",
                     "both full invented complete-word and common-cap calibration paths"]))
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
