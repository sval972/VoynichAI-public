"""Test independent earlier- and latest-sign effects within each class."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1332 as previous

endpoint, addition = previous.endpoint, previous.addition
base, archive, frames = previous.base, previous.archive, previous.frames
cross, original, role, common = previous.cross, previous.original, previous.role, previous.common
VIEWS, IT = previous.VIEWS, previous.IT
OUT = 'results/E1333'
REG = 'data/metadata/E1333_registration.json'
CLOSURES = {k:previous.CLOSURES[k] for k in ('E1317','E1329')} | {
    'E1332':'data/metadata/E1332_exposure_and_closure.json'}
CHOICE,LAST,CONTROL = previous.CHOICE,previous.LAST,previous.CONTROL
ADD = 'SEPARATE_SIGN_CLASS_EFFECTS'
MODELS = (CHOICE,LAST,CONTROL,ADD)
CONTRASTS = {
    'choice_minus_additive':(CHOICE,ADD),
    'additive_minus_control':(ADD,CONTROL),
    'additive_minus_last':(ADD,LAST),
    'choice_minus_last':(CHOICE,LAST),
    'choice_minus_control':(CHOICE,CONTROL),
}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def components(contexts):
    graph = defaultdict(set)
    for a,b in contexts:
        graph[0,a].add((1,b))
        graph[1,b].add((0,a))
    remaining = set(graph)
    result = []
    while remaining:
        reached = {min(remaining)}
        pending = list(reached)
        while pending:
            for node in graph[pending.pop()]-reached:
                reached.add(node)
                pending.append(node)
        remaining -= reached
        result.append(tuple(sorted(x for i,x in reached if i==k) for k in (0,1)))
    return result


def margin(matrix, key, n):
    result = np.zeros((n,matrix.shape[1]))
    np.add.at(result,key,matrix)
    return result


def proportional(bases, targets, contexts, glyphs, deadline):
    ids = {u:i for i,u in enumerate(glyphs)}
    keys = [np.array([ids[h[i]] for h in contexts]) for i in (0,1)]
    n = len(glyphs)
    m = targets.sum(axis=1)
    desired = [margin(targets,k,n) for k in keys]
    support = [np.unique(k) for k in keys]
    weights = np.zeros((2,n,n))
    fitted = m[:,None]*bases
    gauges = [([ids[u] for u in a],[ids[u] for u in b]) for a,b in components(contexts)]
    assert min(m)>0 and min(bases.ravel())>0
    for sweep in range(1,10001):
        change = 0.
        for i,key in enumerate(keys):
            ix = support[i]
            ratio = np.ones((n,n))
            ratio[ix] = desired[i][ix]/margin(fitted,key,n)[ix]
            update = np.log(ratio)
            update -= update[:,[-1]]
            change = max(change,float(np.max(np.abs(update))))
            weights[i] += update
            fitted *= ratio[key]
            fitted *= (m/fitted.sum(axis=1))[:,None]
        for left,right in gauges:
            offset = weights[0,left[0]].copy()
            weights[0,left] -= offset
            weights[1,right] += offset
        assert np.max(np.abs(weights))<40
        residual = max(float(np.max(np.abs(margin(fitted,key,n)-goal)))
                       for key,goal in zip(keys,desired,strict=True))
        if residual<=9.9e-9 and change<=1e-5:
            break
        if deadline is not None and time.monotonic()>deadline:
            raise TimeoutError('Additive fit phase cap')
    else:
        raise ArithmeticError('Additive fit sweep cap')
    factors = np.exp(weights)
    rows = bases*factors[0,keys[0]]*factors[1,keys[1]]
    rows *= (m/rows.sum(axis=1))[:,None]
    residual = max(float(np.max(np.abs(margin(rows,key,n)-goal))) for key,goal in zip(keys,desired,strict=True))
    assert residual<=1e-8
    return dict(vectors=[{b:{u:str(Fraction.from_float(float(factors[i,j,k])))
                             for k,u in enumerate(glyphs)} for j,b in enumerate(glyphs)}
                         for i in (0,1)],sweeps=sweep,residual=residual,contexts=len(contexts))


def fit_additive(snapshot,profile,broad,deadline):
    glyphs = broad.glyphs
    glob = previous.interior_counts(snapshot,glyphs)
    cls = previous.interior_counts(profile,glyphs)
    totals = {h:sum(row.values()) for h,row in glob.items() if sum(row.values())}
    contexts = sorted(totals)
    total = sum(totals.values())
    assert total>0 and cls.keys()<=glob.keys()
    bases,targets = [],[]
    for h in contexts:
        p = previous.conditional(broad.row(h),glyphs)
        weight = Fraction(20*totals[h],total)
        obs = cls.get(h,{})
        bases.append([float(p[u]) for u in glyphs])
        targets.append([float(obs.get(u,0)+weight*p[u]) for u in glyphs])
    return proportional(np.array(bases),np.array(targets),contexts,glyphs,deadline)


class AdditiveRows(previous.InteriorRows):
    def __init__(self,broad,choice,saved):
        super().__init__(broad,choice)
        self.vectors = [{b:{u:Fraction(p) for u,p in row.items()} for b,row in side.items()}
                        for side in saved['vectors']]

    def row(self,context):
        if not all(u in self.glyphs for u in context):
            return self.choice.row(context)
        if context not in self.cache:
            a,b = context
            old = self.broad.row(context)
            l,r = self.vectors[0][a],self.vectors[1][b]
            scaled = {u:old[u]*l[u]*r[u] for u in self.glyphs}
            factor = (1-old[' ']-old[role.EOS])/sum(scaled.values())
            row = {u:p*factor for u,p in scaled.items()} | {' ':old[' '],role.EOS:old[role.EOS]}
            assert sum(row.values())==1
            self.cache[context] = row
        return self.cache[context]


def audit_additive(snapshot,profile,law,saved):
    glyphs = law.glyphs
    contexts = {}
    for r in snapshot['c2']:
        h = tuple(r['context'])
        n = sum(r['counts'].get(u,0) for u in glyphs)
        if r['role']=='LINE' and n>0 and all(u in glyphs for u in h):
            contexts[h] = n
    total = sum(contexts.values())
    assert len(contexts)==saved['contexts'] and 1<=saved['sweeps']<=10000 and saved['residual']<=1e-8
    cls = {tuple(r['context']):r['counts'] for r in profile['c2'] if r['role']=='LINE'}
    for i,side in enumerate(law.vectors):
        assert set(side)==set(glyphs)
        active = {h[i] for h in contexts}
        for b,weights in side.items():
            assert set(weights)==set(glyphs) and min(weights.values())>0 and weights[glyphs[-1]]==1
            assert b in active or all(x==1 for x in weights.values())
    for left,_ in components(contexts):
        assert all(x==1 for x in law.vectors[0][left[0]].values())
    observed,expected = defaultdict(list),defaultdict(list)
    for h,n in contexts.items():
        p = previous.conditional(law.broad.row(h),glyphs)
        q = previous.conditional(law.row(h),glyphs)
        pseudo = Fraction(20*n,total)
        obs = cls.get(h,{})
        m = sum(obs.get(u,0) for u in glyphs)+pseudo
        for i,b in enumerate(h):
            for u in glyphs:
                observed[i,b,u].append(float(obs.get(u,0)+pseudo*p[u]))
                expected[i,b,u].append(float(m*q[u]))
    assert max(abs(fsum(observed[k])-fsum(expected[k])) for k in observed)<=1.01e-8


def prepare(snapshot,fit,role_weights,last_weights,saved,audit,deadline):
    row_class = role.LineOracle if audit else role.FrozenRows
    models = {m:{} for m in MODELS}
    weights = {}
    for c in original.CLASSES:
        profile = fit['models'][c]
        broad = role.RoleRows(row_class(snapshot),role_weights[c])
        full = row_class(profile)
        choice = endpoint.FactorRows(broad,full,broad,audit)
        fitted = saved[c] if audit else fit_additive(snapshot,profile,broad,deadline)
        added = AdditiveRows(broad,choice,fitted)
        if audit:
            role.audit_fit(snapshot,profile,broad,role_weights[c])
            previous.audit_last(snapshot,profile,broad,last_weights[c])
            audit_additive(snapshot,profile,added,fitted)
        weights[c] = fitted
        laws = {CHOICE:choice,ADD:added,LAST:previous.InteriorRows(broad,choice,last_weights[c]),
                CONTROL:previous.InteriorRows(broad,choice)}
        for m,law in laws.items():
            if audit:
                engine,kernel = role.audit_engine(law,deadline)
            else:
                engine = role.sampler(law)
                kernel = role.spelling.kernel(engine)
            models[m][c] = law,engine,kernel
    return models,weights


def score(rows, engines, priors, audit, budget):
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    out = {}
    for g,records in sorted(groups.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        totals = {m:[] for m in MODELS}
        glyphs = 0
        for r in records:
            budget()
            row = role.spelling.project(r['line'])
            assert row['K']==r['K']
            glyphs += row['observed_glyphs']
            for m,classes in engines[fold].items():
                _, spelling, lengths = original.previous.score_line(row,classes,audit)
                totals[m].append((spelling,lengths))
        logs = {}
        for m,components in totals.items():
            a,b = (original.train.mixture([r[i] for r in components],priors[fold],audit) for i in (0,1))
            assert a<=b+1e-8
            logs[m] = a-b
        contrasts = {k:(logs[a]-logs[b])/log(2) for k,(a,b) in CONTRASTS.items()}
        out[g] = dict(fold=fold,lines=len(records),glyphs=glyphs,conditional=logs,contrasts=contrasts)
    return out


def summarize(groups, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(1333000))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summary,draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    for k in CONTRASTS:
        summary[k],draws[k] = {},{}
        for v in VIEWS:
            nums = [r['cells'][v]['contrasts'][k] for r in groups]
            denoms = [r['cells'][v]['lines'] for r in groups]
            values = [a/b for a,b in zip(nums,denoms,strict=True)]
            ds = ([fsum(values[i] for i in draw)/n for draw in indices] if audit
                  else np.array(values)[indices].mean(axis=1).tolist())
            summary[k][v] = dict(mean=fsum(values)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                                 pooled=fsum(nums)/sum(denoms),negative_groups=sum(x<0 for x in values))
            draws[k][v] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summary):
    residual = list(summary['choice_minus_additive'].values())
    improvement = list(summary['additive_minus_control'].values())
    assert len(residual)==len(improvement)==2
    if all(r['mean']>.15 and r['low']>0 for r in residual):
        return 'FULL_PAIR_ADVANTAGE'
    if all(r['mean']<-.15 and r['high']<0 for r in residual):
        return 'ADDITIVE_ADVANTAGE'
    if all(r['low']>=-.15 and r['high']<=.15 for r in residual) and all(
            r['mean']>.15 and r['low']>0 for r in improvement):
        return 'ADDITIVE_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, saved, split, folds, fitting, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v,lines in observations.items():
        support = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (support['lines'],support['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    shared = [p[1] for p in pairs]
    added,selection = addition.select(shared,observations[IT],audit)
    p = phase_sources(phase)
    teachers = common.teacher_archive(read(p['E1317']),observations)
    labels,_ = common.common_teacher(teachers,pairs)
    enlarged = read(p['E1329'])
    reference = read(p['E1332'])
    assert reference['outcome']=='FULL_CHOICE_ADVANTAGE'
    assert enlarged['outcome']=='SAME_FACE_ADDITION_INCREASES_CONTINUATION' and selection==enlarged['selection']
    bundle = read(original.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    alphabet = bundle['models'][IT][0]['global_snapshot']['alphabet']
    priors,engines,weights = [],[],{}
    for j in range(5):
        old = [r for r in shared if r['fold']!=j]
        new = [r for r in added if r['fold']!=j]
        assert {r['group'] for r in new} <= set(fitting[IT][str(j)])
        assert addition.exposure(old)==enlarged['fit_exposure'][str(j)]['common']
        assert addition.exposure(new)==enlarged['fit_exposure'][str(j)]['enlarged']
        snap,fit = common.class_fit(new,alphabet,labels,audit)
        priors.append(fit['prior_A_exact'])
        inherited = saved['weights'][str(j)] if audit else None
        models,weights[str(j)] = prepare(snap,fit,enlarged['weights'][str(j)],
                                        reference['weights'][str(j)],inherited,audit,deadline)
        engines.append(models)
        budget()
    assert priors==enlarged['priors']
    cells = {v:score([p[i] for p in pairs],engines,priors,audit,budget) for i,v in enumerate(VIEWS)}
    groups = []
    for old in reference['groups']:
        g = old['group']
        entries = {v:cells[v][g] for v in VIEWS}
        for v,r in entries.items():
            ref = old['cells'][v]
            assert all(r[k]==ref[k] for k in ('lines','glyphs','fold'))
            assert all(abs(r['contrasts'][k]-ref['contrasts'][k])/r['lines']<1e-8
                       for k in ('choice_minus_last','choice_minus_control'))
        groups.append(dict(group=g,cells=entries))
    assert len(groups)==43
    draws = summarize(groups,audit)
    return dict(outcome=decide(draws['summary']),support=matching['support'],
                summaries=draws['summary'],groups=groups,draws=draws,weights=weights)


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
        result = run(audit,read,phase,saved,split,folds,fitting,deadline,budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'separate sign class effects')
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
