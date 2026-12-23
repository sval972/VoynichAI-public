"""Exact adjacent repeat forecasts given the prefix and complete tail lengths."""

from collections import defaultdict
from fractions import Fraction
import json
from math import exp, fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1331 as prior

base, archive, frames = prior.base, prior.archive, prior.frames
cross, role, common, original = prior.cross, prior.role, prior.common, prior.original
addition, VIEWS, IT = prior.addition, prior.VIEWS, prior.IT
CLOSURES, phase_sources = prior.CLOSURES, prior.phase_sources
REG = 'data/metadata/E1334_registration.json'
OUT = 'results/E1334'
MODELS = (prior.CHOICE,prior.STOPPING,role.ROLE)


def suffix(engine, lengths, audit):
    starts = np.cumsum([0,*lengths[:-1]]).tolist()
    boundaries = set(starts[1:])
    size = sum(lengths)
    values, scales = [None]*size,[0.]*size
    value = engine.end
    for t in range(size-1,-1,-1):
        scale = float(value.max())
        assert scale>0
        values[t] = value/scale
        scales[t] = log(scale)+(scales[t+1] if t+1<size else 0.)
        if t:
            nxt = values[t]
            if t in boundaries:
                post = engine.post if audit else engine.jump
                value = engine.space*(post@nxt[1])[None,:]
            elif audit:
                value = np.sum(engine.glyph*nxt[None,2:,:],axis=2)
            else:
                value = np.einsum('abu,bu->ab',engine.glyph,nxt[2:])
    return starts,values,scales


def class_terms(words, triple, audit):
    law,engine,kernel = triple
    lengths = list(map(len,words))
    K = len(words)+1
    starts,values,scales = suffix(engine,lengths,audit)
    ids = {u:i for i,u in enumerate(engine.gs)}
    r0 = kernel['arrival_mass']
    norm = kernel['word_count_log_probabilities'][K]
    initial = log(float(np.dot(r0,values[0][1])))+scales[0]-norm
    checker = original.previous.backward if audit else original.previous.shape.forward
    assert abs(initial-checker(engine,kernel,lengths,K)['conditional_shape_log_probability'])<1e-9

    def take(start, text):
        state = start
        terms = []
        for u in text:
            a,b = state
            nxt = ids[u]
            if audit:
                h = ((' ' if a==1 else engine.gs[a-2]),engine.gs[b])
                if a==0:
                    h = role.START,engine.gs[b]
                p = law.row(h)
                term = p[' ']*law.row((h[1],' '))[u] if not terms else p[u]
            elif not terms:
                term = engine.space[a,b]*engine.jump[b,nxt]
            else:
                term = engine.glyph[a,b,nxt]
            terms.append(log(float(term)))
            state = (1,nxt) if len(terms)==1 else (b+2,nxt)
        return state,fsum(terms)

    first = words[0]
    state = 1,ids[first[0]]
    prefix = log(r0[state[1]])
    for u in first[1:]:
        a,b = state
        i = ids[u]
        p = (law.row((' ' if a==1 else engine.gs[a-2],engine.gs[b]))[u]
             if audit else engine.glyph[a,b,i])
        prefix += log(float(p))
        state = b+2,i
    results = []
    for i,word in enumerate(words[1:],1):
        t = starts[i]-1
        denominator = prefix+log(float(values[t][state]))+scales[t]-norm
        target = None
        if lengths[i]==lengths[i-1]:
            end, path = take(state,words[i-1])
            t2 = starts[i]+lengths[i]-1
            target = prefix+path+log(float(values[t2][end]))+scales[t2]-norm
            assert target<=denominator+1e-9
        results.append((denominator,target))
        state,path = take(state,word)
        prefix += path
    return results


def probability(words, classes, p, audit):
    terms = [class_terms(words,classes[c],audit) for c in original.CLASSES]
    q = Fraction(p)
    lp = [log(float(q)),log(float(1-q))]

    def combine(values):
        x,y = values
        if audit:
            return float(np.logaddexp(x,y))
        top = max(values)
        return top+log(fsum(exp(z-top) for z in values))

    result = []
    for a,b in zip(*terms,strict=True):
        if a[1] is None:
            assert b[1] is None
            result.append(0.)
        else:
            d = combine([lp[0]+a[0],lp[1]+b[0]])
            n = combine([lp[0]+a[1],lp[1]+b[1]])
            prob = exp(n-d)
            assert 0<=prob<=1+1e-9
            result.append(prob)
    return result


