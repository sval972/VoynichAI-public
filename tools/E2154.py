"""Bound same-role repeat probabilities for fixed E2153 spelling profiles."""
from collections import Counter, defaultdict, deque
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
from tools import E2153 as parent

base,page,encode,markers = parent.base,parent.page,parent.encode,parent.markers
grouped,spelling,bridge,memory = parent.grouped,parent.spelling,parent.bridge,parent.memory
annotation,LABELS = parent.annotation,parent.LABELS
SOURCE,VIEWS,HARD_SECONDS = parent.SOURCE,parent.VIEWS,parent.HARD_SECONDS
OUT = "results/E2154"
REG = "data/metadata/E2154_registration.json"
PROTOCOL = "experiments/E2154_PROFILE_COUPLING_REPEAT_CEILING_PROTOCOL.md"
CODE = "tools/E2154.py"
CAP = parent.CAP
LAGS = {"L1":(1000,20),"L1_ON_L3":(500,20),"L3":(500,20)}
SCORE_PANELS = {"FULL":(1000,20),"UNFAMILIAR":(150,15)}
RATE_MARGIN = .005
METRICS = ("UPPER","INDEPENDENT","LOWER")
cohort_fit = parent.cohort_fit


def profile_state(widths, known, targets, typed_width, counts, support):
    """Integrate calibrated joint word/state mass over width and stock status."""
    masses = np.zeros(2)
    floors = {}
    for n in range(1,len(typed_width)):
        w = np.asarray(widths[n])
        z = np.asarray(known[n])
        assert min(w)>0. and np.max(z-w)<1e-12 and min(z)>=0.
        if counts[n]==0:
            assert targets[n]==0. and not z.any()
        elif counts[n]==support[n]:
            assert targets[n]==1. and np.max(np.abs(w-z))<1e-12
        else:
            assert 0.<targets[n]<1. and min(z)>0. and min(w-z)>0.
        split = (z,w-z)
        for i, wanted in enumerate((targets[n],1.-targets[n])):
            if wanted:
                source = split[i]
                raw = fsum(source)
                assert raw>0.
                factor = typed_width[n]*wanted/raw
                masses += factor*source
                floors[n,bool(i)] = factor
    assert abs(fsum(masses)-fsum(typed_width))<1e-10 and masses.min()>0.
    return tuple(masses),floors


def state_budget(in_cap):
    mass = fsum(in_cap)
    assert 0.<mass<=1.+1e-10
    missing = max(0.,1.-mass)
    nominal = tuple(x/mass for x in in_cap)
    extremes = ((in_cap[0]+missing,in_cap[1]),(in_cap[0],in_cap[1]+missing))
    assert all(abs(fsum(x)-1.)<1e-10 and min(x)>0. for x in extremes)
    return nominal,extremes,missing


