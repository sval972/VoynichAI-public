"""Compute complete conditional word-count laws at exact glyph lengths."""

from collections import defaultdict
import json
from math import exp, fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.latent_line_budgets import CountMarginals,budget_log
from tools.E1128_count_oracle import CountOracle,prior_log
from tools import E1354 as prior

base, archive = prior.base,prior.archive
VIEWS = prior.VIEWS
REG = "data/metadata/E1358_registration.json"
OUT = "results/E1358"
CONT_MANIFEST = "results/E1124/manifest.json"
BUDGET_FREEZE = "results/E1128/production_output_freeze.json"
FRAMES = {v:f"results/E1165/v1/{v}/frame.json.gz" for v in VIEWS}


def model(v,f):
    return f"results/E1124/v1/{v}/model_fold{f}.json.gz"


def fit(v,f):
    return f"results/E1128/v1/{v}/fit_fold{f}.json"


def joint(first,glyph,space,end,jump,n,audit,budget):
    """Row N, column K−1, for all complete lines."""
    g = len(first)
    mass = np.zeros((n+1,n))
    state = np.zeros((n,g+2,g))
    if audit:
        state[0] = end
    else:
        state[0,0] = first
    for length in range(1,n+1):
        budget()
        current = state[:length]
        if audit:
            mass[length,:length] = current[:,0]@first
        else:
            mass[length,:length] = np.sum(current*end[None,:,:],axis=(1,2))
        if length==n:
            break
        new = np.zeros_like(state)
        if audit:
            new[:length] = np.einsum("abu,kbu->kab",glyph,current[:,2:])
            new[1:length+1] += space[None,:,:]*(current[:,1]@jump.T)[:,None,:]
        else:
            new[:length,2:] = np.einsum("kab,abu->kbu",current,glyph)
            new[1:length+1,1] = np.sum(current*space[None,:,:],axis=1)@jump
        state = new
    assert np.isfinite(mass).all() and (mass>=0).all() and mass.sum()<=1+1e-10
    return mass


def normalize(masses,word_log,word_fit,audit):
    assert masses and min(masses)>0
    cont = [p/fsum(masses) for p in masses]
    budget = prior_log if audit else budget_log
    weighted = [p*exp(budget(word_fit,k)-word_log[k]) for k,p in enumerate(masses,3)]
    word = [p/fsum(weighted) for p in weighted]
    assert all(abs(fsum(p)-1)<1e-12 and min(p)>0 for p in (cont,word))
    return dict(CONTINUOUS=cont,WORD=word)


def project(snapshot,word_fit,max_length,audit,budget):
    engine = CountOracle(snapshot).absorb() if audit else CountMarginals(snapshot)
    jump = engine.post if audit else engine.jump
    all_mass = joint(engine.first,engine.glyph,engine.space,engine.end,jump,max_length,audit,budget)
    old_glyph = engine.glyph_logs(max_length)
    word_log = engine.word_logs(max_length)
    result = {}
    for n in range(3,max_length+1):
        values = all_mass[n,2:n].tolist()
        expected = exp(old_glyph[n])
        assert abs(fsum(values)/expected-1)<1e-10
        result[n] = normalize(values,word_log,word_fit,audit)
    return result


def evaluate(target,curves,groups):
    records = []
    for row in target:
        n,k = row["glyphs"],row["K"]
        p = curves[n]
        mean = {m:fsum(i*x for i,x in enumerate(a,3)) for m,a in p.items()}
        log_gain = log2(p["WORD"][k-3]/p["CONTINUOUS"][k-3])
        vals = dict(score=log_gain,cont_residual=k-mean["CONTINUOUS"],word_residual=k-mean["WORD"])
        groups[row["group"]].append(vals)
        records.append(dict(source_index=row["source_index"],group=row["group"],N=n,K=k,mean=mean,**vals))
    return records


