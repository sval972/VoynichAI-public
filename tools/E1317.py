"""Test a Currier-annotation cohort on the fixed shape-conditional spelling laws."""

from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1316 as previous

io = previous.io
OUT = 'results/E1317'
REG = 'data/metadata/E1317_registration.json'
META = 'results/E1142/v1/metadata_frame.json'
VIEWS = previous.VIEWS
CONTRASTS = (('leaf', 'annotated'), ('annotated', 'common'), ('leaf', 'common'))


def annotate(view, groups, frame, split):
    assert frame['passes'] is True
    source = view.split('_')[0]
    rows = [r for r in frame['joins'] if r['view'] == view]
    assert len({r['source_index'] for r in rows}) == len({r['locus'] for r in rows}) == len(rows)
    by_group = defaultdict(list)
    for row in rows:
        assert split[row['group']]['split'] == 'train' and row['page'] in split[row['group']]['pages']
        by_group[row['group']].append(row)
    assert set(by_group) == {g['group'] for g in groups}
    tagged = []
    for group in groups:
        name = group['group']
        known = frame['classification'][f'{source}:{name}']
        label = frame['teachers'][source][name]
        assert known['source'] == source and known['group'] == name and known['teacher'] == label
        assert len(by_group[name]) == group['lines'] and all(r['fold'] == group['fold'] for r in by_group[name])
        assert label in (None, 'A', 'B')
        if label is not None:
            assert known['reason'] == 'ALL_KNOWN_SAME' and known['L_codes'] == [label]
            assert known['L_states'] == {'known': known['records']}
        else:
            assert known['reason'] == 'UNKNOWN_OR_MIXED'
        tagged.append(dict(group, annotation=label, cell=label or 'singleton/'+name))
    assert (len(rows), len(tagged)) == previous.EXPECTED[view]
    return tagged


def partition(groups):
    cells = defaultdict(list)
    for row in groups:
        cells[row['fold'], row['cell']].append(row)
    return {key: sorted(rows, key=lambda r: r['group']) for key, rows in sorted(cells.items())}


def readiness(groups):
    cells = partition(groups)
    shared = {key: rows for key, rows in cells.items() if key[1] in ('A', 'B') and len(rows) > 1}
    shared_groups = sum(map(len, shared.values()))
    shared_folds = len({fold for fold, _ in shared})
    labels = Counter(r['annotation'] or 'UNKNOWN' for r in groups)
    return dict(groups=len(groups), annotations=dict(labels), cells={f'{f}/{c}':len(rs) for (f,c),rs in cells.items()},
                shared_groups=shared_groups, shared_folds=shared_folds,
                passes=shared_groups >= 10 and shared_folds >= 3)


def fold_density(groups, prior, role, audit):
    score = previous.oracle.fold_score if audit else previous.cohort.fold_score
    rows = [dict(row, class_log_sums=row[role], common_count_log_probability=0.) for row in groups]
    return score(rows, prior)


def contrast(groups, priors, audit):
    by = partition(groups)
    folds = {f: [r for (k, _), rows in by.items() if k == f for r in rows] for f in range(5)}
    complete = {}
    for role in ('spelling', 'lengths'):
        density = {}
        for fold, rows in folds.items():
            p = priors[str(fold)]
            assert 0 < Fraction(p) < 1
            common = fold_density(rows, p, role, audit)
            cells = [rs for (f, _), rs in by.items() if f == fold]
            annotated = fsum(fold_density(rs, p, role, audit)['cohort_log_probability'] for rs in cells)
            density[fold] = dict(leaf=common['group_log_probability'], annotated=annotated,
                                 common=common['cohort_log_probability'])
        complete[role] = density
    words = sum(r['observed_words'] for r in groups)
    conditional = {str(f): {k: complete['spelling'][f][k]-complete['lengths'][f][k]
                            for k in ('leaf', 'annotated', 'common')} for f in folds}
    assert all(lp <= 1e-8 for values in conditional.values() for lp in values.values())
    gains = {a+'_'+b: fsum(values[a]-values[b] for values in conditional.values())/(log(2)*words)
             for a, b in CONTRASTS}
    return dict(contrasts=gains, conditional_fold_logs=conditional)