def fitted_laws(training, support, audit, budget):
    typed,stock,old_novel,typed_info = spelling.fitted_laws(training,CAP,audit,budget)
    ids,pieces,fallback = grouped.fragment_inventory(training,grouped.ALPHABET)
    assert len(ids)<=96 and all(set(x)<=set(grouped.ALPHABET) for x in pieces)
    index = {u:i for i,u in enumerate(ids)}
    prefix = {c:[i for i,s in enumerate(pieces) if s.startswith(c)] for c in grouped.ALPHABET}
    roles,tables,fit_meta = {},{},{}
    stock_width = defaultdict(list)
    for w in sorted(stock):
        stock_width[len(w)].append(w)
    for role in typed_info["widths"]:
        fits = [r for r in training if r["role"]==role]
        all_seq = [tuple(index[u] for u in r["units"]) for r in fits]
        start,orders = grouped.transitions(all_seq,pieces,audit)
        _,edges = bridge.open_counts(all_seq,len(ids),audit)
        smooth,_ = bridge.symmetric_prior(edges)
        pairs,counts,proof = [],[],{}
        for label in LABELS:
            chosen = [s for s,r in zip(all_seq,fits,strict=True) if r["label"]==label]
            actual,adjacent = bridge.open_counts(chosen,len(ids),audit)
            closed,completion = bridge.balanced_completion(actual,audit)
            pseudo = 20*max(1,int(np.count_nonzero(adjacent)))
            p = (closed+pseudo*smooth).sum(axis=2)
            p /= fsum(p.ravel())
            pairs.append(p)
            counts.append(support[role][label]["groups"]+1)
            proof[label] = dict(open=int(actual.sum()),completion=completion,prior_mass=pseudo)
            budget()
        weights = [c/sum(counts) for c in counts]
        starts,laws,_,pair,_,short = parent.mixture(pairs,weights,start,orders[1])
        component_width = np.stack([grouped.output_width(s,t,pieces,CAP,audit)
                                    for s,t in zip(starts,laws,strict=True)],axis=1)
        tables[role] = (starts,tuple(np.stack((law,law)) for law in laws))
        roles[role] = (component_width,weights,proof,pair,short)

    @lru_cache(maxsize=18000)
    def joint_raw(w,role):
        starts,laws = tables[role]
        terms = tuple(grouped.surface(w,s,t,pieces,prefix,audit)[0][0]
                      for s,t in zip(starts,laws,strict=True))
        assert min(terms)>0.
        return terms

    calibrations = {}
    for role,(width,weights,proof,pair,short) in roles.items():
        typed_width = typed_info["widths"][role][2]
        stock_mass = [(0.,0.)]
        calib = [0.]
        for n in range(1,CAP+1):
            known = stock_width[n]
            entries = [joint_raw(w,role) for w in known]
            rates = [typed(w,role)[2] for w in known]
            stock_mass.append(tuple(fsum(t[i] for t in entries) for i in range(2)))
            q = (fsum(exp2(t) for t in rates)/typed_width[n] if audit else
                 fsum(exp2(t-log2(typed_width[n])) for t in rates))
            calib.append(parent.category.category_fractions((q,),len(grouped.ALPHABET)**n,len(known))[0])
        in_cap,factors = profile_state(width,stock_mass,calib,typed_width,
            [len(stock_width[n]) for n in range(CAP+1)],
            [len(grouped.ALPHABET)**n for n in range(CAP+1)])
        state,extremes,overflow = state_budget(in_cap)
        calibrations[role] = state,extremes,factors
        assert abs(1.-fsum(a*b for a,b in zip(calib,typed_width,strict=True))-old_novel[role][2])<1e-10
        fit_meta[role] = dict(weights=weights,state=state,in_cap=in_cap,overflow=overflow,
            extreme_states=extremes,cohorts=proof,common_pair=pair.tolist(),
            short_path=short,common_width=typed_width,component_width=width.tolist(),
            stock_mass=stock_mass,target_stock=calib)
        budget()

    @lru_cache(maxsize=18000)
    def predict(w,role):
        state,extremes,factors = calibrations[role]
        z = factors[len(w),w not in stock]
        a = tuple(z*x for x in joint_raw(w,role))
        assert min(a)>0. and fsum(a)<=1.+1e-12
        return a,state,extremes

    return predict,stock,dict(roles=fit_meta,
        stock_sizes={str(n):len(stock_width[n]) for n in range(1,CAP+1)},
        stock_sha256=sha256(encode(sorted(stock))).hexdigest(),
        inventory_sha256=sha256(encode(list(zip(ids,pieces,strict=True)))).hexdigest(),fallback=fallback)


def coupling(anchor, target, state, t, audit):
    if audit:
        cells = ((state[0]-t,t),(t,state[1]-t))
        joint = fsum(cells[i][j]*(anchor[i]/state[i])*(target[j]/state[j])
                     for i in range(2) for j in range(2))
        return joint/fsum(anchor)
    a,b = (anchor[i]/state[i] for i in range(2))
    x,y = (target[i]/state[i] for i in range(2))
    return (anchor[0]*x+anchor[1]*y-t*(a-b)*(x-y))/fsum(anchor)


