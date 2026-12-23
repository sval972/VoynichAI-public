"""Test a single boundary propensity shared per group or redrawn per line."""

from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum, log, log1p, exp
from pathlib import Path
from random import Random
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1354 as prior

base, archive = prior.base, prior.archive
VIEWS = prior.VIEWS
REG = "data/metadata/E1356_registration.json"
OUT = "results/E1356"
LETTERS = tuple(base.ALPHABET)
START, END, SPACE = "<START>", "<EOS>", " "
FRAMES = {v:f"results/E1165/v1/{v}/frame.json.gz" for v in VIEWS}
PROFILES = ("LOW","HIGH")
MODELS = ("GROUP","IID")


def counts(frame):
    table = Counter()
    for r in frame:
        seq = (START,*r["line"],END)
        table.update(zip(seq,seq[1:]))
    return table


def fit(counts, factor):
    rows = {}
    for x in (START,SPACE,*LETTERS):
        options = LETTERS if x in (START,SPACE) else (*LETTERS,SPACE,END)
        n = sum(2*counts[x,y]+1 for y in options)
        row = {y:(2*counts[x,y]+1)/n for y in options}
        if x in LETTERS:
            z = 1-row[END]+(factor-1)*row[SPACE]
            remaining = 1-row[END]
            for y in (*LETTERS,SPACE):
                row[y] *= remaining*(factor if y==SPACE else 1)/z
        assert abs(fsum(row.values())-1)<1e-12
        rows[x] = row
    return rows


def selection(rows,audit):
    m = np.array([[rows[a][b] for b in LETTERS] for a in LETTERS])
    s = np.array([rows[a][SPACE] for a in LETTERS])
    if audit:
        h = np.zeros(len(LETTERS))
        for _ in range(10000):
            new = s+m@h
            if max(abs(new-h))<1e-14:
                h = new
                break
            h = new
        else:
            raise ArithmeticError("next-space iteration cap")
    else:
        h = np.linalg.solve(np.eye(len(LETTERS))-m,s)
    assert max(abs(h-(s+m@h)))<1e-12 and 0<min(h)<=max(h)<1
    hits = [fsum(rows[a][g]*x for g,x in zip(LETTERS,h,strict=True)) for a in (START,SPACE)]
    result = hits[0]*hits[1]
    assert 0<result<1
    return result


def logmix(a,b):
    return max(a,b)+log1p(exp(-abs(a-b)))-log(2)


class Engine:
    def __init__(self,rows,audit):
        self.rows = rows
        self.normalizer = selection(rows,audit)
        self.cdf = {x:(tuple(p),tuple(map(float,np.cumsum(list(p.values()))[:-1]))) for x,p in rows.items()}
        self.logs = {(x,y):log(p) for x,row in rows.items() for y,p in row.items()}

    def score(self,line,audit):
        seq = (START,*line,END)
        events = zip(seq,seq[1:])
        value = fsum(self.logs[x,y] for x,y in events) if audit else sum(self.logs[e] for e in events)
        return value-log(self.normalizer)

    def generate(self,rng,audit):
        for rejected in range(500):
            previous = START
            text = []
            while True:
                symbols,edges = self.cdf[previous]
                u = rng.random()
                i = next((i for i,e in enumerate(edges) if u<e),len(edges)) if audit else bisect_right(edges,u)
                x = symbols[i]
                if x==END:
                    break
                if len(text)>=4096:
                    raise RuntimeError("line generation event cap")
                text.append(x)
                previous = x
            if text.count(SPACE)>=2:
                return "".join(text),rejected
        raise RuntimeError("line generation rejection cap")


def group_scores(frame,engines,audit):
    groups = defaultdict(list)
    for row in frame:
        e = engines[row["fold"]]
        p = {k:m.score(row["line"],audit) for k,m in e.items()}
        groups[row["group"]].append(p)
    result = {}
    for g,rs in sorted(groups.items()):
        group = logmix(*(fsum(r[m] for r in rs) for m in PROFILES))
        iid = fsum(logmix(*(r[m] for m in PROFILES)) for r in rs)
        pooled = fsum(r["BASE"] for r in rs)
        result[g] = dict(lines=len(rs),group_iid=(group-iid)/log(2),group_base=(group-pooled)/log(2))
    return result


def statistics(lines,audit,budget):
    c = prior.cohort([dict(group=g,words=line.split(SPACE)[1:]) for g,line in lines],audit,budget)
    groups = defaultdict(list)
    for g,line in lines:
        groups[g].append(1+line.count(SPACE))
    mean_words = fsum(fsum(x)/len(x) for x in groups.values())/len(groups)
    return dict(concentration=c["residual"],mean_words=mean_words)


