"""Separate exact-length inventory and adjacency contributions to repeats."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1209 as inventory, E1334 as prior

base, archive, frames = prior.base, prior.archive, prior.frames
cross, role, original = prior.cross, prior.role, prior.original
VIEWS = prior.VIEWS
REG = 'data/metadata/E1335_registration.json'
OUT = 'results/E1335'
CLOSURE = 'data/metadata/E1334_exposure_and_closure.json'
CHOICE = prior.prior.CHOICE
REFERENCES = ('length','length_endpoint')


def archive_path(phase):
    return f'results/E1334/{phase}.json.gz'


def reference(words, edges, audit):
    cells = [(len(w),w[0],w[-1]) if edges else len(w) for w in words]
    bins = defaultdict(list)
    for key,word in zip(cells,words,strict=True):
        bins[key].append(word)
    p = {key:inventory.equality(group,audit) for key,group in bins.items()}
    pairs = [p[a] if a==b else Fraction(0) for a,b in zip(cells,cells[1:])]
    return sum(pairs,Fraction(0)),sum(0<x<1 for x in pairs)


def group_counts(records, audit):
    rows = []
    for r in records:
        words = r['line'].split(' ')[1:]
        rows.append([reference(words,edges,audit) for edges in (False,True)])
    return {name:dict(expected=str(sum((x[i][0] for x in rows),Fraction(0))),
                      mutable=sum(x[i][1] for x in rows))
            for i,name in enumerate(REFERENCES)}


def evaluate(records, baseline, audit, budget):
    groups = defaultdict(list)
    for r in records:
        groups[r['group']].append(r)
    old = {r['group']:r for r in baseline['groups']}
    assert len(old)==len(baseline['groups']) and set(old)==set(groups)
    out = []
    for name,rows in sorted(groups.items()):
        budget()
        support = prior.pair_support(rows)
        assert support==old[name]['support']
        conditions = group_counts(rows,audit)
        original_choice = old[name]['expected'][CHOICE]
        residuals = {k:str(support['observed']-Fraction(x['expected'])) for k,x in conditions.items()}
        difference = float(Fraction(conditions['length']['expected']))-original_choice
        assert abs(difference+float(Fraction(residuals['length']))-old[name]['residuals'][CHOICE])<1e-9
        out.append(dict(group=name,support=support,references=conditions,residuals=residuals,
                        baseline=original_choice,inventory_minus_choice=difference))
    return out


def summarize(groups, seed, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summary,draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    nums = {name:[float(Fraction(r['residuals'][name])) for r in groups] for name in REFERENCES}
    nums['inventory_minus_choice'] = [r['inventory_minus_choice'] for r in groups]
    denoms = [r['support']['lines'] for r in groups]
    for key,values in nums.items():
        rates = [x/d for x,d in zip(values,denoms,strict=True)]
        ds = ([fsum(rates[i] for i in draw)/n for draw in indices] if audit
              else np.array(rates)[indices].mean(axis=1).tolist())
        summary[key] = dict(mean=fsum(rates)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                            pooled_count=fsum(values),negative_groups=sum(x<0 for x in values))
        draws[key] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summaries,support):
    if not all(s['length']['passes'] for s in support.values()):
        return 'UNASSESSABLE_ORDER_SUPPORT'
    residuals = [s['length'] for s in summaries.values()]
    lift = [s['inventory_minus_choice'] for s in summaries.values()]
    if all(r['mean']>.01 and r['low']>0 for r in residuals):
        return 'ADJACENCY_EXCESS_AT_FIXED_INVENTORY'
    if all(r['mean']<-.01 and r['high']<0 for r in residuals):
        return 'ADJACENCY_DEFICIT_AT_FIXED_INVENTORY'
    if all(r['low']>=-.01 and r['high']<=.01 for r in residuals) and all(
            r['mean']>.01 and r['low']>0 for r in lift):
        return 'INVENTORY_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit,read,phase,split,folds,budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v,lines in observations.items():
        admitted = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (admitted['lines'],admitted['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    baseline = read(archive_path(phase))
    assert baseline['outcome']=='CHOICE_UNDERPREDICTS_REPEATS_GIVEN_LENGTHS'
    summaries,support,views = {},{},{}
    for i,v in enumerate(VIEWS):
        rows = [p[i] for p in pairs]
        assert prior.pair_support(rows)==baseline['support'][v]
        groups = evaluate(rows,baseline['views'][v],audit,budget)
        tallies = {}
        for k in REFERENCES:
            mutable = [r['references'][k]['mutable'] for r in groups]
            n,g = sum(mutable),sum(x>0 for x in mutable)
            exact = sum((Fraction(r['references'][k]['expected']) for r in groups),Fraction(0))
            tallies[k] = dict(mutable=n,groups=g,passes=n>=20 and g>=8,
                              expected=str(exact),expected_count=float(exact))
        support[v] = dict(baseline['support'][v],**tallies)
        draws = summarize(groups,1335000+i,audit)
        views[v] = dict(groups=groups,draws=draws)
        summaries[v] = draws['summary']
    return dict(outcome=decide(summaries,support),support=support,summaries=summaries,
                views=views,identities=matching['shared'])


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])==set(role.FRAME.values())
    assert all(frames.SOURCES[p]==digest for p,digest in reg['sources'].items())
    closure = base.load(CLOSURE)
    assert closure['auditor']['status']=='AUDIT_PASS'
    assert reg['archives'][phase]==closure[phase]['outputs']
    assert set(reg['archives'][phase])=={archive_path(phase)}
    sources=reg['sources'] | reg['archives'][phase]
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: three exact derived TRAIN inputs bound')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    deadline = start+180
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()<deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = Path(path).parent.name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path,digest=sources[path]))
        consumed.append(path)
        return json.loads(archive.read_once(path,sources[path]))

    try:
        saved = None
        if audit:
            producer = f'{OUT}/producer.json.gz'
            receipt = base.load(f'{OUT}/producer_complete.json')
            assert receipt['status']=='COMPLETE'
            saved = json.loads(archive.read_once(producer,receipt['outputs'][producer]))
        split = base.load(original.scope.SPLIT)
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit,read,phase,split,folds,budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'length-fixed inventory recurrence')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=16*1024**2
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
