"""Cross the frozen onset/continuation models with two literal TRAIN observations."""

from collections import defaultdict
from itertools import groupby
from math import fsum, log
from pathlib import Path
import sys
import time
import json

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1325 as prior

base, archive, frames = prior.base, prior.archive, prior.frames
original, role, frozen = prior.original, prior.role, prior.frozen
VIEWS = base.VIEWS
REG = 'data/metadata/E1326_registration.json'
OUT = 'results/E1326'
MODELS = (prior.ONSET, prior.CONT)


def key(row):
    return row['page'], row['locus']


def match(left, right, audit):
    if audit:
        rows = sorted([(key(r),i,r) for i,view in enumerate((left,right)) for r in view],
                      key=lambda item:(item[0],item[1]))
        joined = {}
        for locus, records in groupby(rows, key=lambda item:item[0]):
            block = {}
            for _,i,r in records:
                assert i not in block
                block[i] = r
            joined[locus] = block.get(0),block.get(1)
    else:
        lookup = [{key(r):r for r in view} for view in (left,right)]
        assert len(lookup[0])==len(left) and len(lookup[1])==len(right)
        joined = {loc:tuple(table.get(loc) for table in lookup)
                  for loc in sorted(lookup[0].keys() | lookup[1].keys())}
    pairs, identities, unmatched = [], [], {v:[] for v in VIEWS}
    equal = dict(tail=0, count=0, lengths=0)
    for loc,(a,b) in joined.items():
        if a is None or b is None:
            i,r = (1,b) if a is None else (0,a)
            unmatched[VIEWS[i]].append({k:r[k] for k in ('source_index','page','locus','group','fold')})
            continue
        assert (a['group'],a['fold'])==(b['group'],b['fold'])
        tail = [r['line'].split(' ')[1:] for r in (a,b)]
        equal['tail'] += tail[0]==tail[1]
        equal['count'] += a['K']==b['K']
        equal['lengths'] += tuple(map(len,tail[0]))==tuple(map(len,tail[1]))
        pairs.append((a,b))
        identities.append(dict(page=loc[0], locus=loc[1], group=a['group'], fold=a['fold'],
                               source_indices=[a['source_index'],b['source_index']]))
    groups = {a['group'] for a,_ in pairs}
    assert len(pairs)+len(unmatched[VIEWS[0]])==len(left)
    assert len(pairs)+len(unmatched[VIEWS[1]])==len(right)
    support = dict(lines=len(pairs),groups=len(groups),agreement=equal,passes=len(pairs)>=100 and len(groups)>=10)
    return pairs,dict(shared=identities, unmatched=unmatched, support=support)


def project_and_score(row, engines, audit):
    projection = role.spelling.project(row['line'])
    assert projection['K']==row['K']
    scores = {}
    for m in MODELS:
        _, spell, length = original.previous.score_line(projection,engines[m],audit)
        scores[m] = spell,length
    return dict(group=row['group'],fold=row['fold'],glyphs=projection['observed_glyphs'],scores=scores)


def group_totals(rows, priors, audit):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r['group']].append(r)
    out = {}
    for group, records in sorted(grouped.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        values = {}
        for m in MODELS:
            full, length = (original.train.mixture([r['scores'][m][i] for r in records],priors[fold],audit)
                            for i in (0,1))
            assert full<=length+1e-8
            values[m] = full-length
        bits = (values[prior.CONT]-values[prior.ONSET])/log(2)
        out[group] = dict(fold=fold,lines=len(records),glyphs=sum(r['glyphs'] for r in records),
                          continuation_minus_onset_bits=bits)
    return out


def rate(group, denominator='lines'):
    return group['continuation_minus_onset_bits']/group[denominator]


def contrast(a,b,c,d):
    observed = (b-a,d-c)
    fitted = (c-a,d-b)
    obs_average = fsum(observed)/2
    fit_average = fsum(fitted)/2
    assert abs(d-a-obs_average-fit_average)<1e-10
    return dict(obs_given_zl=observed[0], obs_given_it=observed[1], fit_given_zl=fitted[0],
                fit_given_it=fitted[1], observed=obs_average, fitted=fit_average,
                interaction=observed[1]-observed[0], diagonal=d-a)


def summarize(groups, audit):
    count = len(groups)
    rng = np.random.Generator(np.random.PCG64(1326000))
    indices = rng.integers(0,count,size=(2000,count)).tolist()
    summary, draws = {}, {}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    for k in groups[0]['effects']:
        values = [r['effects'][k] for r in groups]
        ds = ([fsum(values[i] for i in draw)/count for draw in indices] if audit
              else np.array(values)[indices].mean(axis=1).tolist())
        summary[k] = dict(mean=fsum(values)/count,low=float(q(ds,.025)),high=float(q(ds,.975)))
        draws[k] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summary):
    obs = [summary[k] for k in ('obs_given_zl','obs_given_it')]
    fit = [summary[k] for k in ('fit_given_zl','fit_given_it')]
    obs_up = all(x['mean']>.15 and x['low']>0 for x in obs)
    fit_up = all(x['mean']>.15 and x['low']>0 for x in fit)
    if obs_up and fit_up:
        return 'OBSERVATION_AND_FIT_LINKED'
    if obs_up and all(x['low']>=-.15 and x['high']<=.15 for x in fit):
        return 'OBSERVATION_LINKED'
    if fit_up and all(x['low']>=-.15 and x['high']<=.15 for x in obs):
        return 'FIT_LINKED'
    return 'UNRESOLVED'


