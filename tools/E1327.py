"""Intervene on profile fitting support while holding crossed queries fixed."""

from collections import Counter, defaultdict
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.persistent_profiles import build_profiles
from src.statistics.productive_q_words import StoppedUnits
from tools import E1326 as cross
from tools.E1142_profile_oracle import fit_components

base, archive, frames = cross.base, cross.archive, cross.frames
original, role, prior = cross.original, cross.role, cross.prior
VIEWS = cross.VIEWS
OUT = 'results/E1327'
REG = 'data/metadata/E1327_registration.json'
CLOSURES = {study:f'data/metadata/{study}_exposure_and_closure.json' for study in ('E1317','E1326')}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def teacher_archive(packet, observations):
    teachers = {}
    for v in VIEWS:
        counts = Counter((r['group'],r['fold']) for r in observations[v])
        labels = {}
        for r in packet['views'][v]['groups']:
            assert r['group'] not in labels and r['annotation'] in ('A','B',None)
            assert counts.pop((r['group'],r['fold'])) == r['lines']
            labels[r['group']] = r['annotation']
        assert not counts
        teachers[v] = labels
    return teachers


def common_teacher(teachers, pairs):
    labels = {}
    different = set()
    for a,b in pairs:
        group = a['group']
        x,y = (teachers[v][group] for v in VIEWS)
        labels[group] = x if x==y else None
        if x!=y:
            different.add(group)
    return labels,sorted(different)


def class_fit(lines, alphabet, labels, audit):
    rows = [dict(group=r['group'],original_line=r['line']) for r in lines]
    if audit:
        c0, c1, c2 = Counter(),defaultdict(Counter),defaultdict(Counter)
        for r in rows:
            text = (role.START,role.START,*r['original_line'],role.EOS)
            for a,b,u in zip(text,text[1:],text[2:]):
                c0[u] += 1
                c1[b][u] += 1
                c2[a,b][u] += 1
        snapshot = dict(alphabet=list(alphabet),forbidden_first=' ',total=sum(c0.values()),
                        c0=[dict(role='LINE',counts=dict(c0))],
                        c1=[dict(role='LINE',previous=b,counts=dict(c)) for b,c in sorted(c1.items())],
                        c2=[dict(role='LINE',context=list(h),counts=dict(c)) for h,c in sorted(c2.items())])
        fit = fit_components(snapshot,rows,labels)
    else:
        model = StoppedUnits([(r['original_line'],'LINE') for r in rows],alphabet,forbidden_first=' ')
        snapshot = json.loads(json.dumps(model.snapshot()))
        fit = build_profiles(snapshot,rows,labels)
    return snapshot,fit


def native_replay(lines, fits, teachers, allowed, audit):
    report = {}
    for fold in fits:
        j = fold['fold']
        training = [r for r in lines if r['fold']!=j]
        if {r['group'] for r in training} != set(allowed[str(j)]):
            return report,dict(fold=j,reason='NATIVE_GROUP_MEMBERSHIP')
        saved = fold['global_snapshot']
        snap, fit = class_fit(training,saved['alphabet'],teachers,audit)
        if snap!=saved or fit['models']!=fold['profiles'] or fit['prior_A_exact']!=fold['prior_A']:
            return report,dict(fold=j,reason='NATIVE_PARAMETER_PARITY',
                               global_exact=snap==saved,profiles_exact=fit['models']==fold['profiles'],
                               prior_exact=fit['prior_A_exact']==fold['prior_A'])
        report[str(j)] = dict(lines=len(training),groups=len(allowed[str(j)]),events=snap['total'])
    return report,None


def check_common_support(pairs, labels):
    counts = {}
    for j in range(5):
        support = {c:{r['group']:r['fold'] for r,_ in pairs if r['fold']!=j and labels[r['group']]==c}
                   for c in original.CLASSES}
        counts[str(j)] = {c:dict(groups=len(gs),folds=len(set(gs.values()))) for c,gs in support.items()}
    return counts,all(c['groups']>=5 and c['folds']>=3 for v in counts.values() for c in v.values())


def prepare(snapshot, fit, saved, audit, deadline):
    models = {m:{} for m in cross.MODELS}
    weights = {}
    row_class = role.LineOracle if audit else role.FrozenRows
    for c in original.CLASSES:
        profile = fit['models'][c]
        frozen = saved[c] if audit else role.role_fit(snapshot,profile,deadline)
        weights[c] = frozen
        full = row_class(profile)
        broad = role.RoleRows(row_class(snapshot),frozen)
        if audit:
            role.audit_fit(snapshot,profile,broad,frozen)
        placements = {prior.ONSET:(full,broad), prior.CONT:(broad,full)}
        for m,(onset,continuation) in placements.items():
            law = prior.HybridRows(onset,continuation)
            if audit:
                prior.check_placement(law,onset,continuation)
                engine,kernel = role.audit_engine(law,deadline)
            else:
                engine = role.sampler(law)
                kernel = role.spelling.kernel(engine)
            models[m][c] = law,engine,kernel
    return models,weights


