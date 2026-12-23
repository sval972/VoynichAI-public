"""Score full literal words under a latent edit family and matched marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import exp, fsum, log, log2, log1p
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.productive_q_words import StoppedUnits,START,EOS
from tools.E1112_word_oracle import OraclePrior
from tools.E1124_inputs import GLYPHS
from tools import E1371 as prior

base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1376"
REG = "data/metadata/E1376_registration.json"
METRICS = ("edit_redraw","exact_redraw","edit_exact")
LN2 = log(2)
ZERO = -float("inf")
ROLE = "TAIL"


def candidates(counts,targets,alphabet,audit):
    incoming = {w:{} for w in targets}
    for w in targets & counts.keys():
        incoming[w][w] = F(1,2)
    if audit:
        masks = defaultdict(list)
        for w in targets:
            for j in range(len(w)):
                masks[j,w[:j],w[j+1:]].append(w)
        for a in counts:
            p = F(1,2*len(a)*(len(alphabet)-1))
            for j in range(len(a)):
                for w in masks[j,a[:j],a[j+1:]]:
                    if w!=a:
                        assert a not in incoming[w]
                        incoming[w][a] = p
    else:
        for w in targets:
            p = F(1,2*len(w)*(len(alphabet)-1))
            for j,x in enumerate(w):
                for y in alphabet:
                    if x!=y:
                        a = w[:j]+y+w[j+1:]
                        if a in counts:
                            assert a not in incoming[w]
                            incoming[w][a] = p
    return incoming


def background(counts,targets,alphabet,audit):
    if audit:
        z,o,t = Counter(),defaultdict(Counter),defaultdict(Counter)
        for w,n in counts.items():
            stream = (START,START,*w,EOS)
            for x,y,g in zip(stream,stream[1:],stream[2:]):
                z[g] += n
                o[y][g] += n
                t[x,y][g] += n
        lm = dict(alphabet=alphabet,forbidden_first=None,total=z.total(),
                  c0=[dict(role=ROLE,counts=z)],
                  c1=[dict(role=ROLE,previous=y,counts=c) for y,c in o.items()],
                  c2=[dict(role=ROLE,context=k,counts=c) for k,c in t.items()])
        model = OraclePrior(dict(lm=lm,words=[]),"q")
        return {w:model.lm_probability(w,ROLE) for w in targets}
    model = StoppedUnits(((w,ROLE) for w,n in counts.items() for _ in range(n)),alphabet)
    return {w:model.probability(w,ROLE) for w in targets}


def log_fraction(x):
    return log(x.numerator)-log(x.denominator) if x else ZERO


def log_add(a,b):
    top = max(a,b)
    return top if top==ZERO else top+log1p(exp(min(a,b)-top))


def log_sum(values):
    xs = list(values)
    top = max(xs,default=ZERO)
    return top if top==ZERO else top+log(fsum(exp(x-top) for x in xs))


def prepare_fold(counts,targets,alphabet,audit):
    total = counts.total()
    pi = {a:F(n,total) for a,n in counts.items()}
    incoming = candidates(counts,targets,alphabet,audit)
    b = background(counts,targets,alphabet,audit)
    mu = {w:sum((pi[a]*p for a,p in inc.items()),F()) for w,inc in incoming.items()}
    assert 0<=sum(mu.values())<=1 and min(b.values())>0
    ratio,edit,exact = {},{},{}
    for w in targets:
        bg = 3*b[w]/4
        q = bg+mu[w]/4
        ratio[w] = log_fraction(bg/q)
        edit[w] = {a:log_fraction(p/(4*bg)) for a,p in incoming[w].items()}
        exact[w] = {w:log_fraction(1/(4*bg))} if mu[w] else {}
    return pi,mu,ratio,edit,exact


def incremental(words,prior_mass,base_ratio,boosts,audit):
    result = []
    if audit:
        active = set().union(*(boosts[w] for w in words))
        keys = sorted(active)
        rest = 1-sum((prior_mass[a] for a in keys),F())
        assert rest>=0
        posterior = [log_fraction(prior_mass[a]) for a in keys]+[log_fraction(rest)]
        for w in words:
            row = boosts[w]
            terms = [p+log_add(0.,row.get(a,ZERO)) for a,p in zip(keys,posterior)]+[posterior[-1]]
            norm = log_sum(terms)
            result.append((base_ratio[w]+norm)/LN2)
            posterior = [x-norm for x in terms]
    else:
        log_mass = 0.
        changed = {}
        for w in words:
            row = boosts[w]
            before = {a:changed.get(a,log_fraction(prior_mass[a])) for a in row}
            new_mass = log_add(log_mass,log_sum(before[a]+x for a,x in row.items()))
            result.append((base_ratio[w]+new_mass-log_mass)/LN2)
            for a,x in row.items():
                changed[a] = before[a]+log_add(0.,x)
            log_mass = new_mass
    return result


def summarize(groups,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    out = {}
    for k in METRICS:
        rows = [dict(group=g,glyphs=r["n"],gain_bits=fsum(r[k])) for g,r in sorted(groups.items()) if r["n"]]
        out[k] = sampler(rows,seed)["summary"]
        out[k]["negative_groups"] = sum(r["gain_bits"] < -1e-9*r["glyphs"] for r in rows)
    return out


def prepare(frame,split,folds,v):
    ids = [prior.old.u.admit(r,split) for r in frame]
    assert len(ids)==len({r["source_index"] for r in ids})==len({r["locus"] for r in ids})
    assert (len(ids),len({r["group"] for r in ids}))==((682,43) if v=="ZL_EVA" else (1575,45))
    assert all(r["fold"]==folds[r["group"]] for r in ids)
    records = [(r,prior.old.u.words(r["line"])[1:]) for r in frame]
    assert all(set(w)<=set(GLYPHS) for _,tail in records for w in tail)
    folds_to_score = {}
    n,gs = 0,set()
    for f in range(5):
        fit = Counter(w for r,tail in records if r["fold"]!=f for w in tail)
        target = [(r,tail) for r,tail in records if r["fold"]==f]
        assert target and {r["group"] for r,_ in target}.isdisjoint(
            r["group"] for r,_ in records if r["fold"]!=f)
        folds_to_score[f] = fit,target
        for r,tail in target:
            novel = sum(w not in fit for w in tail)
            n += novel
            if novel:
                gs.add(r["group"])
    support = dict(lines=len(ids),tokens=sum(len(t) for _,t in records),novel_tokens=n,
                   novel_groups=len(gs),passes=n>=800 and len(gs)>=25)
    return ids,folds_to_score,support


def score(folds,audit,seed,budget):
    strata = {s:defaultdict(lambda:dict(n=0,**{k:[] for k in METRICS})) for s in ("all","novel")}
    rows,counts_meta = [],{}
    for f,(counts,targets) in folds.items():
        target_types = {w for _,tail in targets for w in tail}
        pi,mu,ratio,edit,exact = prepare_fold(counts,target_types,GLYPHS,audit)
        counts_meta[str(f)] = dict(fitting_tokens=counts.total(),fitting_types=len(counts),
                                   target_types=len(target_types),target_types_reached=sum(bool(x) for x in mu.values()))
        for r,tail in targets:
            e = incremental(tail,pi,ratio,edit,audit)
            c = incremental(tail,mu,ratio,exact,audit)
            assert abs(e[0])<1e-10 and abs(c[0])<1e-10
            e[0]=c[0]=0.
            gains = {k:[] for k in METRICS}
            novel = [w not in counts for w in tail]
            for is_novel,x,y in zip(novel,e,c,strict=True):
                row = dict(zip(METRICS,(x,y,x-y),strict=True))
                for k,z in row.items():
                    gains[k].append(z)
                for s in ("all","novel") if is_novel else ("all",):
                    group = strata[s][r["group"]]
                    group["n"] += 1
                    for k,z in row.items():
                        group[k].append(z)
            rows.append(dict(source_index=r["source_index"],group=r["group"],fold=f,novel=novel,scores=gains))
        budget()
    summaries = {s:summarize(groups,audit,seed) for s,groups in strata.items()}
    return dict(rows=rows,fits=counts_meta),summaries


def run(read,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    data = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,folds,v) for v in VIEWS}
    views = {v:dict(identities=ids,support=s) for v,(ids,_,s) in data.items()}
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(x["support"]["passes"] for x in views.values()):
        return result
    summaries = {}
    for i,(v,(_,fits,_)) in enumerate(data.items()):
        record,summaries[v] = score(fits,audit,1376000+i,budget)
        views[v].update(record)
    vals = [r[k] for s in summaries.values() for r in s.values() for k in ("edit_redraw","edit_exact")]
    result.update(outcome="EDIT_TRANSPORTS" if all(r["mean"]>.01 and r["low"]>0 for r in vals)
                  else "UNRESOLVED",summaries=summaries)
    return result


def selfcheck(audit):
    counts = Counter({"at":3,"ab":2,"ba":1})
    alphabet = ("a","b","t")
    targets = {"".join(x) for x in product(alphabet,repeat=2)} | {"t"}
    pi,mu,ratio,edit,exact = prepare_fold(counts,targets,alphabet,audit)
    inc = candidates(counts,targets,alphabet,audit)
    b = background(counts,targets,alphabet,audit)
    assert sum(mu.values())==1 and mu["bt"]>0 and "bt" not in counts and mu["t"]==0
    for a in counts:
        assert sum((r.get(a,0) for r in inc.values()),F())==1
    for w in targets:
        assert abs(incremental([w],pi,ratio,edit,audit)[0])<1e-12
        assert abs(incremental([w],mu,ratio,exact,audit)[0])<1e-12
    word_list = ["at","bt","t","ab"]
    for prior_mass,boosts,same in ((pi,edit,False),(mu,exact,True)):
        prev = F(1)
        scores = incremental(word_list,prior_mass,ratio,boosts,audit)
        for j,w in enumerate(word_list,1):
            literal = F()
            for a,p in prior_mass.items():
                q = p
                for t in word_list[:j]:
                    mass = int(a==t) if same else inc[t].get(a,0)
                    q *= 3*b[t]/4+F(mass,4)
                literal += q
            expected = log2(literal/prev/(3*b[w]/4+mu[w]/4))
            assert abs(scores[j-1]-expected)<1e-12
            prev = literal


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==prior.prior.sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: normalized edit and literal prefix fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<90
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"literal shared-family scores")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support={v:r["support"] for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