def prepare(snapshot,fit,weights,audit,deadline):
    row_class = role.LineOracle if audit else role.FrozenRows
    models = {m:{} for m in MODELS}
    for c in original.CLASSES:
        profile = fit['models'][c]
        broad = role.RoleRows(row_class(snapshot),weights[c])
        full = row_class(profile)
        if audit:
            role.audit_fit(snapshot,profile,broad,weights[c])
        laws = {role.ROLE:broad,prior.CHOICE:prior.FactorRows(broad,full,broad,audit),
                prior.STOPPING:prior.FactorRows(broad,broad,full,audit)}
        for m,law in laws.items():
            if audit:
                engine,kernel = role.audit_engine(law,deadline)
            else:
                engine = role.sampler(law)
                kernel = role.spelling.kernel(engine)
            models[m][c] = law,engine,kernel
    return models


def pair_support(rows):
    total,equal,observed = 0,0,0
    eligible_groups = set()
    for r in rows:
        words = r['line'].split(' ')[1:]
        for a,b in zip(words,words[1:]):
            total += 1
            observed += a==b
            if len(a)==len(b):
                equal += 1
                eligible_groups.add(r['group'])
    return dict(lines=len(rows),groups=len({r['group'] for r in rows}),pairs=total,equal_length=equal,
                equal_length_groups=len(eligible_groups),observed=observed,
                passes=equal>=100 and len(eligible_groups)>=10)


def score(rows, engines, priors, audit, budget):
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    out = []
    for g,records in sorted(groups.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        support = pair_support(records)
        predicted = {m:[] for m in MODELS}
        for r in records:
            budget()
            words = r['line'].split(' ')[1:]
            for m in MODELS:
                p = probability(words,engines[fold][m],priors[fold],audit)
                predicted[m].append(fsum(p))
        expected = {m:fsum(x) for m,x in predicted.items()}
        residuals = {m:support['observed']-x for m,x in expected.items()}
        out.append(dict(group=g, support=support, expected=expected, residuals=residuals))
    return out


def summarize(groups, seed, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summary,draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    nums = {m:[r['residuals'][m] for r in groups] for m in MODELS}
    nums['choice_minus_stopping'] = [r['expected'][prior.CHOICE]-r['expected'][prior.STOPPING] for r in groups]
    denoms = [r['support']['lines'] for r in groups]
    for m,values in nums.items():
        rates = [x/d for x,d in zip(values,denoms,strict=True)]
        ds = ([fsum(rates[i] for i in draw)/n for draw in indices] if audit
              else np.array(rates)[indices].mean(axis=1).tolist())
        summary[m] = dict(mean=fsum(rates)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                          pooled_count=fsum(values),negative_groups=sum(x<0 for x in values))
        draws[m] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summaries):
    choice = [s[prior.CHOICE] for s in summaries.values()]
    if all(r['mean']>.01 and r['low']>0 for r in choice):
        return 'CHOICE_UNDERPREDICTS_REPEATS_GIVEN_LENGTHS'
    if all(r['mean']<-.01 and r['high']<0 for r in choice):
        return 'CHOICE_OVERPREDICTS_REPEATS_GIVEN_LENGTHS'
    if all(r['low']>=-.01 and r['high']<=.01 for r in choice):
        return 'CHOICE_CALIBRATED_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, split, folds, fitting, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v,lines in observations.items():
        admitted = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (admitted['lines'],admitted['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    queries = {v:[p[i] for p in pairs] for i,v in enumerate(VIEWS)}
    support = {v:pair_support(r) for v,r in queries.items()}
    if not all(s['passes'] for s in support.values()):
        return dict(outcome='UNASSESSABLE_REPEAT_SUPPORT',support=support,summaries={})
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
        draws = summarize(groups,1334000+i,audit)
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
        if result['outcome']=='UNASSESSABLE_REPEAT_SUPPORT':
            assert set(consumed)==set(role.FRAME.values())
        else:
            assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'fixed-length repeat forecasts')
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
