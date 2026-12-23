"""Replace common-location IT fitting lines at fixed counts and consensus labels."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1327 as common

base, archive, frames = common.base, common.archive, common.frames
cross, original, role = common.cross, common.original, common.role
ZL, IT = VIEWS = common.VIEWS
OUT = 'results/E1328'
REG = 'data/metadata/E1328_registration.json'
CLOSURES = {study:f'data/metadata/{study}_exposure_and_closure.json' for study in ('E1317','E1327')}


def phase_sources(phase):
    return {study:f'results/{study}/{phase}.json.gz' for study in CLOSURES}


def order(row):
    page,locus = cross.key(row)
    return sha256(f'E1328|{page}|{locus}'.encode()).hexdigest(),page,locus


def cell(row):
    return row['group'],row['page']


def select(shared, all_it, audit):
    known = {cross.key(r) for r in shared}
    targets = Counter(cell(r) for r in shared)
    assert len(known)==len(shared) and known <= {cross.key(r) for r in all_it}
    chosen = []
    if audit:
        ranked = sorted(all_it,key=lambda r:(cell(r),cross.key(r) in known,order(r)))
        remaining = targets.copy()
        for r in ranked:
            h = cell(r)
            if remaining[h]>0:
                chosen.append(r)
                remaining[h] -= 1
        assert not any(remaining.values())
    else:
        cells = defaultdict(lambda: ([],[]))
        for r in all_it:
            cells[cell(r)][int(cross.key(r) in known)].append(r)
        for h,n in sorted(targets.items()):
            extra,old = cells[h]
            replacements = sorted(extra,key=order)[:n]
            chosen.extend(replacements)
            chosen.extend(sorted(old,key=order)[:n-len(replacements)])
    chosen.sort(key=cross.key)
    assert Counter(cell(r) for r in chosen)==targets
    picked = {cross.key(r) for r in chosen}
    inserted = [r for r in chosen if cross.key(r) not in known]
    displaced = [r for r in sorted(shared,key=cross.key) if cross.key(r) not in picked]
    assert len(picked)==len(chosen)
    assert Counter(cell(r) for r in inserted)==Counter(cell(r) for r in displaced)
    count = len(inserted)
    groups = len({r['group'] for r in inserted})
    def identity(rows):
        return [{k:r[k] for k in ('source_index','page','locus','group','fold')} for r in rows]
    return chosen,dict(selected=identity(chosen),inserted=identity(inserted),displaced=identity(displaced),
                       substitutions=count,groups_changed=groups,faces_changed=len({cell(r) for r in inserted}),
                       passes=count>=100 and groups>=10)


def exposure(rows):
    return dict(lines=len(rows),words=sum(r['K'] for r in rows),
                glyphs=sum(len(r['line'])-r['K']+1 for r in rows),
                events=sum(len(r['line'])+1 for r in rows))


def summarize(groups, audit):
    n = len(groups)
    rng = np.random.Generator(np.random.PCG64(1328000))
    indices = rng.integers(0,n,size=(2000,n)).tolist()
    summary, draws = {},{}
    q = original.train.prior.oracle.quantile if audit else np.quantile
    for v in VIEWS:
        values = [r['changes'][v] for r in groups]
        ds = ([fsum(values[j] for j in draw)/n for draw in indices] if audit
              else np.array(values)[indices].mean(axis=1).tolist())
        counts = [r['cells'][v]['lines'] for r in groups]
        summary[v] = dict(mean=fsum(values)/n,low=float(q(ds,.025)),high=float(q(ds,.975)),
                          negative_groups=sum(p<0 for p in values),
                          pooled=fsum(x*y for x,y in zip(values,counts,strict=True))/sum(counts))
        draws[v] = ds
    return dict(summary=summary,draws=draws,indices=indices)


def decide(summary):
    effects = list(summary.values())
    assert len(effects)==2
    if all(r['mean']>.15 and r['low']>0 for r in effects):
        return 'LOCATION_SELECTION_INCREASES_CONTINUATION'
    if all(r['mean']<-.15 and r['high']<0 for r in effects):
        return 'LOCATION_SELECTION_DECREASES_CONTINUATION'
    if all(r['low']>=-.15 and r['high']<=.15 for r in effects):
        return 'WITHIN_LOCATION_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, saved, split, folds, fitting, deadline, budget):
    observations = {v:read(role.FRAME[v]) for v in VIEWS}
    for v,lines in observations.items():
        support = frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (support['lines'],support['groups'])==role.EXPECTED[v][:2]
    pairs,matching = cross.match(*(observations[v] for v in VIEWS),audit)
    assert (len(pairs),matching['support']['groups'])==(679,43)
    shared = [p[1] for p in pairs]
    chosen,selection = select(shared,observations[IT],audit)
    support = {k:selection[k] for k in ('passes','substitutions','groups_changed','faces_changed')}
    if not selection['passes']:
        return dict(outcome='UNASSESSABLE_REPLACEMENT_SUPPORT',selection=selection,support=support,summaries={})
    p = phase_sources(phase)
    teachers = common.teacher_archive(read(p['E1317']),observations)
    labels,differences = common.common_teacher(teachers,pairs)
    baseline = read(p['E1327'])
    assert baseline['outcome']=='ATTENUATED_WITHIN_MARGIN'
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
        new = [r for r in chosen if r['fold']!=j]
        assert Counter(cell(r) for r in old)==Counter(cell(r) for r in new)
        assert {r['group'] for r in new} <= set(fitting[IT][str(j)])
        snapshot,fit = common.class_fit(new,alphabet,labels,audit)
        priors.append(fit['prior_A_exact'])
        counts[str(j)] = dict(common=exposure(old),replacement=exposure(new))
        assert snapshot['total']==counts[str(j)]['replacement']['events']
        inherited = saved['weights'][str(j)] if audit else None
        models,weights[str(j)] = common.prepare(snapshot,fit,inherited,audit,deadline)
        engines.append(models)
        budget()
    assert priors==baseline['priors'][IT]
    cells = {}
    for i,v in enumerate(VIEWS):
        scores = []
        for p in pairs:
            budget()
            r = p[i]
            scores.append(cross.project_and_score(r,engines[r['fold']],audit))
        cells[v] = cross.group_totals(scores,priors,audit)
    groups = []
    for old in baseline['groups']:
        g = old['group']
        entries = {v:cells[v][g] for v in VIEWS}
        reference = {v:old['cells'][f'{IT}:{v}'] for v in VIEWS}
        assert all((r['lines'],r['glyphs'],r['fold'])==(reference[v]['lines'],reference[v]['glyphs'],
                                                      reference[v]['fold']) for v,r in entries.items())
        changes = {v:cross.rate(r)-cross.rate(reference[v]) for v,r in entries.items()}
        groups.append(dict(group=g,cells=entries,changes=changes))
    assert len(groups)==43
    draws = summarize(groups,audit)
    summary = draws['summary']
    levels = {v:fsum(cross.rate(r['cells'][v]) for r in groups)/len(groups) for v in VIEWS}
    return dict(outcome=decide(summary),support=support,summaries=summary,selection=selection,
                groups=groups,draws=draws,weights=weights,priors=priors,fit_exposure=counts,replacement_rates=levels)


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
        if result['outcome']=='UNASSESSABLE_REPLACEMENT_SUPPORT':
            assert set(consumed)==set(role.FRAME.values())
        else:
            assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'fixed-count training-location replacement')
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