def endpoints(anchor,target,state,audit):
    shared = coupling(anchor,target,state,0.,audit)
    independent = fsum(target)
    opposite = coupling(anchor,target,state,min(state),audit)
    replay = coupling(anchor,target,state,state[0]*state[1],audit)
    assert abs(independent-replay)<1e-12
    assert min(shared,opposite)>=-1e-12 and max(shared,opposite)<=1.+1e-12
    return shared,independent,opposite


def repeat_bounds(anchor,state,extremes,audit):
    shared,ind,low = endpoints(anchor,anchor,state,audit)
    # The shared-state repeat is convex in the state mass, so an endpoint
    # of the allowed overflow allocations realizes the upper bound.
    upper = max(coupling(anchor,anchor,p,0.,audit) for p in extremes)
    assert upper+1e-12>=shared and shared+1e-12>=ind and ind+1e-12>=low
    return upper,ind,low


def group_record(rows,predict,stock,audit,budget):
    states = defaultdict(lambda:deque(maxlen=3))
    variants = memory.neighbors(stock,audit)
    samples = defaultdict(list)
    scores = defaultdict(list)
    proof = sha256()
    for i,r in enumerate(rows):
        w,role,p = (r[k] for k in ("word","role","page"))
        history = states[p,role]
        a,state,extremes = predict(w,role)
        if history:
            u = history[-1]
            b,_,_ = predict(u,role)
            upper,ind,low = repeat_bounds(b,state,extremes,audit)
            r1 = (int(w==u),upper,ind,low)
            samples["L1"].append(r1)
            sh,q,_ = endpoints(b,a,state,audit)
            assert min(sh,q)>0.
            value = log2(sh/q)
            scores["FULL"].append(value)
            if w not in stock:
                scores["UNFAMILIAR"].append(value)
            alternatives = variants(u) if u in stock else ()
            if alternatives:
                masses = [predict(v,role)[0] for v in alternatives]
                mass = tuple(fsum(x[j] for x in masses) for j in range(2))
                s,q,k = endpoints(b,mass,state,audit)
                samples["SUBSTITUTION"].append((int(w in alternatives),max(s,k),q,min(s,k)))
            if len(history)==3:
                samples["L1_ON_L3"].append(r1)
                u3 = history[0]
                b3,_,_ = predict(u3,role)
                upper,ind,low = repeat_bounds(b3,state,extremes,audit)
                samples["L3"].append((int(w==u3),upper,ind,low))
        proof.update(encode([r["locus"],r["i"],role,len(history),sha256(w.encode("ascii")).hexdigest()]))
        history.append(w)
        if i%128==0:
            budget()
    panels={}
    for label in (*LAGS,"SUBSTITUTION"):
        data = samples[label]
        panels[label] = dict(n=len(data),obs=sum(r[0] for r in data),
            expected=[fsum(r[i] for r in data) for i in (1,2,3)])
    return dict(words=len(rows),panels=panels,
        score={k:dict(n=len(scores[k]),total=fsum(scores[k])) for k in SCORE_PANELS},
        identity_sha256=proof.hexdigest())


def assess(book,panel,seed,audit):
    active = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,g = sum(r["n"] for r in active.values()),len(active)
    policy = (500,20) if panel=="SUBSTITUTION" else LAGS[panel]
    ready = n>=policy[0] and g>=policy[1]
    metrics = METRICS[:2] if panel=="SUBSTITUTION" else METRICS
    summaries = {}
    for j,which in enumerate(metrics):
        rates = {g:(r["obs"]-r["expected"][j])/r["n"] for g,r in active.items()}
        summaries[which] = dict(residual=memory.infer(rates,seed+j,audit,RATE_MARGIN) if ready else
            dict(status="UNASSESSABLE"),observed=fsum(r["obs"]/r["n"] for r in active.values())/g if g else None,
            expected=fsum(r["expected"][j]/r["n"] for r in active.values())/g if g else None)
    return dict(support=dict(slots=n,groups=g,passes=ready),metrics=summaries)


