"""Compare repeat concentration on matched native and historical sequences."""

from collections import Counter, defaultdict
from fractions import Fraction
import io
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1339 as previous
from tools.E1347 import match_probability

base, prior = previous.base, previous.prior
archive, frames = previous.archive, previous.frames
cross, role, original = previous.cross, previous.role, previous.original
historical, reuse = previous.historical, previous.reuse
ALIGNMENT, RUNS, VIEWS = previous.ALIGNMENT, previous.RUNS, previous.VIEWS
REG = "data/metadata/E1350_registration.json"
OUT = "results/E1350"
EDGES = (Fraction(1,100), Fraction(1,20), Fraction(3,20))


def select(rows, audit, budget):
    pools = defaultdict(Counter)
    for r in rows:
        for w in r["words"]:
            pools[r["group"],len(w)][w] += 1
    probabilities = {k:match_probability(c,audit) for k,c in pools.items()}
    cells = defaultdict(list)
    all_pairs = 0
    for r in rows:
        budget()
        words = r["words"]
        all_pairs += comb(len(words),2)
        size = (len(words)>=4)+(len(words)>=7)
        lengths = defaultdict(Counter)
        for w in words:
            lengths[len(w)][w] += 1
        for length,c in lengths.items():
            n = c.total()
            if n<2:
                continue
            g = r["group"]
            p = probabilities[g,length]
            total = comb(n,2)
            seen = (sum(comb(k,2) for k in c.values()) if audit
                    else (sum(k*k for k in c.values())-n)//2)
            assert 0<=seen<=total
            key = length,size,sum(p>=e for e in EDGES)
            cells[key].append((g,total,seen,p))
    return cells,all_pairs


def total(rows):
    return sum(x[1] for x in rows)


def support(cells, all_pairs):
    keys = sorted(k for k in set.intersection(*(set(c) for c in cells.values()))
                  if all(total(c[k])>=5 for c in cells.values()))
    readiness = {}
    for v,c in cells.items():
        matched = sum(total(c[k]) for k in keys)
        groups = len({g for k in keys for g,*_ in c[k]})
        eligible = sum(total(x) for x in c.values())
        readiness[v] = dict(all_pairs=all_pairs[v],same_length=eligible,matched=matched,
                            unmatched=eligible-matched,groups=groups,
                            observed_equal=sum(x[2] for rows in c.values() for x in rows),
                            passes=len(keys)>=5 and matched>=150 and groups>=15)
    return keys,readiness


def aggregate(cells, keys):
    groups = defaultdict(lambda:[Fraction(),Fraction(),Fraction(),0])
    for k in keys:
        n = total(cells[k])
        for g,trials,seen,p in cells[k]:
            a = groups[g]
            a[0] += Fraction(seen,n)
            a[1] += trials*p/n
            a[2] += Fraction(trials,n)
            a[3] += trials
    assert sum(x[2] for x in groups.values())==len(keys)
    return {g:dict(observed=float(x),expected=float(y),weight=float(w),targets=n)
            for g,(x,y,w,n) in sorted(groups.items())}


def decide(summary):
    if not summary:
        return "UNASSESSABLE_CONCENTRATION_OVERLAP"
    def positive(s):
        return s["mean"]>.005 and s["low"]>0
    if not all(positive(summary[v]) for v in reuse.VIEWS):
        return "NATIVE_CONCENTRATION_GATE_MISSED"
    if all(positive(summary[v]) for v in historical.FORMS):
        return "EXCESS_CONCENTRATION_IN_KNOWN_WRITING"
    if all(summary[v]["low"]>=-.005 and summary[v]["high"]<=.005 for v in historical.FORMS):
        return "HISTORICAL_CONCENTRATION_WITHIN_ZERO_MARGIN"
    return "UNRESOLVED"


def run(audit, read, split, folds, budget):
    observations = {v: json.loads(read(role.FRAME[v])) for v in reuse.VIEWS}
    for v,lines in observations.items():
        info = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (info["lines"],info["groups"])==role.EXPECTED[v][:2]
    pairs, matching = cross.match(*(observations[v] for v in reuse.VIEWS),audit)
    assert (len(pairs),matching["support"]["groups"])==(679,43)
    hrows,history = historical.paired_runs(io.BytesIO(read(ALIGNMENT)),io.BytesIO(read(RUNS)),audit,budget,True)
    rows = {v:[dict(group=p[i]["group"],words=p[i]["line"].split(" ")[1:])
               for p in pairs] for i,v in enumerate(reuse.VIEWS)}
    admitted = [r for r in hrows if all(len(w)<=65 for form in historical.FORMS for w in r["forms"][form])]
    rows.update({v:[dict(group=r["group"],words=r["forms"][v][1:]) for r in admitted]
                 for v in historical.FORMS})
    cells, counts = {},{}
    for v,r in rows.items():
        cells[v],counts[v] = select(r,audit,budget)
    keys, readiness = support(cells,counts)
    summaries, views, comparison = {},{},None
    if all(x["passes"] for x in readiness.values()):
        views = {v:aggregate(cells[v],keys) for v in VIEWS}
        native,known = [previous.paired({v:views[v] for v in forms},1350000+i,audit)
                        for i,forms in enumerate((reuse.VIEWS,historical.FORMS))]
        summaries = native["summaries"] | known["summaries"]
        ds = [(a+b-c-d)/2 for a,b,c,d in zip(*[r["draws"][v] for r, forms in
              ((native,reuse.VIEWS),(known,historical.FORMS)) for v in forms],strict=True)]
        q = original.train.prior.oracle.quantile if audit else previous.np.quantile
        a,b,c,d = [summaries[v]["mean"] for v in VIEWS]
        comparison = dict(mean=(a+b-c-d)/2,low=float(q(ds,.025)),high=float(q(ds,.975)),draws=ds)
    return dict(outcome=decide(summaries),summaries=summaries,support=readiness,views=views,comparison=comparison,
                cells=[dict(length=k[0],size=k[1],probability_bin=k[2],counts={v:total(c[k]) for v,c in cells.items()})
                       for k in keys],history=dict(statuses=history["statuses"],original_pages=history["original_pages"],
                                                   original_runs=len(hrows),admitted_runs=len(admitted)))


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])=={*role.FRAME.values(),ALIGNMENT,RUNS}
    assert all(reg['sources'][p]==frames.SOURCES[p] for p in role.FRAME.values())
    assert all(reg['sources'][p]==h for p,h in historical.SOURCES.items())
    sources=reg['sources']
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: four exact native and historical derived inputs bound')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    deadline = start+300
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()<deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = 'alignment' if path==ALIGNMENT else 'runs' if path==RUNS else Path(path).parent.name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path,digest=sources[path]))
        consumed.append(path)
        return archive.read_once(path,sources[path],cap=192*1024**2)

    try:
        saved = None
        if audit:
            producer = f'{OUT}/producer.json.gz'
            receipt = base.load(f'{OUT}/producer_complete.json')
            assert receipt['status']=='COMPLETE'
            saved = json.loads(archive.read_once(producer,receipt['outputs'][producer]))
        split = base.load(original.scope.SPLIT)
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit,read,split,folds,budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'matched historical repeat concentration')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support=result['support'],
                       outputs=outputs, sources_consumed=consumed,
                       unused_passes_retired=sorted(set(sources)-set(consumed)), seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json',receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
