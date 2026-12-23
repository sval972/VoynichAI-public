"""Factor detailed continuation into conditional sign choice and stopping."""

from collections import defaultdict
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1330 as mass

addition, base, archive, frames = mass.addition, mass.base, mass.archive, mass.frames
cross, original, role, common = mass.cross, mass.original, mass.role, mass.common
prior = cross.prior
VIEWS, IT = mass.VIEWS, mass.IT
OUT = 'results/E1331'
REG = 'data/metadata/E1331_registration.json'
CLOSURES = {k:mass.CLOSURES[k] for k in ('E1317','E1329')}
CHOICE, STOPPING = 'DETAILED_SIGN_CHOICE','DETAILED_STOPPING'
MODELS = (role.ROLE,prior.ONSET,prior.CONT,CHOICE,STOPPING)
CONTRASTS = {
    'choice_minus_stopping': (CHOICE,STOPPING),
    'choice_minus_role': (CHOICE,role.ROLE),
    'stopping_minus_role': (STOPPING,role.ROLE),
    'continuation_minus_choice': (prior.CONT,CHOICE),
    'continuation_minus_stopping': (prior.CONT,STOPPING),
    'continuation_minus_role': (prior.CONT,role.ROLE),
    'continuation_minus_onset': (prior.CONT,prior.ONSET),
}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


class FactorRows:
    def __init__(self, broad, choice, stopping, audit):
        assert broad.glyphs==choice.glyphs==stopping.glyphs
        self.glyphs = broad.glyphs
        self.first = broad.first
        self.broad = broad
        self.choice = choice
        self.stopping = stopping
        self.audit = audit
        self.cache = {}

    def row(self, context):
        if context[-1] in (role.START,' '):
            return self.broad.row(context)
        if context in self.cache:
            return self.cache[context]
        choice = self.choice.row(context)
        stop = self.stopping.row(context)
        ending = {u:stop[u] for u in (' ',role.EOS)}
        if self.audit:
            scale = (1-sum(ending.values()))/(1-choice[' ']-choice[role.EOS])
            row = ending | {u:choice[u]*scale for u in self.glyphs}
        else:
            total = sum(choice[u] for u in self.glyphs)
            mass = sum(stop[u] for u in self.glyphs)
            row = {u:mass*(choice[u]/total) for u in self.glyphs} | ending
        assert min(row.values())>0 and sum(row.values())==1
        self.cache[context] = row
        return row


def prepare(snapshot, fit, saved, audit, deadline):
    row_class = role.LineOracle if audit else role.FrozenRows
    models = {m:{} for m in MODELS}
    for c in original.CLASSES:
        profile = fit['models'][c]
        broad = role.RoleRows(row_class(snapshot),saved[c])
        full = row_class(profile)
        if audit:
            role.audit_fit(snapshot,profile,broad,saved[c])
        laws = {
            role.ROLE:broad,
            prior.ONSET:prior.HybridRows(full,broad),
            prior.CONT:prior.HybridRows(broad,full),
            CHOICE:FactorRows(broad,full,broad,audit),
            STOPPING:FactorRows(broad,broad,full,audit),
        }
        for m,law in laws.items():
            if audit:
                engine,kernel = role.audit_engine(law,deadline)
            else:
                engine = role.sampler(law)
                kernel = role.spelling.kernel(engine)
            models[m][c] = law,engine,kernel
    return models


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
    rng = np.random.Generator(np.random.PCG64(1331000))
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
    effects = list(summary['choice_minus_stopping'].values())
    assert len(effects)==2
    if all(r['mean']>.15 and r['low']>0 for r in effects):
        return 'DETAILED_SIGN_CHOICE_ADVANTAGE'
    if all(r['mean']<-.15 and r['high']<0 for r in effects):
        return 'DETAILED_STOPPING_ADVANTAGE'
    if all(r['low']>=-.15 and r['high']<=.15 for r in effects):
        return 'WITHIN_CHOICE_STOPPING_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, split, folds, fitting, deadline, budget):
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
    assert enlarged['outcome']=='SAME_FACE_ADDITION_INCREASES_CONTINUATION' and selection==enlarged['selection']
    bundle = read(original.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    alphabet = bundle['models'][IT][0]['global_snapshot']['alphabet']
    priors,engines = [],[]
    for j in range(5):
        old = [r for r in shared if r['fold']!=j]
        new = [r for r in added if r['fold']!=j]
        assert {r['group'] for r in new} <= set(fitting[IT][str(j)])
        assert addition.exposure(old)==enlarged['fit_exposure'][str(j)]['common']
        assert addition.exposure(new)==enlarged['fit_exposure'][str(j)]['enlarged']
        snap,fit = common.class_fit(new,alphabet,labels,audit)
        priors.append(fit['prior_A_exact'])
        engines.append(prepare(snap,fit,enlarged['weights'][str(j)],audit,deadline))
        budget()
    assert priors==enlarged['priors']
    cells = {v:score([p[i] for p in pairs],engines,priors,audit,budget) for i,v in enumerate(VIEWS)}
    groups = []
    for old in enlarged['groups']:
        g = old['group']
        entries = {v:cells[v][g] for v in VIEWS}
        for v,r in entries.items():
            ref = old['cells'][v]
            assert all(r[k]==ref[k] for k in ('lines','glyphs','fold'))
            assert abs(r['contrasts']['continuation_minus_onset']-ref['continuation_minus_onset_bits'])/r['lines']<1e-8
        groups.append(dict(group=g,cells=entries))
    assert len(groups)==43
    draws = summarize(groups,audit)
    return dict(outcome=decide(draws['summary']),support=matching['support'],
                summaries=draws['summary'],groups=groups,draws=draws)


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
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'sign choice versus stopping')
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