def summarize(groups, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(1327000))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summaries,draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    for k in groups[0]['effects']:
        values = [r['effects'][k] for r in groups]
        ds = ([fsum(values[j] for j in draw)/n for draw in indices] if audit
              else np.array(values)[indices].mean(axis=1).tolist())
        summaries[k] = dict(mean=fsum(values)/n,low=float(q(ds,.025)),high=float(q(ds,.975)))
        draws[k] = ds
    return dict(summary=summaries,draws=draws,indices=indices)


def decide(summary):
    residual = [summary[k] for k in ('fit_given_zl','fit_given_it')]
    reduced = [summary[k] for k in ('reduction_zl','reduction_it')]
    survives = all(r['mean']>.15 and r['low']>0 for r in residual)
    shrinks = all(r['mean']>.15 and r['low']>0 for r in reduced)
    equivalent = all(r['low']>=-.15 and r['high']<=.15 for r in residual)
    if survives:
        return 'PARTIAL_ATTENUATION' if shrinks else 'FIT_DIFFERENCE_PERSISTS'
    if shrinks and equivalent:
        return 'ATTENUATED_WITHIN_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, saved, split, folds, fitting, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v, lines in observations.items():
        support = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (support['lines'],support['groups']) == role.EXPECTED[v][:2]
    p = phase_sources(phase)
    teachers = teacher_archive(read(p['E1317']),observations)
    bundle = read(original.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    baseline = read(p['E1326'])
    assert baseline['outcome']=='UNRESOLVED'
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert matching==baseline['matching'] and (len(pairs),matching['support']['groups'])==(679,43)
    native = {}
    for v in VIEWS:
        fit = bundle['models'][v]
        assert [f['fold'] for f in fit]==list(range(5))
        native[v], failure = native_replay(observations[v],fit,teachers[v],fitting[v],audit)
        if failure:
            return dict(outcome='UNASSESSABLE_NATIVE_REPLAY',support=matching['support'],
                        failure=dict(view=v,**failure),native=native,summaries={})
    labels,differences = common_teacher(teachers,pairs)
    support,ready = check_common_support(pairs,labels)
    support = dict(matching['support'],class_support=support,changed_label_groups=differences)
    if not ready:
        return dict(outcome='UNASSESSABLE_CLASS_SUPPORT',native=native,support=support,summaries={})
    cells,weights,priors = {},{},{}
    for i,v in enumerate(VIEWS):
        alphabet = bundle['models'][v][0]['global_snapshot']['alphabet']
        weights[v],priors[v],engines = {},[],[]
        for j in range(5):
            allowed = set(fitting[v][str(j)])
            lines = [p[i] for p in pairs if p[i]['fold']!=j]
            assert all(r['group'] in allowed for r in lines)
            snapshot,fit = class_fit(lines,alphabet,labels,audit)
            priors[v].append(fit['prior_A_exact'])
            inherited = saved['weights'][v][str(j)] if audit else None
            models,weights[v][str(j)] = prepare(snapshot,fit,inherited,audit,deadline)
            engines.append(models)
            budget()
        for k,w in enumerate(VIEWS):
            scores = []
            for p in pairs:
                budget()
                r = p[k]
                scores.append(cross.project_and_score(r,engines[r['fold']],audit))
            cells[f'{v}:{w}'] = cross.group_totals(scores,priors[v],audit)
    assert priors[VIEWS[0]]==priors[VIEWS[1]]
    order = [f'{a}:{b}' for a in VIEWS for b in VIEWS]
    groups = []
    for old in baseline['groups']:
        group = old['group']
        entries = {k:cells[k][group] for k in order}
        assert all((r['lines'],r['glyphs'],r['fold'])==(old['cells'][k]['lines'],old['cells'][k]['glyphs'],
                                                      old['cells'][k]['fold']) for k,r in entries.items())
        effects = cross.contrast(*(cross.rate(r) for r in entries.values()))
        effects['reduction_zl'] = old['effects']['fit_given_zl']-effects['fit_given_zl']
        effects['reduction_it'] = old['effects']['fit_given_it']-effects['fit_given_it']
        groups.append(dict(group=group,cells=entries,effects=effects))
    draws = summarize(groups,audit)
    summary = draws['summary']
    return dict(outcome=decide(summary),native=native,support=support,summaries=summary,
                groups=groups,draws=draws,weights=weights,priors=priors)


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
        result = run(audit,read,phase,saved,split,folds,fitting,deadline,budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'common-location profile fits')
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
