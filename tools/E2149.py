"""Test stationary group direction with minimal pooled balance completion."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E2096 as memory, E2133 as previous

grouped, category, spelling = previous.grouped,previous.category,previous.spelling
base,page,encode,markers = previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS,HARD_SECONDS = previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
OUT = "results/E2149"
REG = "data/metadata/E2149_registration.json"
PROTOCOL = "experiments/E2149_OPEN_GROUP_FLOW_DIRECTION_PROTOCOL.md"
CODE = "tools/E2149.py"
CAP = 48
MODELS = ("REV_MIN", "DIR_MIN", "REV_WRAP", "DIR_WRAP", "REV1", "DIR_NONCYCLIC", "TYPED2", "CAL_CLOCK")
PANELS = {"FULL": (1000,20), "UNFAMILIAR": (150,15)}
CONTRASTS = {
    "DIR_MIN_OVER_REV_MIN": (1,0),
    "DIR_MIN_OVER_CAL_CLOCK": (1,7),
    "REV_MIN_OVER_CAL_CLOCK": (0,7),
    "DIR_WRAP_OVER_REV_WRAP": (3,2),
    "DIR_MIN_OVER_DIR_WRAP": (1,3),
    "REV_MIN_OVER_REV_WRAP": (0,2),
    "DIR_NONCYCLIC_OVER_DIR_MIN": (5,1),
    "DIR_MIN_OVER_TYPED2": (1,6),
    "REV_MIN_OVER_REV1": (0,4),
}


def open_counts(sequences,n,audit):
    triples=np.zeros((n,n,n),dtype=np.int64)
    edges=np.zeros((n,n),dtype=np.int64)
    if audit:
        transitions=Counter((a,b,c) for s in sequences for a,b,c in zip(s,s[1:],s[2:]))
        adjacent=Counter((a,b) for s in sequences for a,b in zip(s,s[1:]))
        for key,number in transitions.items():
            triples[key]=number
        for key,number in adjacent.items():
            edges[key]=number
    else:
        for s in sequences:
            a=np.asarray(s,dtype=np.intp)
            np.add.at(triples,(a[:-2],a[1:-1],a[2:]),1)
            np.add.at(edges,(a[:-1],a[1:]),1)
    assert triples.sum()==sum(max(len(s)-2,0) for s in sequences)
    assert edges.sum()==sum(len(s)-1 for s in sequences)
    return triples,edges


def balanced_completion(open_triples,audit):
    """Use every feasible one-edge shipment and send remaining mass two edges."""
    divergence=open_triples.sum(axis=2)-open_triples.sum(axis=0)
    supply=np.maximum(-divergence,0)
    demand=np.maximum(divergence,0)
    total=int(supply.sum())
    assert total==int(demand.sum())
    n=len(supply)
    left=supply.sum(axis=0)
    right=demand.sum(axis=1)
    direct=np.minimum(left,right)
    max_direct=int(direct.sum())
    short_mass=total-max_direct
    added=np.zeros(open_triples.shape,dtype=float)
    residual_s,residual_t=supply.astype(float),demand.astype(float)
    for pivot in range(n):
        if direct[pivot]:
            if audit:
                for a in np.flatnonzero(supply[:,pivot]):
                    for c in np.flatnonzero(demand[pivot,:]):
                        added[a,pivot,c]=(int(direct[pivot])*int(supply[a,pivot])*int(demand[pivot,c])
                                          /(int(left[pivot])*int(right[pivot])))
                residual_s[:,pivot]=supply[:,pivot]*(1-direct[pivot]/left[pivot])
                residual_t[pivot,:]=demand[pivot,:]*(1-direct[pivot]/right[pivot])
            else:
                flow=np.outer(supply[:,pivot],demand[pivot,:])
                added[:,pivot,:]=flow*float(direct[pivot])/(float(left[pivot])*float(right[pivot]))
                residual_s[:,pivot]-=added[:,pivot,:].sum(axis=1)
                residual_t[pivot,:]-=added[:,pivot,:].sum(axis=0)
    assert min(residual_s.min(),residual_t.min())>=-1e-10
    if not audit:
        # Exact residual marginals cancel at every exhausted pool.
        residual_s=np.maximum(residual_s,0.)
        residual_t=np.maximum(residual_t,0.)
    assert abs(residual_s.sum()-short_mass)<1e-8 and abs(residual_t.sum()-short_mass)<1e-8
    assert np.max(residual_s.sum(axis=0)*residual_t.sum(axis=1))<1e-8
    if short_mass:
        if audit:
            for i in range(n):
                added[i,:,:]+=np.outer(residual_s[i,:],residual_t.sum(axis=1))/short_mass
                added[:,i,:]+=np.outer(residual_s.sum(axis=0),residual_t[i,:])/short_mass
        else:
            added+=residual_s[:,:,None]*residual_t.sum(axis=1)[None,None,:]/short_mass
            added+=residual_s.sum(axis=0)[:,None,None]*residual_t[None,:,:]/short_mass
    closed=open_triples+added
    required=total+short_mass
    assert abs(added.sum()-required)<1e-8
    assert added.min()>=0. and np.max(np.abs(closed.sum(axis=2)-closed.sum(axis=0)))<1e-8
    return closed,dict(supply=total,one_edge=max_direct,two_edge=short_mass,added=required)


def symmetric_prior(edges):
    n=len(edges)
    balanced=(edges+edges.T)*.5+1./n
    weight=balanced.sum(axis=1)
    prior=balanced[:,:,None]*balanced[None,:,:]/weight[None,:,None]
    prior/=fsum(map(float,weight))
    assert abs(prior.sum()-1.)<1e-12
    assert np.max(np.abs(prior-prior.transpose(2,1,0)))<1e-12
    assert np.max(np.abs(prior.sum(axis=2)-prior.sum(axis=0)))<1e-12
    return prior,20*max(1,int(np.count_nonzero(edges)))


def transition_pair(closed,prior,prior_strength,base_law):
    n=len(prior)
    directed=closed+prior_strength*prior
    reversible=(directed+directed.transpose(2,1,0))*.5
    output=[]
    diagnostics={}
    for name,c in (("reversible",reversible),("directed",directed)):
        out=c.sum(axis=2)
        balance=np.max(np.abs(out-c.sum(axis=0)))
        reverse_gap=np.max(np.abs(c-c.transpose(2,1,0)))
        assert balance<1e-8
        if name=="reversible":
            assert reverse_gap<1e-8
        fitted=base_law.copy()
        fitted[:n,:,:n]=c/out[:,:,None]*(1.-base_law[:n,:,n,None])
        assert np.array_equal(fitted[:,:,n],base_law[:,:,n]) and np.array_equal(fitted[n],base_law[n])
        assert fitted.min()>0. and np.max(np.abs(fitted.sum(axis=2)-1.))<1e-12
        output.append(fitted)
        diagnostics[name]=dict(balance=float(balance),reverse_gap=float(reverse_gap))
    return np.stack(output),diagnostics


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
        actual,edges=open_counts(sequences,len(ids),audit)
        closed_min,amount=balanced_completion(actual,audit)
        wrapped,_=previous.cyclic_counts(sequences,len(ids),audit)
        assert np.all(wrapped>=actual)
        n_wrap=int(wrapped.sum()-actual.sum())
        assert amount["added"]<=n_wrap
        reverse_min,_=balanced_completion(actual.transpose(2,1,0),audit)
        assert np.max(np.abs(reverse_min-closed_min.transpose(2,1,0)))<1e-8
        prior,strength=symmetric_prior(edges)
        min_laws,min_meta=transition_pair(closed_min,prior,strength,orders[1])
        wrap_laws,wrap_meta=transition_pair(wrapped,prior,strength,orders[1])
        baseline=np.stack((first[0],orders[1]))
        tables=(min_laws,wrap_laws,baseline)
        widths=tuple(grouped.output_width(start,p,pieces,cap,audit).tolist() for pair in tables for p in pair)
        roles[role]=(start,tables,widths)
        fit_meta[role]=dict(open=int(actual.sum()),adjacent=int(edges.sum()),wrapped_added=n_wrap,
                            matched_prior_count=strength,completion=amount,minimum_flow=min_meta,
                            wrap_flow=wrap_meta,open_sha256=sha256(actual.astype("<i8").tobytes()).hexdigest(),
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
    assert all(abs(v["raw"]-v["sums"]["DIR_MIN_OVER_REV_MIN"]-v["allocation"])<1e-8 for v in panels.values())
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
    main=[t["DIR_MIN_OVER_REV_MIN"]["status"] for t in tests]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if all(t["DIR_MIN_OVER_REV_MIN"]["status"]==t["DIR_MIN_OVER_CAL_CLOCK"]["status"]=="POSITIVE"
           for t in tests):
        return "DIRECTION_SURVIVES_MINIMAL_POOLED_BALANCE"
    if all(t["DIR_MIN_OVER_REV_MIN"]["status"] in ("EQUIVALENT","NEGATIVE") and
           t["REV_MIN_OVER_CAL_CLOCK"]["status"]=="POSITIVE" for t in tests):
        return "REVERSIBLE_MINIMUM_FLOW_SUFFICIENT_FOR_COMPARISON"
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
        panels={name:assess(book,name,2149000+1000*vi+100*j,audit)
                for j,name in enumerate(PANELS)}
        checks=repeat_checks(book,2149500+1000*vi,audit)
        novelty=memory.infer({g:r["novelty"]/r["panels"]["FULL"]["n"] for g,r in book.items()},
                             2149600+1000*vi,audit,.05)
        views[v]=dict(ledger=book,panels=panels,fits=fits,repeat=checks,novelty=novelty)
    return dict(outcome=verdict(views),views=views,models=MODELS,source_policy_counts=policy,protected_access=False)


def qualify():
    for audit in (False,True):
        for seqs,supply,direct,needed in (
            (((0,1,0,1),),0,0,0),
            (((0,1,0),),1,1,1),
            (((0,1,2),),1,0,2),
        ):
            observed,edges=open_counts(seqs,3,audit)
            closed,receipt=balanced_completion(observed,audit)
            assert receipt["supply"]==supply and receipt["one_edge"]==direct and receipt["added"]==needed
            assert abs(closed.sum()-observed.sum()-needed)<1e-12
            prior,strength=symmetric_prior(edges)
            assert strength>=20 and abs(prior.sum()-1.)<1e-12
        assert assess({},"FULL",2149000,audit)["support"]["passes"] is False
    sequences=((0,1,2,1,0),(1,0,2),(2,1,1,2),(0,2,1),(2,2,1))
    a,e=open_counts(sequences,3,False)
    b,f=open_counts(sequences,3,True)
    assert np.array_equal(a,b) and np.array_equal(e,f)
    c,i=balanced_completion(a,False)
    d,j=balanced_completion(b,True)
    assert i==j and np.max(np.abs(c-d))<1e-12
    rev,_=balanced_completion(a.transpose(2,1,0),True)
    assert np.max(np.abs(c.transpose(2,1,0)-rev))<1e-12
    # Expand the two-edge shipments explicitly in a small exact fixture.
    imbalance=a.sum(axis=2)-a.sum(axis=0)
    keys=list(np.ndindex(imbalance.shape))
    supplies={at:max(0,-int(imbalance[at])) for at in keys}
    demands={at:max(0,int(imbalance[at])) for at in keys}
    added=defaultdict(Fraction)
    for middle in range(len(imbalance)):
        outgoing=[x for x in keys if x[1]==middle and supplies[x]]
        incoming=[x for x in keys if x[0]==middle and demands[x]]
        n,m=sum(supplies[x] for x in outgoing),sum(demands[y] for y in incoming)
        if n and m:
            for x in outgoing:
                for y in incoming:
                    added[x+(y[1],)]=Fraction(min(n,m)*supplies[x]*demands[y],n*m)
    s={x:Fraction(supplies[x])-sum(v for edge,v in added.items() if edge[:2]==x) for x in keys}
    t={y:Fraction(demands[y])-sum(v for edge,v in added.items() if edge[1:]==y) for y in keys}
    assert sum(s.values())==sum(t.values()) and min(*s.values(),*t.values())>=0
    for x in keys:
        for y in keys:
            if s[x] and t[y]:
                assert x[1]!=y[0]
                shipment=s[x]*t[y]/sum(s.values())
                added[x+(y[0],)]+=shipment
                added[(x[1],)+y]+=shipment
    exact={g:Fraction(int(a[g]))+added[g] for g in np.ndindex(a.shape)}
    for x in keys:
        assert sum(v for g,v in exact.items() if g[:2]==x)==sum(v for g,v in exact.items() if g[1:]==x)
    assert sum(added.values())==i["added"]
    assert all(abs(float(v)-c[g])<1e-12 for g,v in exact.items())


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
                 complete=receipt, checks=["minimum one- and two-step added balance with independently checked paths",
                     "exact reversal equivariance and same shared prior for both completion routes",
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