def assess_score(book,panel,seed,audit):
    active = {g:r["score"][panel] for g,r in book.items() if r["score"][panel]["n"]}
    n,g = sum(r["n"] for r in active.values()),len(active)
    policy = SCORE_PANELS[panel]
    ready = n>=policy[0] and g>=policy[1]
    score = {g:r["total"]/r["n"] for g,r in active.items()}
    return dict(support=dict(slots=n,groups=g,passes=ready),
        shared_over_independent=memory.infer(score,seed,audit,.02) if ready else dict(status="UNASSESSABLE"))


def verdict(views):
    states = [v["panels"]["L1"]["metrics"]["UPPER"]["residual"]["status"] for v in views.values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    if states==["POSITIVE"]*2:
        return "PROFILE_CEILING_EXCEEDED"
    if all(s in ("EQUIVALENT","NEGATIVE") for s in states):
        return "NO_REGISTERED_UPPER_EXCESS"
    return "OPEN_OR_MIXED"


def qualify():
    for audit in (False,True):
        masses = (Fraction(2,5),Fraction(3,5))
        a = (Fraction(7,10),Fraction(1,5))
        b = tuple(1-x for x in a)
        x,y = tuple(w*p for w,p in zip(masses,a)),tuple(w*p for w,p in zip(masses,b))
        u,q,l = endpoints(x,x,masses,audit)
        assert u>q>l
        for i in range(9):
            t = min(masses)*Fraction(i,8)
            repeat = coupling(x,x,masses,t,audit)
            other = coupling(x,y,masses,t,audit)
            exact = (sum(w*p*p for w,p in zip(masses,a))-t*(a[0]-a[1])**2)/sum(x)
            assert abs(repeat-exact)<1e-14 and repeat<=u+1e-14
            assert abs(repeat+other-1)<1e-14
            cap = max(endpoints(x,y,masses,audit)[::2])
            assert other<=cap+1e-14
        tied = tuple(p/2 for p in masses)
        assert all(abs(t-.5)<1e-14 for t in endpoints(tied,tied,masses,audit))
        nominal,extremes,remaining = state_budget((.35,.45))
        cap,_,_ = repeat_bounds((.2,.1),nominal,extremes,audit)
        for i in range(9):
            shift = remaining*i/8
            p = (.35+shift,.45+remaining-shift)
            assert coupling((.2,.1),(.2,.1),p,0.,audit)<=cap+1e-14
        w = [(0.,0.),(.2,.3),(.1,.15)]
        k = [(0.,0.),(.05,.2),(.1,.15)]
        state,factors = profile_state(w,k,[0.,.25,1.],[0.,.6,.4],[0,1,4],[1,2,4])
        assert abs(sum(state)-1.)<1e-14 and (2,True) not in factors
        assert abs(factors[1,False]*sum(k[1])-.15)<1e-14
        assert abs(factors[1,True]*(sum(w[1])-sum(k[1]))-.45)<1e-14
        assert abs(factors[2,False]*sum(w[2])-.4)<1e-14


def evaluate(raw, meta, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw,entries,audit,budget)
    layouts = {}
    for vi, v in enumerate(VIEWS):
        rows = material[v]
        assert len(rows)==(5000,12676)[vi]
        labels, join = annotation.annotate(v,entries[v],meta)
        groups=defaultdict(list)
        for r in rows:
            r["label"] = labels[r["group"]]
            groups[r["group"]].append(r)
        support = {}
        for fold in range(5):
            fit_rows = [r for r in rows if r["fold"]!=fold]
            support[str(fold)] = cohort_fit(fit_rows,budget)
        layouts[v] = (groups,labels,join,support)
    supported = all(c["words"]>=50 and c["groups"]>=4 for _,_,_,support in layouts.values()
                    for fit in support.values() for role in fit.values() for c in role.values())
    views = {}
    for vi, v in enumerate(VIEWS):
        groups,labels,join,support = layouts[v]
        counts = Counter(labels.values())
        assert set(groups)==set(labels)
        if not owned:
            assert tuple(counts[k] for k in (*LABELS,"UNCLASSIFIED")) == ((24,15,4),(26,16,3))[vi]
        info = dict(recorded_groups=dict(counts),join=join,fitting_support=support,groups=len(groups),
                    words=len(material[v]))
        if not supported:
            views[v] = info
            continue
        book,fits = {},{}
        for fold in range(5):
            train = [r for r in material[v] if r["fold"]!=fold]
            held = sorted(g for g in groups if folds[g]==fold)
            other = {r["group"] for r in train}
            assert held and other and not other.intersection(held)
            score,stock,params = fitted_laws(train,support[str(fold)],audit,budget)
            fits[str(fold)] = dict(train=sorted(other),held=held,train_words=len(train),model=params)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g] = group_record(groups[g],score,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert book.keys()==groups.keys()
        panels = {k:assess(book,k,2154000+1000*vi+100*j,audit) for j,k in enumerate(LAGS)}
        panels["SUBSTITUTION"] = assess(book,"SUBSTITUTION",2154400+1000*vi,audit)
        scores = {k:assess_score(book,k,2154500+1000*vi+j,audit) for j,k in enumerate(SCORE_PANELS)}
        views[v] = dict(**info,ledger=book,panels=panels,fits=fits,scores=scores)
    outcome = verdict(views) if supported else "UNASSESSABLE_FITTING_COHORTS"
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def verify_producer_receipt(out, freeze, sources):
    rec = base.load(f"{out}/producer_complete.json")
    assert rec["freeze_commit"]==freeze and rec["status"]=="COMPLETE"
    assert rec["sources_consumed"]==list(reversed(sources))
    payload = f"{out}/producer.json.gz"
    assert rec["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        (text_path,digest),(meta_path,meta_digest) = tuple(sources.items())
        base.write(f"{out}/{phase}_metadata_journal.json",dict(path=meta_path,sha256=meta_digest,
            role="OWNED_ANNOTATIONS" if owned else "DERIVED_E1142_TRAIN_ANNOTATIONS"))
        consumed.append(meta_path)
        with (ROOT/meta_path).open("rb") as file:
            frame_bytes = file.read(8*1024**2)
            assert 0<len(frame_bytes)<8*1024**2
        assert sha256(frame_bytes).hexdigest()==meta_digest
        meta = json.loads(frame_bytes)
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=text_path,sha256=digest,
                role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(text_path)
            raw = markers.edits.read_archive(text_path,digest,True)
            result = evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,
            elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path,meta = out+"/invented.jsonl.gz",out+"/invented_annotation.json"
        joins,teachers,classification = [],defaultdict(dict),{}
        with gzip.open(ROOT/path,"xb") as f:
            for row,split,folds in parent.prior.owned_records():
                f.write(encode(row))
                if not row["view"].endswith("|strict-v1"):
                    continue
                source,group,locus = (row[k] for k in ("source","folio_group","locus_id"))
                if group not in teachers[source]:
                    i = len(teachers[source])
                    label = None if i==0 else LABELS[(i//5)%2]
                    teachers[source][group] = label
                    classification[f"{source}:{group}"] = dict(source=source,group=group,teacher=label,records=1,
                        L_codes=[label] if label else [],L_states={"known":1} if label else {"unknown":1},
                        reason="ALL_KNOWN_SAME" if label else "UNKNOWN_OR_MIXED")
                joins.append(dict(view=source+"_EVA",source_index=len(joins),locus=locus,
                                  page=locus.rsplit(".",1)[0],group=group,fold=row["fold"]))
        base.write(meta,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
        sources = {p:base.sha(p) for p in (path,meta)}
        run_once(sources,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,sources)
        receipt = run_once(sources,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["L1"]["support"]["passes"] and v["panels"]["L3"]["support"]["passes"] for v in result["views"].values())
        assert all(len(v["fits"])==5 and v["recorded_groups"]["UNCLASSIFIED"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["planted full-family repeat and related-spelling bounds",
            "both full annotated invented paths, latent mass normalization and exact independent marginals"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,SOURCE)
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
