"""Measure adjacent-repeat calibration in matched native and historical opportunities."""

from collections import defaultdict
import io
import json
from math import exp, fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1338 as prior

base, archive, frames = prior.base, prior.archive, prior.frames
cross, role, original = prior.cross, prior.role, prior.original
historical, reuse = prior.historical, prior.reuse
ALIGNMENT,RUNS,VIEWS = prior.ALIGNMENT,prior.RUNS,prior.VIEWS
REG = 'data/metadata/E1339_registration.json'
OUT = 'results/E1339'


def select(rows,audit,budget):
    models = prior.train(rows,audit)
    cells = defaultdict(list)
    pairs,repeat = 0,0
    for r in rows:
        budget()
        for a,b in zip(r['words'],r['words'][1:]):
            pairs += 1
            repeat += a==b
            if len(a)!=len(b):
                continue
            table = models[r['fold']]
            probability = exp(prior.word_log(a,a[-1],table,audit))
            key = prior.cell_key(len(a),1,probability,lambda:prior.exact_mass([a],a[-1],table))
            cells[key].append((r['group'],int(a==b),probability))
    total = sum(map(len,cells.values()))
    expected = fsum(r[2] for cell in cells.values() for r in cell)
    assert sum(r[1] for cell in cells.values() for r in cell)==repeat
    return cells,dict(pairs=pairs,equal_length=total,observed=repeat,expected=expected)


def aggregate(cells,keys):
    groups = defaultdict(lambda: [[],[],[]])
    for k in keys:
        cell = cells[k]
        weight = 1/len(cell)
        for g,observed,expected in cell:
            groups[g][0].append(weight*observed)
            groups[g][1].append(weight*expected)
            groups[g][2].append(weight)
    result = {g:dict(observed=fsum(obs),expected=fsum(exp),weight=fsum(w),targets=len(w))
              for g,(obs,exp,w) in sorted(groups.items())}
    assert abs(fsum(r['weight'] for r in result.values())-len(keys))<1e-9
    return result


def paired(two,seed,audit):
    names = sorted(set.union(*(set(g) for g in two.values())))
    n = len(names)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summaries,draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    zero = dict(observed=0.,expected=0.,weight=0.)
    for v,groups in two.items():
        rows = [groups.get(g,zero) for g in names]
        obs = [r['observed'] for r in rows]
        expected = [r['expected'] for r in rows]
        weights = [r['weight'] for r in rows]
        residual = [a-b for a,b in zip(obs,expected,strict=True)]
        if audit:
            ds = [fsum(residual[i] for i in row)/fsum(weights[i] for i in row) for row in indices]
        else:
            ds = (np.array(residual)[indices].sum(axis=1)/np.array(weights)[indices].sum(axis=1)).tolist()
        total = fsum(weights)
        summaries[v] = dict(mean=fsum(residual)/total,observed=fsum(obs)/total,expected=fsum(expected)/total,
                            low=float(q(ds,.025)),high=float(q(ds,.975)),negative_groups=sum(x<0 for x in residual))
        draws[v] = ds
    return dict(summaries=summaries,draws=draws,groups=names,indices=indices)


def decide(summary):
    if not summary:
        return 'UNASSESSABLE_REPEAT_OVERLAP'
    native = [summary[v] for v in reuse.VIEWS]
    known = [summary[v] for v in historical.FORMS]
    if all(r['mean']>.01 and r['low']>0 for r in native):
        if all(r['mean']>.01 and r['low']>0 for r in known):
            return 'REPEAT_SHORTFALL_PRESENT_IN_KNOWN_WRITING'
        if all(r['low']>=-.01 and r['high']<=.01 for r in known):
            return 'HISTORICAL_SHORTFALL_WITHIN_ZERO_MARGIN'
    return 'UNRESOLVED'


def run(audit,read,split,folds,budget):
    observations = {v:json.loads(read(role.FRAME[v])) for v in reuse.VIEWS}
    for v,lines in observations.items():
        s = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (s['lines'],s['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in reuse.VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    hrows,history = historical.paired_runs(io.BytesIO(read(ALIGNMENT)),io.BytesIO(read(RUNS)),audit,budget,True)
    rows = {v:[dict(group=p[i]['group'],fold=p[i]['fold'],words=p[i]['line'].split(' ')[1:])
               for p in pairs] for i,v in enumerate(reuse.VIEWS)}
    eligible = [r for r in hrows if all(len(w)<=65 for form in historical.FORMS for w in r['forms'][form])]
    rows.update({v:[dict(group=r['group'],fold=r['fold'],words=r['forms'][v][1:]) for r in eligible]
                 for v in historical.FORMS})
    cells,counts = {},{}
    for v,records in rows.items():
        cells[v],counts[v] = select(records,audit,budget)
    assert [(counts[v]['pairs'],counts[v]['equal_length'],counts[v]['observed']) for v in reuse.VIEWS]==[
        (4289,877,49),(4344,903,48)]
    keys,support = prior.common_support(cells)
    for v,s in support.items():
        s.update(unmatched=s['eligible']-s['targets'],**counts[v])
    summaries = {}
    views = {}
    comparison = None
    if all(x['passes'] for x in support.values()):
        views = {v:aggregate(cells[v],keys) for v in VIEWS}
        native,known = [paired({v:views[v] for v in forms},1339000+i,audit)
                        for i,forms in enumerate((reuse.VIEWS,historical.FORMS))]
        summaries = native['summaries'] | known['summaries']
        nd,hd = [list(zip(*x['draws'].values(),strict=True)) for x in (native,known)]
        ds = [(fsum(a)-fsum(b))/2 for a,b in zip(nd,hd,strict=True)]
        q = original.train.prior.oracle.quantile if audit else np.quantile
        mean = (fsum(r['mean'] for r in native['summaries'].values())-
                fsum(r['mean'] for r in known['summaries'].values()))/2
        comparison = dict(mean=mean,low=float(q(ds,.025)),high=float(q(ds,.975)),draws=ds,
                          native=native,known=known)
    table = [dict(length=k[0],mass_bin=k[2],counts={v:len(c[k]) for v,c in cells.items()}) for k in keys]
    return dict(outcome=decide(summaries),summaries=summaries,support=support,views=views,
                cells=table,comparison=comparison,history=dict(statuses=history['statuses'],
                original_pages=history['original_pages'],original_runs=len(hrows),admitted_runs=len(eligible)))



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
            base.near(result,saved,'historical adjacent repeat calibration')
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
