"""Score growing same-length pools against the most recent eligible donor."""

from collections import defaultdict
from fractions import Fraction
import json
from math import exp, fsum, log, log1p
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1334 as prior

base, archive, frames = prior.base, prior.archive, prior.frames
cross, role, common, original = prior.cross, prior.role, prior.common, prior.original
addition, VIEWS, IT = prior.addition, prior.VIEWS, prior.IT
CLOSURES, phase_sources = prior.CLOSURES, prior.phase_sources
REG = 'data/metadata/E1336_registration.json'
OUT = 'results/E1336'
RATE = Fraction(1,128)
CONTRASTS = ('pool_minus_recent','pool_minus_base','recent_minus_base')


def mixture(x,y,audit):
    if audit:
        return float(np.logaddexp(x,y))
    high,low = max(x,y),min(x,y)
    return high+log1p(exp(low-high))


def word_boundaries(words,triple,audit):
    law,engine,kernel = triple
    lengths = list(map(len,words))
    K = len(words)+1
    starts,values,scales = prior.suffix(engine,lengths,audit)
    ids = {u:i for i,u in enumerate(engine.gs)}
    r0 = kernel['arrival_mass']
    norm = kernel['word_count_log_probabilities'][K]
    initial = log(float(np.dot(r0,values[0][1])))+scales[0]-norm
    results = [initial]
    state = None
    prefix = 0.
    for j,w in enumerate(words):
        for i,u in enumerate(w):
            code = ids[u]
            if state is None:
                p = r0[code]
            elif audit:
                a,b = state
                h = (' ' if a==1 else engine.gs[a-2],engine.gs[b])
                row = law.row(h)
                p = row[' ']*law.row((h[1],' '))[u] if i==0 else row[u]
            else:
                a,b = state
                p = engine.space[a,b]*engine.jump[b,code] if i==0 else engine.glyph[a,b,code]
            prefix += log(float(p))
            state = (1,code) if i==0 else (b+2,code)
        t = starts[j]+lengths[j]-1
        results.append(prefix+log(float(values[t][state]))+scales[t]-norm)
    return results


def base_words(words,classes,p,audit):
    q = Fraction(p)
    a,b = [word_boundaries(words,classes[c],audit) for c in original.CLASSES]
    cumulative = [mixture(log(float(q))+x,log(float(1-q))+y,audit) for x,y in zip(a,b,strict=True)]
    scores = [y-x for x,y in zip(cumulative,cumulative[1:])]
    assert all(v<=1e-9 for v in scores)
    # Independent full-line marginal preserves the legacy normalizer and endpoint.
    row = dict(tail=' '.join(words),K=len(words)+1,observed_glyphs=sum(map(len,words)))
    _, spelling, lengths = original.previous.score_line(row,classes,audit)
    check = (original.train.mixture([spelling],p,audit)-original.train.mixture([lengths],p,audit))
    assert abs(fsum(scores)-check)<1e-8
    return scores


def donors(words,audit):
    if audit:
        return [[x for x in words[:i] if len(x)==len(w)] for i,w in enumerate(words)]
    by_length = defaultdict(list)
    result = []
    for w in words:
        pool = by_length[len(w)]
        result.append(pool.copy())
        pool.append(w)
    return result


def mix_target(logbase,weight,audit):
    base_term = logbase+log1p(-float(RATE))
    if weight==0:
        return base_term
    return mixture(base_term,log(float(RATE*weight)),audit)


def score_words(words,logbase,audit):
    counts = dict(words=len(words),eligible=0,mutable=0,older_only=0,recent_matches=0)
    scores = {k:[] for k in CONTRASTS}
    for w,p,items in zip(words,logbase,donors(words,audit),strict=True):
        pool = recent = p
        if items:
            counts['eligible'] += 1
            counts['mutable'] += len(set(items))>1
            latest = w==items[-1]
            pool_hits = sum(w==x for x in items)
            counts['recent_matches'] += latest
            counts['older_only'] += pool_hits>0 and not latest
            pool = mix_target(p,Fraction(pool_hits,len(items)),audit)
            recent = mix_target(p,Fraction(int(latest)),audit)
        for k,v in zip(CONTRASTS,(pool-recent,pool-p,recent-p),strict=True):
            scores[k].append(v/log(2))
    return {k:fsum(v) for k,v in scores.items()},counts


