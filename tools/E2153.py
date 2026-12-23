"""Compare persistent word profiles to their exact local three-fragment projection."""
from collections import Counter, defaultdict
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
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E1978 as intake, E2151 as prior, E2152 as projection

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
grouped, category, spelling = prior.grouped, prior.category, prior.spelling
memory, bridge, common = prior.memory, prior.bridge, prior.common
annotation = intake.annotation
SOURCE, VIEWS, HARD_SECONDS = intake.SOURCE, prior.VIEWS, prior.HARD_SECONDS
LABELS = annotation.LABELS
OUT = "results/E2153"
REG = "data/metadata/E2153_registration.json"
PROTOCOL = "experiments/E2153_PERSISTENT_PROFILE_COMMON_TRIPLES_PROTOCOL.md"
CODE = "tools/E2153.py"
CAP = prior.CAP
MODELS = ("PERSISTENT", "LOCAL", "CORE", "PAIR", "TYPED2", "CAL_CLOCK")
PANELS = prior.PANELS
CONTRASTS = {
    "PERSISTENT_OVER_LOCAL": (0, 1),
    "PERSISTENT_OVER_CAL_CLOCK": (0, 5),
    "LOCAL_OVER_CAL_CLOCK": (1, 5),
    "LOCAL_OVER_PAIR": (1, 3),
    "CORE_OVER_PAIR": (2, 3),
    "PERSISTENT_OVER_CORE": (0, 2),
    "LOCAL_OVER_CORE": (1, 2),
    "PERSISTENT_OVER_TYPED2": (0, 4),
    "LOCAL_OVER_TYPED2": (1, 4),
}


def continue_law(pooled, first, later):
    n = len(first)
    law = pooled.copy()
    hazard = pooled[:, :, n]
    law[n, :, :n] = first * (1. - hazard[n, :, None])
    law[:n, :, :n] = later * (1. - hazard[:n, :, None])
    assert np.array_equal(law[:, :, n], hazard)
    assert law.min() > 0. and np.max(np.abs(law.sum(axis=2) - 1.)) < 1e-12
    return law


def mixture(pairs, weights, start, pooled):
    margins = [p.sum(axis=1) for p in pairs]
    pair = sum(w*p for w,p in zip(weights,pairs,strict=True))
    single = pair.sum(axis=1)
    assert all(np.max(np.abs(s-p.sum(axis=0))) < 1e-12 for s,p in zip(margins,pairs,strict=True))
    assert abs(pair.sum() - 1.) < 1e-12
    joint = sum(w*p[:,:,None]*p[None,:,:]/s[None,:,None]
                for w,p,s in zip(weights,pairs,margins,strict=True))
    assert max(common.flow_errors(joint,pair)) < 1e-12

    starts, laws = [], []
    for w,p,s in zip(weights,pairs,margins,strict=True):
        starts.append(start*w*s/single)
        q = p/s[:,None]
        laws.append(continue_law(pooled,q,q[None,:,:]))
    first = pair/single[:,None]
    local = continue_law(pooled,first,joint/pair[:,:,None])
    single_err = float(np.max(np.abs(sum(starts)-start)))
    pair_paths = [origin[:,None]*law[-1,:,:-1] for origin,law in zip(starts,laws,strict=True)]
    local_path = start[:,None]*local[-1,:,:-1]
    pair_err = float(np.max(np.abs(sum(pair_paths)-local_path)))
    p3 = sum(m[:,:,None]*law[:-1,:,:-1] for m,law in zip(pair_paths,laws,strict=True))
    l3 = local_path[:,:,None]*local[:-1,:,:-1]
    triple_err = float(np.max(np.abs(p3-l3)))
    assert max(single_err,pair_err,triple_err) < 1e-12
    return starts,laws,local,pair,first,dict(first=single_err,pair=pair_err,triple=triple_err)


def cohort_fit(training, budget):
    support = {}
    for role in sorted({r["role"] for r in training}):
        role_rows = [r for r in training if r["role"]==role]
        counts = {}
        for label in LABELS:
            known = [r for r in role_rows if r["label"]==label]
            counts[label] = dict(words=len(known),groups=len({r["group"] for r in known}))
        support[role] = counts
        budget()
    return support