def verdict(summaries):
    score = [x["score"] for x in summaries.values()]
    if all(x["mean"]>.02 and x["low"]>0 for x in score):
        return "WORD_BUDGET_CONDITIONAL_ADVANTAGE"
    if all(x["mean"]<-.02 and x["high"]<0 for x in score):
        return "CONTINUOUS_CONDITIONAL_ADVANTAGE"
    return "UNRESOLVED"


def calibration(summaries,k):
    s = [x[k] for x in summaries.values()]
    if all(x["mean"]<-.10 and x["high"]<0 for x in s):
        return "OVERPRODUCES_WORDS_AT_LENGTH"
    if all(x["low"]>=-.10 and x["high"]<=.10 for x in s):
        return "WITHIN_ZERO_MARGIN"
    return "UNRESOLVED"


def run(audit,read,budget):
    split = base.load("data/metadata/folio_split.json")
    views,summaries = {},{}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for i,v in enumerate(VIEWS):
        frame = read(FRAMES[v])
        ids = [prior.old.u.admit(r,split) for r in frame]
        assert len(ids)==len({r["source_index"] for r in ids})==(682 if i==0 else 1575)
        groups = defaultdict(list)
        records,curves = [],{}
        for f in range(5):
            budget()
            cp,fp = read(model(v,f)),read(fit(v,f))
            training = [r for r in frame if r["fold"]!=f]
            target = [r for r in frame if r["fold"]==f]
            assert set(r["group"] for r in training).isdisjoint(r["group"] for r in target)
            assert cp["fit_source_indices"]==fp["fit_source_indices"]==sorted(r["source_index"] for r in training)
            assert cp["evaluation_source_indices"]==fp["evaluation_source_indices"]==sorted(r["source_index"] for r in target)
            assert fp["fold"]==f and fp["fit_groups"]==sorted({r["group"] for r in training})
            n = max(r["glyphs"] for r in target)
            assert n<=256
            result = project(cp["model"]["lm"],fp["WORD"],n,audit,budget)
            curves[str(f)] = {str(k):v for k,v in result.items()}
            records.extend(evaluate(target,result,groups))
        assert len(records)==len(frame)
        draws = {k:sampler([dict(group=g,glyphs=len(rs),gain_bits=fsum(r[k] for r in rs))
                            for g,rs in sorted(groups.items())],1358000+i)
                 for k in ("score","cont_residual","word_residual")}
        summaries[v] = {k:x["summary"] for k,x in draws.items()}
        views[v] = dict(rows=records,curves=curves,draws=draws,groups=len(groups))
    return dict(outcome=verdict(summaries),summaries=summaries,views=views,
                calibration={m:calibration(summaries,k) for m,k in
                             (("CONTINUOUS","cont_residual"),("WORD","word_residual"))})


def sources():
    model_hashes = base.load(CONT_MANIFEST)["bindings"]
    fit_hashes = base.load(BUDGET_FREEZE)["bindings"]
    frames = base.load(prior.REG)["sources"]
    return ({p:frames[p] for p in FRAMES.values()} |
            {model(v,f):model_hashes[model(v,f)] for v in VIEWS for f in range(5)} |
            {fit(v,f):fit_hashes[fit(v,f)] for v in VIEWS for f in range(5)})


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==sources() and len(allowed)==22
    assert reg["passes_per_file"]==dict(producer=1,auditor=1)
    for p,h in reg["bindings"].items():
        assert p not in allowed and base.sha(p)==h
    if preflight:
        print(f"{phase}: two TRAIN frames and 20 frozen model and budget packets bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed,one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [],{}
    def budget():
        assert time.monotonic()-start<300
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                if p.endswith(".gz"):
                    blob = archive.read_once(p,allowed[p])
                else:
                    from hashlib import sha256
                    blob = (ROOT/p).read_bytes()
                    assert len(blob)<=1024**2 and sha256(blob).hexdigest()==allowed[p]
                return json.loads(blob)
            result = run(audit,read,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"conditional word-budget scores")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],calibration=result["calibration"],
                       outputs=outputs,sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