def support_for(rows):
    count = 0
    groups = set()
    for r in rows:
        words = r['line'].split(' ')[1:]
        distinct = defaultdict(set)
        for w in words:
            options = distinct[len(w)]
            if len(options)>1:
                count += 1
                groups.add(r['group'])
            options.add(w)
    return dict(mutable=count,groups=len(groups),passes=count>=100 and len(groups)>=10)


def prepare(snapshot,fit,saved,audit,deadline):
    row_class = role.LineOracle if audit else role.FrozenRows
    result = {}
    for c in original.CLASSES:
        profile = fit['models'][c]
        broad = role.RoleRows(row_class(snapshot),saved[c])
        full = row_class(profile)
        law = prior.prior.FactorRows(broad,full,broad,audit)
        if audit:
            role.audit_fit(snapshot,profile,broad,saved[c])
            engine,kernel = role.audit_engine(law,deadline)
        else:
            engine = role.sampler(law)
            kernel = role.spelling.kernel(engine)
        result[c] = law,engine,kernel
    return result


def score(rows,engines,priors,audit,budget):
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    out = []
    for group,records in sorted(groups.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        values = []
        for r in records:
            budget()
            words = r['line'].split(' ')[1:]
            assert len(words)+1==r['K']
            values.append(score_words(words,base_words(words,engines[fold],priors[fold],audit),audit))
        gains = {k:fsum(x[0][k] for x in values) for k in CONTRASTS}
        counts = {k:sum(x[1][k] for x in values) for k in values[0][1]}
        assert abs(gains['pool_minus_recent']-gains['pool_minus_base']+gains['recent_minus_base'])<1e-9
        out.append(dict(group=group,lines=len(records),gains=gains,counts=counts))
    return out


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
    contrast = [r['pool_minus_recent'] for r in summary.values()]
    if all(r['mean']>.02 and r['low']>0 for r in contrast) and all(
            r['pool_minus_base']['mean']>.02 and r['pool_minus_base']['low']>0 for r in summary.values()):
        return 'POOL_ADVANTAGE'
    if all(r['mean']<-.02 and r['high']<0 for r in contrast) and all(
            r['recent_minus_base']['mean']>.02 and r['recent_minus_base']['low']>0 for r in summary.values()):
        return 'RECENT_ADVANTAGE'
    if all(r['low']>=-.02 and r['high']<=.02 for r in contrast):
        return 'WITHIN_POOL_RECENT_MARGIN'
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
        return dict(outcome='UNASSESSABLE_DONOR_SUPPORT',support=support,summaries={})
    shared = queries[IT]
    added,selection = addition.select(shared,observations[IT],audit)
    paths = phase_sources(phase)
    teachers = common.teacher_archive(read(paths['E1317']),observations)
    labels,_ = common.common_teacher(teachers,pairs)
    enlarged = read(paths['E1329'])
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
        engines.append(prepare(snap,fit,enlarged['weights'][str(j)],audit,deadline))
        budget()
    assert priors==enlarged['priors']
    views,summaries = {},{}
    for i,(v,records) in enumerate(queries.items()):
        groups = score(records,engines,priors,audit,budget)
        counts = {k:sum(r['counts'][k] for r in groups) for k in groups[0]['counts']}
        assert counts['mutable']==support[v]['mutable']
        support[v]['counts'] = counts
        draws = summarize(groups,1336000+i,audit)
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
        print(f'{phase}: five exact derived TRAIN inputs bound')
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
        if result['outcome']=='UNASSESSABLE_DONOR_SUPPORT':
            assert set(consumed)==set(role.FRAME.values())
        else:
            assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'pool and recent word reuse')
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
