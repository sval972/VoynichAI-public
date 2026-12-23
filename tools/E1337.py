"""Test a line-shared reuse propensity against the same rates redrawn per slot."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum, log, log1p
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1336 as previous

base, archive, frames = previous.base, previous.archive, previous.frames
cross, role, common, original = previous.cross, previous.role, previous.common, previous.original
addition, VIEWS, IT = previous.addition, previous.VIEWS, previous.IT
CLOSURES = previous.CLOSURES | {'E1336':'data/metadata/E1336_exposure_and_closure.json'}
REG = 'data/metadata/E1337_registration.json'
OUT = 'results/E1337'
ACTIVE_RATE = 2*previous.RATE
CONTRASTS = ('shared_minus_redraw','shared_minus_base','redraw_minus_base')


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def score_words(words,logbase,audit):
    active,redraw = [],[]
    eligible = 0
    for w,p,items in zip(words,logbase,previous.donors(words,audit),strict=True):
        if not items:
            active.append(p)
            redraw.append(p)
            continue
        eligible += 1
        share = Fraction(sum(x==w for x in items),len(items))
        high = p+log1p(-float(ACTIVE_RATE))
        if share:
            high = previous.mixture(high,log(float(ACTIVE_RATE*share)),audit)
        fixed = previous.mix_target(p,share,audit)
        assert abs(previous.mixture(p,high,audit)-log(2)-fixed)<1e-10
        active.append(high)
        redraw.append(fixed)
    baseline = fsum(logbase)
    independent = fsum(redraw)
    if audit:
        posterior = [-log(2),-log(2)]
        contributions = []
        for lo,hi in zip(logbase,active,strict=True):
            x,y = posterior[0]+lo,posterior[1]+hi
            normal = previous.mixture(x,y,True)
            posterior = [x-normal,y-normal]
            contributions.append(normal)
        shared = fsum(contributions)
    else:
        shared = previous.mixture(baseline,fsum(active),False)-log(2)
    if eligible<2:
        assert abs(shared-independent)<1e-10
    return ({k:v/log(2) for k,v in zip(CONTRASTS,(shared-independent,shared-baseline,independent-baseline),
                                      strict=True)},eligible)


def support_for(rows):
    count,groups = 0,set()
    for r in rows:
        lengths = list(map(len,r['line'].split(' ')[1:]))
        if len(lengths)-len(set(lengths))>=2:
            count += 1
            groups.add(r['group'])
    return dict(lines=count,groups=len(groups),passes=count>=100 and len(groups)>=10)


def score(rows,engines,priors,baseline,audit,budget):
    by = defaultdict(list)
    for r in rows:
        by[r['group']].append(r)
    old = {r['group']:r for r in baseline['groups']}
    assert set(by)==set(old)
    groups = []
    for group,records in sorted(by.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        values = []
        for r in records:
            budget()
            words = r['line'].split(' ')[1:]
            assert len(words)+1==r['K']
            p = previous.base_words(words,engines[fold],priors[fold],audit)
            values.append(score_words(words,p,audit))
        gains = {k:fsum(x[k] for x,_ in values) for k in CONTRASTS}
        eligible = sum(n for _,n in values)
        assert eligible==old[group]['counts']['eligible'] and len(records)==old[group]['lines']
        assert abs(gains['redraw_minus_base']-old[group]['gains']['pool_minus_base'])/len(records)<1e-8
        assert abs(gains['shared_minus_redraw']-gains['shared_minus_base']+gains['redraw_minus_base'])<1e-9
        groups.append(dict(group=group,lines=len(records),gains=gains,eligible=eligible,
                           informative_lines=sum(n>=2 for _,n in values)))
    return groups


def summarize(groups,seed,audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    q = original.train.prior.oracle.quantile if audit else np.quantile
    summary,draws = {},{}
    for k in CONTRASTS:
        values = [r['gains'][k]/r['lines'] for r in groups]
        ds = ([fsum(values[i] for i in draw)/n for draw in indices] if audit
              else np.array(values)[indices].mean(axis=1).tolist())
        summary[k] = dict(mean=fsum(values)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                          pooled=fsum(r['gains'][k] for r in groups)/sum(r['lines'] for r in groups),
                          negative_groups=sum(x<0 for x in values))
        draws[k] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summary):
    contrast = [r['shared_minus_redraw'] for r in summary.values()]
    if all(r['mean']>.02 and r['low']>0 for r in contrast) and all(
            r['shared_minus_base']['mean']>.02 and r['shared_minus_base']['low']>0 for r in summary.values()):
        return 'SHARED_RATE_ADVANTAGE'
    if all(r['mean']<-.02 and r['high']<0 for r in contrast) and all(
            r['redraw_minus_base']['mean']>.02 and r['redraw_minus_base']['low']>0 for r in summary.values()):
        return 'REDRAW_RATE_ADVANTAGE'
    if all(r['low']>=-.02 and r['high']<=.02 for r in contrast):
        return 'WITHIN_RATE_LIFETIME_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, split, folds, fitting, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v,lines in observations.items():
        admitted = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (admitted['lines'],admitted['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    queries = {v:[p[i] for p in pairs] for i,v in enumerate(VIEWS)}
    support = {v:support_for(r) for v,r in queries.items()}
    if not all(s['passes'] for s in support.values()):
        return dict(outcome='UNASSESSABLE_RATE_SUPPORT',support=support,summaries={})
    shared = queries[IT]
    added,selection = addition.select(shared,observations[IT],audit)
    paths = phase_sources(phase)
    teachers = common.teacher_archive(read(paths['E1317']),observations)
    labels,_ = common.common_teacher(teachers,pairs)
    enlarged = read(paths['E1329'])
    baseline = read(paths['E1336'])
    assert baseline['outcome']=='UNRESOLVED'
    assert enlarged['outcome']=='SAME_FACE_ADDITION_INCREASES_CONTINUATION' and selection==enlarged['selection']
    bundle = read(original.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    alphabet = bundle['models'][IT][0]['global_snapshot']['alphabet']
    priors,engines = [],[]
    for j in range(5):
        new = [r for r in added if r['fold']!=j]
        assert {r['group'] for r in new}<=set(fitting[IT][str(j)])
        assert addition.exposure(new)==enlarged['fit_exposure'][str(j)]['enlarged']
        snap,fit = common.class_fit(new,alphabet,labels,audit)
        priors.append(fit['prior_A_exact'])
        engines.append(previous.prepare(snap,fit,enlarged['weights'][str(j)],audit,deadline))
        budget()
    assert priors==enlarged['priors']
    views,summaries = {},{}
    for i,(v,records) in enumerate(queries.items()):
        groups = score(records,engines,priors,baseline['views'][v],audit,budget)
        assert sum(r['informative_lines'] for r in groups)==support[v]['lines']
        support[v]['total_lines'] = len(records)
        support[v]['eligible_slots'] = sum(r['eligible'] for r in groups)
        draws = summarize(groups,1337000+i,audit)
        summaries[v] = draws['summary']
        views[v] = dict(groups=groups,draws=draws)
    return dict(outcome=decide(summaries),support=support,summaries=summaries,views=views)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])=={original.BUNDLE,*role.FRAME.values()}
    assert all(frames.SOURCES[p]==digest for p,digest in reg['sources'].items())
    phase_paths = phase_sources(phase)
    assert set(reg['archives'][phase])==set(phase_paths.values())
    for study,path in phase_paths.items():
        closure=base.load(CLOSURES[study])
        assert closure[phase]['outputs']=={path:reg['archives'][phase][path]}
        assert closure['auditor']['status']=='AUDIT_PASS'
    sources=reg['sources'] | reg['archives'][phase]
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: six exact derived TRAIN inputs bound')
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
        name = 'TRAIN_models' if path==original.BUNDLE else Path(path).parent.name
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
        result = run(audit,read,phase,split,folds,fitting,deadline,budget)
        if result['outcome']=='UNASSESSABLE_RATE_SUPPORT':
            assert set(consumed)==set(role.FRAME.values())
        else:
            assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'reuse propensity lifetime')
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
