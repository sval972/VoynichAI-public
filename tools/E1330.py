"""Match E1329 global event mass using only common fitting count proportions."""

from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1329 as addition

base, archive, frames = addition.base, addition.archive, addition.frames
cross, original, role, common = addition.cross, addition.original, addition.role, addition.common
VIEWS, IT = addition.VIEWS, addition.IT
OUT = 'results/E1330'
REG = 'data/metadata/E1330_registration.json'
CLOSURES = addition.CLOSURES | {'E1329':'data/metadata/E1329_exposure_and_closure.json'}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def scale(snapshot, factor, audit):
    assert factor > 0
    result = dict(snapshot, total=snapshot['total']*factor)
    for order in ('c0','c1','c2'):
        result[order] = []
        for row in snapshot[order]:
            if audit:
                counts = {k:Fraction(n*factor.numerator,factor.denominator) for k,n in row['counts'].items()}
            else:
                counts = {k:n*factor for k,n in row['counts'].items()}
            assert all(counts[k]*factor.denominator==n*factor.numerator for k,n in row['counts'].items())
            result[order].append(dict(row,counts=counts))
    return result


def summarize(groups, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(1330000))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summary, draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    for name in ('scaled_minus_common','enlarged_minus_scaled'):
        summary[name],draws[name] = {},{}
        for v in VIEWS:
            values = [r['changes'][name][v] for r in groups]
            ds = ([fsum(values[j] for j in draw)/n for draw in indices] if audit
                  else np.array(values)[indices].mean(axis=1).tolist())
            counts = [r['cells'][v]['lines'] for r in groups]
            summary[name][v] = dict(mean=fsum(values)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                                    negative_groups=sum(x<0 for x in values),
                                    pooled=fsum(x*y for x,y in zip(values,counts,strict=True))/sum(counts))
            draws[name][v] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summary):
    residual = list(summary['enlarged_minus_scaled'].values())
    scaled = list(summary['scaled_minus_common'].values())
    assert len(residual)==len(scaled)==2
    if all(r['mean']>.15 and r['low']>0 for r in residual):
        return 'DISTINCT_LINES_BEAT_MATCHED_MASS'
    if all(r['mean']>.15 and r['low']>0 for r in scaled) and all(
            r['low']>=-.15 and r['high']<=.15 for r in residual):
        return 'COUNT_SCALE_SUFFICIENT_AT_MARGIN'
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
    labels,differences = common.common_teacher(teachers,pairs)
    baseline = read(p['E1327'])
    enlarged = read(p['E1329'])
    assert baseline['outcome']=='ATTENUATED_WITHIN_MARGIN'
    assert enlarged['outcome']=='SAME_FACE_ADDITION_INCREASES_CONTINUATION' and selection==enlarged['selection']
    assert differences==baseline['support']['changed_label_groups']
    class_support,ready = common.check_common_support(pairs,labels)
    assert ready and class_support==baseline['support']['class_support']
    bundle = read(original.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    alphabet = bundle['models'][IT][0]['global_snapshot']['alphabet']
    assert all(f['global_snapshot']['alphabet']==alphabet for f in bundle['models'][IT])
    weights,priors,engines,counts = {},[],[],{}
    for j in range(5):
        old = [r for r in shared if r['fold']!=j]
        new = [r for r in added if r['fold']!=j]
        assert {r['group'] for r in old} <= set(fitting[IT][str(j)])
        prev, full = addition.exposure(old),addition.exposure(new)
        archived = enlarged['fit_exposure'][str(j)]
        assert prev==archived['common'] and full==archived['enlarged']
        factor = Fraction(full['events'],prev['events'])
        assert factor > 1
        snapshot,fit = common.class_fit(old,alphabet,labels,audit)
        assert snapshot['total']==prev['events']
        snap = scale(snapshot,factor,audit)
        assert snap['total']==full['events']
        fit['models'] = {c:scale(s,factor,audit) for c,s in fit['models'].items()}
        priors.append(fit['prior_A_exact'])
        counts[str(j)] = dict(common_events=prev['events'],enlarged_events=full['events'],factor_exact=str(factor))
        inherited = saved['weights'][str(j)] if audit else None
        models,weights[str(j)] = common.prepare(snap,fit,inherited,audit,deadline)
        engines.append(models)
        budget()
    assert priors==baseline['priors'][IT]==enlarged['priors']
    cells = {}
    for i,v in enumerate(VIEWS):
        scores = []
        for pair in pairs:
            budget()
            r = pair[i]
            scores.append(cross.project_and_score(r,engines[r['fold']],audit))
        cells[v] = cross.group_totals(scores,priors,audit)
    groups = []
    for old,big in zip(baseline['groups'],enlarged['groups'],strict=True):
        g = old['group']
        assert g==big['group']
        entries = {v:cells[v][g] for v in VIEWS}
        changes = {'scaled_minus_common':{},'enlarged_minus_scaled':{}}
        for v,r in entries.items():
            before = old['cells'][f'{IT}:{v}']
            after = big['cells'][v]
            assert all(r[k]==before[k]==after[k] for k in ('lines','glyphs','fold'))
            changes['scaled_minus_common'][v] = cross.rate(r)-cross.rate(before)
            changes['enlarged_minus_scaled'][v] = cross.rate(after)-cross.rate(r)
            assert abs(sum(c[v] for c in changes.values())-big['changes'][v])<1e-9
        groups.append(dict(group=g,cells=entries,changes=changes))
    assert len(groups)==43
    draws = summarize(groups,audit)
    summary = draws['summary']
    return dict(outcome=decide(summary),support=matching['support'],summaries=summary,
                groups=groups,draws=draws,weights=weights,priors=priors,fit_exposure=counts)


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
            base.near(result,saved,'matched fitting event mass')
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
