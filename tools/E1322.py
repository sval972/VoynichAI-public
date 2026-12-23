"""Condition the original reused-VAL five-fit mixture on exact word lengths."""

from collections import defaultdict
import io as streams
import json
from math import isfinite, log
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1320 as previous, E1321 as train
from tools.E1149_oracle import TiltOracle

base, scope, archive = previous.base, previous.scope, previous.archive
BUNDLE, FIT, CLASSES = previous.BUNDLE, previous.FIT, previous.CLASSES
MODELS = train.MODELS
OUT = 'results/E1322'
REG = 'data/metadata/E1322_registration.json'
AUTH = 'data/metadata/E1322_standing_authority_application.json'
EXPECTED = {'ZL_EVA': (307, 10962, .064398754), 'IT_EVA': (702, 26562, .077148858)}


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


def prepare_fold(fold, audit):
    assert fold['newfit'] is False and fold['prior_A'] == fold['kernels']['prior_A']
    kernels = fold['kernels']['models']
    full = {c:previous.engine(fold['profiles'][c], kernels[MODELS[0]][c], audit) for c in CLASSES}
    snapshot = fold['global_snapshot']
    emission = {}
    for c in CLASSES:
        bias = fold['bias_fits'][c]
        law = TiltOracle(snapshot, bias) if audit else train.TiltRows(snapshot, bias)
        lengths, kernel = train.emission_engine(snapshot, bias, kernels[MODELS[1]][c], audit)
        emission[c] = law, lengths, kernel
    return dict(zip(MODELS, (full, emission), strict=True))


def score_row(row, engines, audit):
    spelling, lengths = {}, {}
    for fold, laws in enumerate(engines):
        spelling[str(fold)], lengths[str(fold)] = {}, {}
        for model, classes in laws.items():
            _, full, shape = previous.score_line(row, classes, audit)
            assert all(isfinite(full[c]) and isfinite(shape[c]) for c in CLASSES)
            spelling[str(fold)][model], lengths[str(fold)][model] = full, shape
    return tuple(dict(K=row['K'], component_log_probabilities=components)
                 for components in (spelling, lengths))


def group_score(spellings, lengths, folds, evaluate):
    joint, shape = (evaluate(rows, folds)['full_observed_record_log_probabilities']
                    for rows in (spellings, lengths))
    totals = {}
    for model in MODELS:
        assert joint[model] <= shape[model] + 1e-8
        totals[model] = dict(logp_spelling=joint[model], logp_lengths=shape[model],
                             logp_conditional=joint[model]-shape[model])
    gains = {k:(totals[MODELS[0]][f'logp_{k}']-totals[MODELS[1]][f'logp_{k}'])/log(2)
             for k in ('spelling', 'lengths', 'conditional')}
    assert abs(gains['spelling']-gains['lengths']-gains['conditional']) < 1e-9
    return totals, gains


def assemble(rows, engines, folds, audit, budget):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    evaluate = (scope.transport.oracle if audit else scope.transport.production).evaluate
    groups = []
    for name, records in sorted(by_group.items()):
        records.sort(key=lambda row:row['source_index'])
        scored = []
        for row in records:
            budget()
            scored.append(score_row(row, engines, audit))
        spellings, lengths = zip(*scored, strict=True)
        totals, gains = group_score(spellings, lengths, folds, evaluate)
        groups.append(dict(group=name, lines=len(records), glyphs=sum(r['observed_glyphs'] for r in records),
                           source_indices=[r['source_index'] for r in records], logs=totals, gains_bits=gains))
    return groups


def run(audit, read, grant, split, fitting, expected_lines, budget):
    bundle = json.loads(read(BUNDLE))
    assert bundle['parameter_only'] is True and bundle['protected_source_reads'] == 0
    transport = scope.transport.oracle if audit else scope.transport.production
    views, summaries = {}, {}
    for i, view in enumerate(base.VIEWS):
        folds = bundle['models'][view]
        assert [f['fold'] for f in folds] == list(range(5))
        alphabet = folds[0]['global_snapshot']['alphabet']
        engines = []
        for fold in folds:
            groups = set(fitting[view][str(fold['fold'])])
            assert groups and not groups.intersection(grant['groups'])
            assert all(split[g]['split'] == 'train' for g in groups)
            assert alphabet == fold['global_snapshot']['alphabet']
            assert fold['mu'] == fold['kernels']['mu']
            engines.append(prepare_fold(fold, audit))
            budget()
        rows = transport.project(streams.BytesIO(read(scope.val_path(view))), grant, split, alphabet)
        n, glyphs, baseline = EXPECTED[view]
        assert len(rows) == expected_lines[view] == n and sum(r['observed_glyphs'] for r in rows) == glyphs
        counts = defaultdict(int)
        for row in rows:
            counts[row['group']] += 1
        assert n >= 100 and set(counts) == set(grant['groups']) and min(counts.values()) >= 2
        scored = assemble(rows, engines, folds, audit, budget)
        bootstrap = train.summarize(scored, 1322000+i, audit)
        summary = bootstrap['summary']
        assert abs(summary['spelling']['mean']-baseline) < 1e-8
        views[view] = dict(groups=scored, bootstrap=bootstrap,
                           support=dict(lines=n, glyphs=glyphs, groups=len(scored), minimum_lines=min(counts.values())))
        summaries[view] = summary
    return dict(outcome=train.decide(summaries), views=views, summaries=summaries)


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
            base.near(result, base.readgz(producer_path), 'length-conditioned VAL transport')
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
