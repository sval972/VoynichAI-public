"""Transport the fixed one-line spelling calibration to standing reused VAL."""

from collections import defaultdict
import io as streams
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import invariant_wordshape as shape, noninitial_projection as spelling
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools import E1307 as scope, E1319 as anchor, E1150_oracle as spelling_oracle
from tools.E1124_line_oracle import LineOracle
from tools.E1128_count_oracle import CountOracle
from tools.E1155_oracle import backward

base, archive = scope.base, scope.archive
OUT = 'results/E1320'
REG = 'data/metadata/E1320_registration.json'
AUTH = 'data/metadata/E1320_standing_authority_application.json'
BUNDLE = 'results/E1151_preparation/TRAIN_models.json.gz'
FIT = 'data/metadata/E1155_preregistration.json'
CLASSES = ('A', 'B')


def frozen_inputs(phase):
    reg, grant, auth = base.load(REG), base.load(scope.transport.GRANT), base.load(AUTH)
    scope.check_scope(reg, grant, auth)
    assert auth['registration_sha256'] == base.sha(REG)
    assert auth['standing_grant_sha256'] == base.sha(scope.transport.GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    assert reg['train_bundle']['path'] == BUNDLE and reg['train_bundle']['passes_per_phase'] == 1
    return grant, dict(grant['sources'], **{BUNDLE:reg['train_bundle']['sha256']})


def engine(snapshot, kernel, audit):
    rows = LineOracle(snapshot) if audit else FrozenRows(snapshot)
    lengths = CountOracle(snapshot) if audit else ConditionalWordSampler(snapshot)
    assert list(lengths.gs) == kernel['glyphs']
    assert kernel['maximum_word_count'] == 64 and kernel['arrival_is_NOT_normalized'] is True
    return rows, lengths, kernel


def prepare_models(bundle, fitting, split, grant, audit, budget):
    assert bundle['parameter_only'] is True and bundle['protected_source_reads'] == 0
    result = {}
    for view in base.VIEWS:
        prior, models, alphabet = {}, {}, None
        rows = bundle['models'][view]
        assert [f['fold'] for f in rows] == list(range(5))
        for f in rows:
            fold = f['fold']
            assert f['newfit'] is False and f['prior_A'] == f['kernels']['prior_A']
            fit_groups = set(fitting[view][str(fold)])
            assert fit_groups and not fit_groups.intersection(grant['groups'])
            assert all(split[g]['split'] == 'train' for g in fit_groups)
            glyphs = f['global_snapshot']['alphabet']
            assert alphabet is None or alphabet == glyphs
            alphabet = glyphs
            kernels = f['kernels']['models']['FULL_PROFILE']
            models[fold] = {c:engine(f['profiles'][c], kernels[c], audit) for c in CLASSES}
            prior[str(fold)] = f['prior_A']
            budget()
        result[view] = models, prior, alphabet
    return result


def score_line(row, models, audit):
    tail, K = row['tail'], row['K']
    lengths = shape.project(tail, K)['lengths']
    assert sum(lengths) == row['observed_glyphs']
    full, shapes = {}, {}
    score = spelling_oracle.score if audit else spelling.score
    estimate = backward if audit else shape.forward
    for c, (law, length_law, kernel) in models.items():
        full[c] = score(law, kernel, tail, K)['conditional_tail_log_probability']
        shapes[c] = estimate(length_law, kernel, lengths, K)['conditional_shape_log_probability']
        assert full[c] <= shapes[c]+1e-10
    return K-1, full, shapes


def assemble(rows, models, priors, audit, budget):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    groups = []
    for name, records in sorted(by_group.items()):
        fold = scope.fit_index(name)
        records = sorted(records, key=lambda r:r['source_index'])
        saved = []
        for row in records:
            budget()
            saved.append(score_line(row, models[fold], audit))
        words = sum(x[0] for x in saved)
        full, shapes = ({c:fsum(r[i][c] for r in saved) for c in CLASSES} for i in (1, 2))
        source = records[0]
        identity = {k:source[k] for k in ('source_index', 'locus', 'page', 'group')}
        group = dict(group=name, fold=fold, lines=len(records), observed_words=words, spelling=full, lengths=shapes)
        groups.append(anchor.calibrated(group, identity, *saved[0], priors[str(fold)]))
    return groups


def delta(rows, priors, audit):
    a, b = (anchor.conditional(rows, priors, k, audit) for k in ('anchor','length'))
    words = sum(r['scored_words'] for r in rows)
    assert words > 0
    return (a-b)/(log(2)*words)


def summarize(rows, priors, seed, audit, budget):
    by = [sorted((r for r in rows if r['fold'] == f), key=lambda r:r['group']) for f in range(5)]
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = [rng.integers(0, len(rs), size=(2000, len(rs))).tolist() for rs in by]
    draws = []
    for i in range(2000):
        budget()
        sample = [rs[j] for rs, ix in zip(by, indices, strict=True) for j in ix[i]]
        draws.append(delta(sample, priors, audit))
    q = anchor.prior.oracle.quantile if audit else np.quantile
    summary = dict(mean=delta(rows, priors, audit), low=float(q(draws, .025)), high=float(q(draws, .975)))
    return dict(summary=summary, indices=indices, draws=draws)


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_ANCHOR_SUPPORT'
    if all(r['mean'] > .01 and r['low'] > 0 for r in summaries.values()):
        return 'ANCHOR_SPELLING_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in summaries.values()):
        return 'LENGTH_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, grant, split, fitting, expected_lines, budget):
    bundle = json.loads(read(BUNDLE))
    models = prepare_models(bundle, fitting, split, grant, audit, budget)
    views, summaries = {}, {}
    parser = scope.transport.oracle.project if audit else scope.transport.production.project
    for view in base.VIEWS:
        table, priors, alphabet = models[view]
        rows = parser(streams.BytesIO(read(scope.val_path(view))), grant, split, alphabet)
        assert len(rows) == expected_lines[view] and {r['group'] for r in rows} == set(grant['groups'])
        groups = assemble(rows, table, priors, audit, budget)
        views[view] = dict(groups=groups, priors=priors, support=anchor.support(groups))
    if all(v['support']['passes'] for v in views.values()):
        for i, (view, result) in enumerate(views.items()):
            result['bootstrap'] = summarize(result['groups'], result['priors'], 1320000+i, audit, budget)
            summaries[view] = result['bootstrap']['summary']
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    grant, allowed = frozen_inputs(phase)
    split = base.load(scope.SPLIT)
    assert all(split[g]['split'] == 'validation' for g in grant['groups'])
    assert set(grant['pages']) == {p for g in grant['groups'] for p in split[g]['pages']}
    if preflight:
        print(f'{phase}: exact standing ledgers, TRAIN bundle and source bindings verified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        assert old['status'] == 'COMPLETE' and old['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(path):
        budget()
        assert path in allowed and path not in consumed
        name = 'TRAIN_models' if path == BUNDLE else Path(path).parent.name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        reader = archive.read_once if path == BUNDLE else scope.transport.read_once
        return reader(path, allowed[path])

    try:
        fitting = base.load(FIT)['fit_groups']
        expected_lines = {v:scope.transport.EXPECTED[v][1] for v in base.VIEWS}
        result = run(audit, read, grant, split, fitting, expected_lines, budget)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'anchor VAL transport')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output, result, True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size <= 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs=outputs, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise SystemExit(f'{phase}: original failure preserved ({type(error).__name__})') from None


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