def run(audit, read, phase, split, folds, fitting, reference, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v, lines in observations.items():
        support = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (support['lines'],support['groups'])==role.EXPECTED[v][:2]
        for w in VIEWS:
            assert all(r['group'] not in fitting[w][str(r['fold'])] for r in lines)
    pairs, matching = match(*(observations[v] for v in VIEWS),audit)
    if not matching['support']['passes']:
        return dict(outcome='UNASSESSABLE_MATCH_SUPPORT', matching=matching, summaries={}, support=matching['support'])
    bundle = read(original.BUNDLE)
    saved = read(frozen.role_path(phase))
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    assert saved['outcome']=='UNRESOLVED'
    native, cells = {}, {}
    for i,v in enumerate(VIEWS):
        fits = bundle['models'][v]
        assert [f['fold'] for f in fits]==list(range(5))
        priors, engines = [f['prior_A'] for f in fits], []
        for f in fits:
            j = f['fold']
            assert all(split[g]['split']=='train' and folds[g]!=j for g in fitting[v][str(j)])
            models = prior.prepare(f,saved['views'][v]['fits'][str(j)],audit,deadline)
            engines.append({m:models[m] for m in MODELS})
            budget()
        indexed = {}
        for r in observations[v]:
            budget()
            indexed[r['source_index']] = project_and_score(r,engines[r['fold']],audit)
        native[v] = group_totals(indexed.values(),priors,audit)
        g = native[v].values()
        assert sum(r['glyphs'] for r in g)==role.EXPECTED[v][2]
        assert abs(fsum(-rate(r,'glyphs') for r in g)/len(g)-reference[v])<1e-8
        cells[v+':'+v] = group_totals([indexed[p[i]['source_index']] for p in pairs],priors,audit)
        crossed = []
        for p in pairs:
            budget()
            row = p[1-i]
            crossed.append(project_and_score(row,engines[row['fold']],audit))
        cells[v+':'+VIEWS[1-i]] = group_totals(crossed,priors,audit)
    group_names = sorted({p[0]['group'] for p in pairs})
    assert all(sorted(v)==group_names for v in cells.values())
    order = [f'{a}:{b}' for a in VIEWS for b in VIEWS]
    groups = []
    for name in group_names:
        entries = {k:cells[k][name] for k in order}
        assert len({(r['lines'],r['fold']) for r in entries.values()})==1
        groups.append(dict(group=name,cells=entries,effects=contrast(*(rate(r) for r in entries.values()))))
    bootstrap = summarize(groups,audit)
    s = bootstrap['summary']
    whole = {v:fsum(rate(r) for r in g.values())/len(g) for v,g in native.items()}
    coverage = whole[VIEWS[1]]-whole[VIEWS[0]]-s['diagonal']['mean']
    return dict(outcome=decide(s),matching=matching,groups=groups,native=native,bootstrap=bootstrap,
                summaries=s,support=matching['support'],native_rates=whole,coverage_difference=coverage)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    closure = base.load(frozen.CLOSURE)
    assert closure['status']=='COMPLETE_AUDITED_EXACT_SCOPE_CLOSED' and closure['protected_source_passes']==0
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])=={original.BUNDLE,*role.FRAME.values()}
    assert all(frames.SOURCES[p]==digest for p,digest in reg['sources'].items())
    assert reg['role_archives'][phase]==closure[phase]['outputs']
    assert set(reg['role_archives'][phase])=={frozen.role_path(phase)}
    sources = reg['sources'] | reg['role_archives'][phase]
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: four exact derived TRAIN inputs bound')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    deadline = start+480
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()<deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = ('TRAIN_models' if path==original.BUNDLE else 'TRAIN_role_weights'
                if path==frozen.role_path(phase) else Path(path).parent.name)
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
        fitting = base.load(original.FIT)['fit_groups']
        result = run(audit, read, phase, split, folds, fitting, reg['reference_means'], deadline, budget)
        if result['outcome']=='UNASSESSABLE_MATCH_SUPPORT':
            assert set(consumed)==set(role.FRAME.values())
        else:
            assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'crossed witness onset/continuation')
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