def simulate(frame,engines,index,audit,budget,checkpoint,partial):
    groups = defaultdict(list)
    for r in frame:
        groups[r["group"]].append(r)
    results = {}
    for mi,mode in enumerate(MODELS):
        cohorts = []
        for j in range(39):
            rng = Random(1356010+1000*index+100*mi+j)
            lines, rejected = [],0
            digest = sha256()
            for g,rs in sorted(groups.items()):
                chosen = PROFILES[rng.randrange(2)] if mode=="GROUP" else None
                for r in rs:
                    partial.update(reading=VIEWS[index],model=mode,cohort=j,group=g,completed=len(lines),rejected=rejected)
                    profile = chosen if chosen is not None else PROFILES[rng.randrange(2)]
                    line,n = engines[r["fold"]][profile].generate(rng,audit)
                    lines.append((g,line))
                    rejected += n
                    digest.update(json.dumps([r["source_index"],line,n],separators=(",",":")).encode("ascii")+b"\n")
                budget()
            packet = dict(statistics(lines,audit,budget),rejected=rejected,sha256=digest.hexdigest(),lines=len(lines))
            cohorts.append(packet)
            checkpoint(VIEWS[index],mode,j,packet)
        results[mode] = cohorts
    return results


def run(audit,read,budget,checkpoint,partial):
    split = base.load("data/metadata/folio_split.json")
    views = {}
    for i,v in enumerate(VIEWS):
        frame = read(FRAMES[v])
        identities = [prior.old.u.admit(r,split) for r in frame]
        assert len({r["source_index"] for r in identities})==len(frame)==(682 if i==0 else 1575)
        groups = defaultdict(set)
        for r in identities:
            groups[r["group"]].add(r["fold"])
        assert len(groups)==(43 if i==0 else 45) and all(len(fs)==1 for fs in groups.values())
        engines = []
        for f in range(5):
            c = counts(r for r in frame if r["fold"]!=f)
            engines.append({k:Engine(fit(c,z),audit) for k,z in (("BASE",1),("LOW",.5),("HIGH",2))})
        scores = group_scores(frame,engines,audit)
        sampler = base.reference_bootstrap if audit else base.bootstrap
        contrasts = {k:sampler([dict(group=g,glyphs=r["lines"],gain_bits=r[k]) for g,r in scores.items()],1356000+i)
                     for k in ("group_iid","group_base")}
        obs = statistics([(r["group"],r["line"]) for r in frame],audit,budget)
        generated = simulate(frame,engines,i,audit,budget,checkpoint,partial)
        comparisons = {m:{k:prior.envelope(obs[k],[r[k] for r in generated[m]]) for k in obs} for m in MODELS}
        views[v] = dict(scores=scores,contrasts=contrasts,observed=obs,generated=generated,
                        comparisons=comparisons,identities=identities)
    score_pass = all(x["summary"]["mean"]>.02 and x["summary"]["low"]>0
                     for v in views.values() for x in v["contrasts"].values())
    generated_pass = {}
    for m in MODELS:
        generated_pass[m] = all(x["low"]<=x["observed"]<=x["high"] and
                                abs(x["observed"]-x["median"])<=margin
                                for v in views.values() for k,margin in (("concentration",1),("mean_words",.5))
                                for x in (v["comparisons"][m][k],))
    return dict(outcome="GROUP_SCORE_ADVANTAGE" if score_pass else "GROUP_SCORE_CRITERION_MISSED",
                generation_pass=generated_pass,views=views)


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    sources = reg["sources"]
    old = base.load(prior.REG)["sources"]
    assert sources=={p:old[p] for p in FRAMES.values()} and reg["passes_per_file"]==dict(producer=1,auditor=1)
    for p,h in reg["bindings"].items():
        assert p not in sources and base.sha(p)==h
    if preflight:
        print(f"{phase}: exact two TRAIN frames bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    consumed,outputs,partial = [],{},{}
    def budget():
        assert time.monotonic()-start<300
    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = Path(path).parent.name
        base.write(f"{OUT}/{phase}/{name}_source_started.json",dict(path=path,digest=sources[path]))
        consumed.append(path)
        return json.loads(archive.read_once(path,sources[path]))
    def checkpoint(v,m,j,packet):
        base.write(f"{OUT}/{phase}/{v}/{m}_{j:02}.json",packet)
    try:
        result = run(audit,read,budget,checkpoint,partial)
        assert set(consumed)==set(sources)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"boundary propensity")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert sum(p.stat().st_size for p in (ROOT/OUT/phase).rglob("*") if p.is_file())+(ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       generation_pass=result["generation_pass"],outputs=outputs,
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),partial=partial,outputs=outputs,sources_consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