def fitted_laws(training, support, audit, budget):
    typed,stock,old_novel,typed_info = spelling.fitted_laws(training,CAP,audit,budget)
    ids,pieces,fallback = grouped.fragment_inventory(training,grouped.ALPHABET)
    assert len(ids)<=96 and all(set(x)<=set(grouped.ALPHABET) for x in pieces)
    index = {u:i for i,u in enumerate(ids)}
    prefix = {c:[i for i,s in enumerate(pieces) if s.startswith(c)] for c in grouped.ALPHABET}
    roles,fit_meta = {},{}
    for role,types in typed_info["widths"].items():
        eligible = [r for r in training if r["role"]==role]
        sequences = [tuple(index[u] for u in r["units"]) for r in eligible]
        start,orders = grouped.transitions(sequences,pieces,audit)
        observed,edges = bridge.open_counts(sequences,len(ids),audit)
        smooth,strength = bridge.symmetric_prior(edges)
        pairs,amounts,counts = [],{},[]
        for label in LABELS:
            picked = [t for t,r in zip(sequences,eligible,strict=True) if r["label"]==label]
            opened,adjacent = bridge.open_counts(picked,len(ids),audit)
            completed,amount = bridge.balanced_completion(opened,audit)
            pseudo = 20*max(1,int(np.count_nonzero(adjacent)))
            p = (completed+pseudo*smooth).sum(axis=2)
            p /= fsum(map(float,p.ravel()))
            pairs.append(p)
            counts.append(support[role][label]["groups"]+1)
            amounts[label] = dict(completion=amount,open=int(opened.sum()),prior_mass=pseudo)
            budget()
        weights = [c/sum(counts) for c in counts]
        starts,laws,local,pair,first,identity = mixture(pairs,weights,start,orders[1])
        raw = observed+strength*smooth
        symmetric = (raw+raw.transpose(2,1,0))*.5
        core_flow = projection.match_flow(symmetric,pair,audit,budget)
        skew = prior.induced_skew_error(core_flow)
        assert skew < 1e-10
        _,core_cert = common.certified_law(core_flow,symmetric,pair,orders[1],False)
        core = continue_law(orders[1],first,core_flow/core_flow.sum(axis=2)[:,:,None])
        pair_only = continue_law(orders[1],first,first[None,:,:])
        paired = (np.stack((local,core)),np.stack((pair_only,pair_only)))
        static = tuple(np.stack((p,p)) for p in laws)
        persistent_width = sum(grouped.output_width(s,t,pieces,CAP,audit)
                               for s,t in zip(starts,laws,strict=True))
        widths = (persistent_width, *(grouped.output_width(start,t,pieces,CAP,audit)
                                      for t in (local,core,pair_only)))
        delta_short = float(np.max(np.abs(widths[0][:4]-widths[1][:4])))
        assert delta_short < 1e-12
        roles[role] = (start,starts,static,paired,widths)
        fit_meta[role] = dict(weights=weights,cohorts=amounts,common_pair=pair.tolist(),
            short_path=identity,short_width=delta_short,core=core_cert,induced_skew=skew,
            common_width=types[2],group_widths=[v.tolist() for v in widths])
        budget()

    @lru_cache(maxsize=18000)
    def raw_bits(word,role):
        start,starts,static,paired,widths = roles[role]
        p0 = fsum(grouped.surface(word,s,t,pieces,prefix,audit)[0][0]
                   for s,t in zip(starts,static,strict=True))
        p1,p2 = grouped.surface(word,start,paired[0],pieces,prefix,audit)[0]
        p3 = grouped.surface(word,start,paired[1],pieces,prefix,audit)[0][0]
        n = len(word)
        log_width = log2(typed_info["widths"][role][2][n])
        logs = tuple(log_width+log2(p/w[n]) for p,w in zip((p0,p1,p2,p3),widths,strict=True))
        _,typed2,clock = typed(word,role)
        assert all(t<=log_width+1e-9 for t in (*logs,typed2,clock))
        return (*logs,typed2,clock)

    stock_by_width = defaultdict(list)
    for word in sorted(stock):
        stock_by_width[len(word)].append(word)
    category_masses,common_novel = {},{}
    for role in roles:
        widths = typed_info["widths"][role][2]
        masses = [(0.,)*len(MODELS)]
        for n in range(1,CAP+1):
            values = [raw_bits(w,role) for w in stock_by_width[n]]
            if audit:
                seen = [fsum(exp2(s[i]) for s in values)/widths[n] for i in range(len(MODELS))]
            else:
                seen = [fsum(exp2(s[i]-log2(widths[n])) for s in values) for i in range(len(MODELS))]
            masses.append(category.category_fractions(seen,len(grouped.ALPHABET)**n,len(values)))
        novel = 1.-fsum(p[-1]*w for p,w in zip(masses,widths,strict=True))
        assert 0.<novel<1. and abs(novel-old_novel[role][2])<1e-10
        category_masses[role] = masses
        common_novel[role] = novel
        budget()

    @lru_cache(maxsize=18000)
    def predict(word,role):
        raw = raw_bits(word,role)
        unfamiliar = word not in stock
        n = len(word)
        odds,allocation = prior.previous.parent.equalize(raw,category_masses[role][n],unfamiliar,
            log2(typed_info["widths"][role][2][n]))
        if n<=3:
            assert abs(odds[0]-odds[1]) < 1e-9
        return odds,unfamiliar,raw[0]-raw[1],-allocation

    return predict,common_novel,dict(roles=fit_meta,common_novel=common_novel,
        category_masses=category_masses,stock_sizes={str(n):len(stock_by_width[n]) for n in range(1,CAP+1)},
        stock_sha256=sha256(encode(sorted(stock))).hexdigest(),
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
    assert all(abs(v["raw"]-v["sums"]["PERSISTENT_OVER_LOCAL"]-v["allocation"])<1e-8 for v in panels.values())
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
    main=[t["PERSISTENT_OVER_LOCAL"]["status"] for t in tests]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if all(t["PERSISTENT_OVER_LOCAL"]["status"]==t["PERSISTENT_OVER_CAL_CLOCK"]["status"]=="POSITIVE"
           for t in tests):
        return "PERSISTENCE_BEYOND_COMMON_TRIPLES"
    if all(t["PERSISTENT_OVER_LOCAL"]["status"] in ("EQUIVALENT","NEGATIVE") and
           t["LOCAL_OVER_CAL_CLOCK"]["status"]=="POSITIVE" for t in tests):
        return "LOCAL_TRIPLES_SUFFICIENT_FOR_TESTED_MIXTURE"
    return "OPEN_OR_MIXED"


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
            score,novel,params = fitted_laws(train,support[str(fold)],audit,budget)
            fits[str(fold)] = dict(train=sorted(other),held=held,train_words=len(train),model=params)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g] = group_record(groups[g],score,novel,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert book.keys()==groups.keys()
        panels = {k:assess(book,k,2153000+1000*vi+100*j,audit) for j,k in enumerate(PANELS)}
        checks = repeat_checks(book,2153500+1000*vi,audit)
        novelty = memory.infer({g:r["novelty"]/r["panels"]["FULL"]["n"] for g,r in book.items()},
                              2153600+1000*vi,audit,.05)
        views[v] = dict(**info,ledger=book,panels=panels,fits=fits,repeat=checks,novelty=novelty)
    outcome = verdict(views) if supported else "UNASSESSABLE_FITTING_COHORTS"
    return dict(outcome=outcome,views=views,models=MODELS,source_policy_counts=policy,protected_access=False)


def qualify():
    p = np.array(((.81,.09),(.09,.01)))
    q = np.array(((.01,.09),(.09,.81)))
    start = np.array((.5,.5))
    pooled = np.full((3,2,3),1./3.)
    starts,laws,local,pair,first,err = mixture((p,q),(.5,.5),start,pooled)
    assert max(err.values())<1e-14 and np.max(np.abs(pair-pair.T))==0.
    words = ("a","aa","aaa","aaaa","aab","abab","ab")
    pieces = ("a","b")
    prefixes = {"a":[0],"b":[1]}
    for audit in (False,True):
        for word in words:
            pers = fsum(grouped.surface(word,s,np.stack((law,law)),pieces,prefixes,audit)[0][0]
                        for s,law in zip(starts,laws,strict=True))
            ref = grouped.surface(word,start,np.stack((local,local)),pieces,prefixes,audit)[0][0]
            if len(word)<=3:
                assert abs(pers-ref)<1e-14
            else:
                assert abs(pers-ref)>1e-6
        raw = sum(grouped.output_width(s,t,pieces,5,audit) for s,t in zip(starts,laws,strict=True))
        conditioned = grouped.output_width(start,local,pieces,5,audit)
        assert np.max(np.abs(raw-conditioned))<1e-14  # Uniform stopping holds every width fixed.
    assert len(first)==len(start)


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
            for row,split,folds in prior.owned_records():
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
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
        assert all(len(v["fits"])==5 and v["recorded_groups"]["UNCLASSIFIED"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["planted exact three-fragment equality and four-fragment difference",
            "both full annotated invented paths with unchanged width and familiarity budgets"]))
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
