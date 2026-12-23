"""Fit class-specific sign odds keyed only by the immediately preceding glyph."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.emission_main_effect import fit as fit_margins
from tools import E1331 as endpoint

addition, base, archive, frames = endpoint.addition, endpoint.base, endpoint.archive, endpoint.frames
cross, original, role, common = endpoint.cross, endpoint.original, endpoint.role, endpoint.common
VIEWS, IT = endpoint.VIEWS, endpoint.IT
OUT = 'results/E1332'
REG = 'data/metadata/E1332_registration.json'
CLOSURES = endpoint.CLOSURES | {'E1331':'data/metadata/E1331_exposure_and_closure.json'}
CHOICE, LAST, CONTROL = endpoint.CHOICE,'LAST_SIGN_CLASS_EFFECT','FIXED_INTERIOR_CONTROL'
MODELS = (role.ROLE,CHOICE,LAST,CONTROL)
CONTRASTS = {
    'choice_minus_last': (CHOICE,LAST),
    'last_minus_control': (LAST,CONTROL),
    'choice_minus_control': (CHOICE,CONTROL),
    'choice_minus_role': (CHOICE,role.ROLE),
    'control_minus_role': (CONTROL,role.ROLE),
}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def conditional(row, glyphs):
    total = sum(row[u] for u in glyphs)
    return {u:row[u]/total for u in glyphs}


def interior_counts(snapshot, glyphs):
    return {tuple(r['context']):{u:r['counts'][u] for u in glyphs if u in r['counts']}
            for r in snapshot['c2'] if r['role']=='LINE' and all(x in glyphs for x in r['context'])}


def fit_last(snapshot, profile, broad, deadline):
    glyphs = broad.glyphs
    glob = interior_counts(snapshot,glyphs)
    cls = interior_counts(profile,glyphs)
    total = sum(sum(r.values()) for r in glob.values())
    assert total>0 and cls.keys()<=glob.keys()
    support = defaultdict(list)
    for h,counts in sorted(glob.items()):
        if sum(counts.values()):
            support[h[-1]].append(h)
    result = {}
    for b in glyphs:
        contexts = support[b]
        if not contexts:
            result[b] = dict(bias_exact=dict.fromkeys(glyphs,'1'),contexts=0)
            continue
        bases,targets,unit_counts = [],[],Counter()
        for h in contexts:
            row = conditional(broad.row(h),glyphs)
            weight = Fraction(20*sum(glob[h].values()),total)
            obs = cls.get(h,{})
            unit_counts.update(obs)
            bases.append([float(row[u]) for u in glyphs])
            targets.append([float(obs.get(u,0)+weight*row[u]) for u in glyphs])
        record = dict(outcomes=glyphs,base=np.array(bases),events=np.array(targets),
                      source_contexts=[list(h) for h in contexts],class_unit_counts=dict(unit_counts),
                      class_events=sum(unit_counts.values()),global_events=sum(sum(glob[h].values()) for h in contexts))
        fitted = fit_margins(record,deadline)
        result[b] = dict(bias_exact=fitted['bias_exact'],contexts=len(contexts),
                         residual=fitted['max_margin_residual'],iterations=fitted['iterations'])
    return result


def audit_last(snapshot, profile, broad, saved):
    glyphs = broad.glyphs
    glob = {tuple(r['context']):r['counts'] for r in snapshot['c2'] if r['role']=='LINE'
            and set(r['context'])<=set(glyphs) and any(u in glyphs for u in r['counts'])}
    cls = {tuple(r['context']):r['counts'] for r in profile['c2'] if r['role']=='LINE'}
    totals = {h:sum(n for u,n in c.items() if u in glyphs) for h,c in glob.items()}
    total = sum(totals.values())
    assert set(saved)==set(glyphs)
    for b in glyphs:
        entry = saved[b]
        weights = {u:Fraction(x) for u,x in entry['bias_exact'].items()}
        assert set(weights)==set(glyphs) and min(weights.values())>0 and weights[glyphs[-1]]==1
        contexts = [h for h in glob if h[-1]==b]
        assert entry['contexts']==len(contexts)
        if not contexts:
            assert all(x==1 for x in weights.values())
            continue
        assert 1<=entry['iterations']<=10000 and entry['residual']<=1e-8
        wanted,predicted = defaultdict(list),defaultdict(list)
        for h in contexts:
            row = broad.row(h)
            p = {u:row[u]/(1-row[' ']-row[role.EOS]) for u in glyphs}
            pseudo = Fraction(20*totals[h],total)
            observed = cls.get(h,{})
            mass = sum(observed.get(u,0) for u in glyphs)+pseudo
            normal = sum(p[u]*weights[u] for u in glyphs)
            for u in glyphs:
                wanted[u].append(float(observed.get(u,0)+pseudo*p[u]))
                predicted[u].append(float(mass*p[u]*weights[u]/normal))
        assert max(abs(fsum(wanted[u])-fsum(predicted[u])) for u in glyphs)<=1.01e-8


class InteriorRows:
    def __init__(self, broad, choice, saved=None):
        self.glyphs = broad.glyphs
        self.first = broad.first
        self.broad = broad
        self.choice = choice
        self.weights = ({} if saved is None else
                        {b:{u:Fraction(x) for u,x in entry['bias_exact'].items()} for b,entry in saved.items()})
        self.cache = {}

    def row(self, context):
        if not all(u in self.glyphs for u in context):
            return self.choice.row(context)
        if context[-1] not in self.weights:
            return self.broad.row(context)
        if context not in self.cache:
            old = self.broad.row(context)
            weights = self.weights[context[-1]]
            selected = {u:old[u]*weights[u] for u in self.glyphs}
            factor = (1-old[' ']-old[role.EOS])/sum(selected.values())
            self.cache[context] = {u:p*factor for u,p in selected.items()} | {' ':old[' '],role.EOS:old[role.EOS]}
            assert sum(self.cache[context].values())==1
        return self.cache[context]


def prepare(snapshot, fit, role_weights, saved, audit, deadline):
    row_class = role.LineOracle if audit else role.FrozenRows
    models = {m:{} for m in MODELS}
    weights = {}
    for c in original.CLASSES:
        profile = fit['models'][c]
        broad = role.RoleRows(row_class(snapshot),role_weights[c])
        full = row_class(profile)
        choice = endpoint.FactorRows(broad,full,broad,audit)
        fitted = saved[c] if audit else fit_last(snapshot,profile,broad,deadline)
        if audit:
            role.audit_fit(snapshot,profile,broad,role_weights[c])
            audit_last(snapshot,profile,broad,fitted)
        weights[c] = fitted
        laws = {role.ROLE:broad,CHOICE:choice,LAST:InteriorRows(broad,choice,fitted),
                CONTROL:InteriorRows(broad,choice)}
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
    rng = np.random.Generator(np.random.PCG64(1332000))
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
    residual = list(summary['choice_minus_last'].values())
    improvement = list(summary['last_minus_control'].values())
    assert len(residual)==len(improvement)==2
    if all(r['mean']>.15 and r['low']>0 for r in residual):
        return 'FULL_CHOICE_ADVANTAGE'
    if all(r['mean']<-.15 and r['high']<0 for r in residual):
        return 'LAST_SIGN_ADVANTAGE'
    if all(r['low']>=-.15 and r['high']<=.15 for r in residual) and all(
            r['mean']>.15 and r['low']>0 for r in improvement):
        return 'LAST_SIGN_SUFFICIENT_AT_MARGIN'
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
    reference = read(p['E1331'])
    assert reference['outcome']=='UNRESOLVED'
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
        models,weights[str(j)] = prepare(snap,fit,enlarged['weights'][str(j)],inherited,audit,deadline)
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
            assert abs(r['contrasts']['choice_minus_role']-ref['contrasts']['choice_minus_role'])/r['lines']<1e-8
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
            base.near(result,saved,'last-sign class effects')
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