def summarize(groups, priors, seed, audit):
    cells = list(partition(groups).values())
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = [rng.integers(0, len(rs), size=(2000, len(rs))).tolist() for rs in cells]
    draws = defaultdict(list)
    for j in range(2000):
        rows = [rs[k] for rs, ids in zip(cells, indices, strict=True) for k in ids[j]]
        for name, value in contrast(rows, priors, audit)['contrasts'].items():
            draws[name].append(value)
    point = contrast(groups, priors, audit)
    q = previous.oracle.quantile if audit else np.quantile
    summary = {k: dict(mean=v, low=float(q(draws[k], .025)), high=float(q(draws[k], .975)))
               for k, v in point['contrasts'].items()}
    return dict(point=point, summary=summary, indices=indices, draws=dict(draws))


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_ANNOTATED_COHORT_SUPPORT'
    residual = [s['leaf_annotated'] for s in summaries.values()]
    annotated = [s['annotated_common'] for s in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in residual):
        return 'LEAF_SPELLING_RESIDUAL'
    if all(r['mean'] < .01 and r['high'] < .01 for r in residual) and all(
            r['mean'] > .01 and r['low'] > 0 for r in annotated):
        return 'ANNOTATED_COHORT_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def run(old, frame, split, audit):
    assert old['outcome'] == 'LEAF_CONDITIONAL_SPELLING_ADVANTAGE'
    views, summaries = {}, {}
    for view in VIEWS:
        r = old['views'][view]
        groups = annotate(view, r['groups'], frame, split)
        support = readiness(groups)
        baseline = previous.contrasts(groups, r['priors'], audit)['conditional']
        assert abs(baseline-old['summaries'][view]['conditional']) < 1e-10
        views[view] = dict(groups=groups, priors=r['priors'], support=support, original_gain=baseline)
    if all(r['support']['passes'] for r in views.values()):
        for i, (view, result) in enumerate(views.items()):
            packet = summarize(result['groups'], result['priors'], 1317000+i, audit)
            assert abs(packet['summary']['leaf_common']['mean']-result['original_gain']) < 1e-10
            summaries[view] = packet['summary']
            result['bootstrap'] = packet
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = io.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('tools/', 'src/', 'tests/', 'data/metadata/', 'experiments/', 'logs/'))
        assert io.sha(path) == digest, path
    old_path = f'results/E1316/{phase}.json.gz'
    sources = reg['sources'][phase]
    assert set(sources) == {META, old_path} and reg['passes_per_file'] == dict(producer=1, auditor=1)
    if preflight:
        print(f'{phase}: exact frozen TRAIN scalars and annotation frame bound')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        prior = io.load(f'{OUT}/producer_complete.json')
        assert prior['status'] == 'COMPLETE' and prior['outputs'] == {producer_path: io.sha(producer_path)}
    io.write(f'{OUT}/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    start = time.monotonic()
    consumed = []

    def read(path):
        assert path in sources and path not in consumed
        consumed.append(path)
        blob = (ROOT/path).read_bytes()
        assert len(blob) <= 8*1024**2 and hashlib.sha256(blob).hexdigest() == sources[path]
        return json.loads(gzip.decompress(blob) if path.endswith('.gz') else blob)

    try:
        result = run(read(old_path), read(META), io.load('data/metadata/folio_split.json'), audit)
        assert set(consumed) == set(sources) and time.monotonic()-start < 300
        if audit:
            io.near(result, io.readgz(producer_path), 'annotation cohort')
        output = f'{OUT}/{phase}.json.gz'
        io.write(output, result, True)
        assert (ROOT/output).stat().st_size < 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs={output:io.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        io.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        io.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                 message=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
