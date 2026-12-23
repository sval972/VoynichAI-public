"""Verify and partition the complete phase-matched E1596 TRAIN outputs."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import count_error_floor as model
from tools import E1596 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base = prior.base
OUT = 'results/E1597'
REG = 'data/metadata/E1597_registration.json'
PROTOCOL = 'experiments/E1597_COUNT_FLOOR_PROTOCOL.md'
CLOSURE = 'data/metadata/E1596_closure.json'
SPLIT = 'data/metadata/folio_split.json'
FOLDS = 'data/metadata/E005_development_folds.json'
SOURCES = {
    'producer': {'results/E1596/producer.json.gz':
                 '52c43d3eb88f5e38fb0af27af5efbb328bc21b2128e069e176c661718cf13ef9'},
    'auditor': {'results/E1596/auditor_candidate.json.gz':
                '5de70a26915a30d416ffc4d7e2f9e631fd1070d9101d9478fb1159ecc86a0404'},
}


def read(path, digest):
    return prior.prior.read_archive(path, digest, False)


def validate(saved, split, folds, budget):
    assert saved['outcome'] == 'UNRESOLVED_HIDDEN_SPAN_COUNT'
    rows = saved['scored']
    matched = saved['matched_spans']
    assert [dict((key, value) for key, value in r.items() if key != 'forecasts') for r in rows] == matched
    assert saved['support']['passes'] and saved['support']['dispositions'] == {
        'SCORED': len(rows), 'COUNT_NOT_AMBIGUOUS': saved['support']['original_eligible_spans'] - len(rows)}
    identities, streams, predictions = set(), {}, {}
    ranks = defaultdict(Counter)
    groups = defaultdict(set)
    windows = Counter()
    for row in rows:
        budget()
        identity, count = row['identity'], row['count']
        group, page, start, locus = (identity[key] for key in ('group', 'page', 'start', 'locus'))
        fold = row['fold']
        assert split[group]['split'] == 'train' and page in split[group]['pages'] and folds[group] == fold
        assert group not in saved['fits'][str(fold)]['groups']
        ident = locus, start, count
        assert ident not in identities and locus and type(start) is int and start > 0
        identities.add(ident)
        words, candidates, shape = row['words'], row['candidates'], row['shape']
        anchors, fingerprint = row['anchors'], row['stream_sha256']
        assert count in model.COUNTS and len(words) == count and words in candidates
        assert len(anchors) == 2 and all(type(x) is bool for x in anchors) and not all(anchors)
        assert anchors[0] == (start == 1)
        assert len(shape) == 3 and all(type(x) is int and x > 0 for x in shape)
        assert re.fullmatch('[a-f0-9]{64}', fingerprint)
        stream = ''.join(words)
        assert len(stream) == shape[0] and {len(mask) for mask in candidates} == set(model.COUNTS)
        assert len(set(map(tuple, candidates))) == len(candidates)
        assert all(''.join(mask) == stream and all(mask) for mask in candidates)
        assert streams.setdefault(fingerprint, (stream, shape, candidates)) == (stream, shape, candidates)
        assert set(row['forecasts']) == set(model.LAWS)
        windows[count] += 1
        groups[count].add(group)
        for law, forecast in row['forecasts'].items():
            probs = tuple(map(Fraction, forecast['mask_probabilities']))
            by_count = tuple(sum((p for mask, p in zip(candidates, probs, strict=True)
                                  if len(mask) == k), Fraction()) for k in model.COUNTS)
            assert min(probs) > 0 and sum(probs) == 1
            assert tuple(map(Fraction, forecast['count_probabilities'])) == by_count
            key = fold, tuple(anchors), fingerprint, law
            assert predictions.setdefault(key, probs) == probs
            correct = by_count[count-1]
            assert forecast['count_correct'] is (correct > Fraction(1, 2))
            assert forecast['count_tie'] is (correct == Fraction(1, 2))
            assert forecast['unique_correct_mask'] is (
                [i for i, p in enumerate(probs) if p == max(probs)] == [candidates.index(words)])
            for metric in ('count_correct', 'count_tie', 'unique_correct_mask'):
                ranks[count, law][metric] += forecast[metric]
    support = {str(k): dict(windows=windows[k], groups=len(groups[k])) for k in model.COUNTS}
    assert saved['support']['readiness'] == support
    assert saved['ranks'] == {str(k): {law: dict(ranks[k, law]) for law in model.LAWS}
                              for k in model.COUNTS}
    return rows, support


def evaluate(saved, split, folds, audit, budget, checkpoint):
    rows, support = validate(saved, split, folds, budget)
    checkpoint(dict(stage='INPUT_VALIDATED', support=support))
    primary = model.partition(rows, with_fold=True, audit=audit)
    secondary = model.partition(rows, with_fold=False, audit=audit)
    assert Fraction(secondary['balanced_floor']) >= Fraction(primary['balanced_floor'])
    assert secondary['pooled_minimum_errors'] >= primary['pooled_minimum_errors']
    outcome = ('EXACT_OBSERVED_COUNT_AMBIGUITY' if primary['cross_group_cells']
               else 'NO_CROSS_GROUP_COUNT_COLLISION_AT_BUDGET')
    checkpoint(dict(stage='PARTITIONS_COMPLETE', outcome=outcome,
                    floor=primary['balanced_floor'], cross_group_cells=primary['cross_group_cells']))
    return dict(outcome=outcome, support=support, primary=primary, secondary=secondary)


def fixture():
    cases = (
        ('oo', 'a', 0, 1), ('oo', 'a', 0, 2), ('oo', 'b', 0, 2),
        ('xx', 'a', 0, 1), ('xx', 'c', 1, 2),
        ('yy', 'c', 1, 1), ('zz', 'b', 0, 1), ('zz', 'a', 0, 2),
        ('zz', 'a', 0, 2), ('zz', 'a', 0, 2),
        ('ww', 'c', 1, 1), ('ww', 'c', 1, 2),
        ('vv', 'a', 0, 1),
    )
    split, folds, rows = {}, {}, []
    support, ranks = {}, {}
    for i, (word, group, fold, count) in enumerate(cases):
        page = group + 'r'
        split[group] = dict(split='train', pages=[page])
        folds[group] = fold
        p = ['2/3', '1/3'] if word != 'yy' else ['1/2', '1/2']
        row = dict(identity=dict(group=group, page=page, locus=f'{page}.{i}', start=1),
                   fold=fold, count=count, anchors=[True, False], words=[word] if count == 1 else list(word),
                   shape=[2, 2, 2], status='SCORED', stream_sha256=sha256(word.encode()).hexdigest(),
                   candidates=[[word], list(word)])
        forecasts = dict(mask_probabilities=p, count_probabilities=p, count_correct=count == 1 and word != 'yy',
                         count_tie=word == 'yy', unique_correct_mask=count == 1 and word != 'yy')
        rows.append(row | dict(forecasts={law: forecasts.copy() for law in model.LAWS}))
    for k in model.COUNTS:
        members = [r for r in rows if r['count'] == k]
        support[str(k)] = dict(windows=len(members), groups=len({r['identity']['group'] for r in members}))
        ranks[str(k)] = {law: {metric: sum(r['forecasts'][law][metric] for r in members)
                              for metric in ('count_correct', 'count_tie', 'unique_correct_mask')}
                         for law in model.LAWS}
    saved = dict(outcome='UNRESOLVED_HIDDEN_SPAN_COUNT', scored=rows, ranks=ranks,
                 matched_spans=[{k:v for k,v in r.items() if k != 'forecasts'} for r in rows],
                 fits={'0': dict(groups=['c']), '1': dict(groups=['a', 'b'])},
                 support=dict(passes=True, original_eligible_spans=len(rows) + 3,
                              dispositions=dict(SCORED=len(rows), COUNT_NOT_AMBIGUOUS=3), readiness=support))
    return saved, split, folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    path = folder + '/invented_e1596.json.gz'
    saved, split, folds = fixture()
    base.write(path, saved, True)
    try:
        for audit in (False, True):
            result = evaluate(read(path, base.sha(path)), split, folds, audit, lambda: None, lambda row: None)
            p, s = result['primary'], result['secondary']
            assert result['outcome'] == 'EXACT_OBSERVED_COUNT_AMBIGUITY'
            assert (p['mixed_cells'], p['cross_group_cells'], s['mixed_cells'], s['cross_group_cells']) == (3, 2, 4, 3)
            assert p['pooled_floor'] == '3/13' and s['pooled_floor'] == '4/13'
            assert p['balanced_floor'] == '19/72' and s['balanced_floor'] == '23/72'
            assert p['scores']['COUNT']['total'] == '13/24'
            receipt = finalize(result, audit, '0'*40, folder+'/finalizer', [], 0., 0)
        try:
            model.count_weights([r for r in saved['scored'] if r['count'] == 1])
        except ValueError:
            pass
        else:
            raise AssertionError('missing-count refusal failed')
        split['b']['split'] = 'val'
        try:
            validate(saved, split, folds, lambda: None)
        except AssertionError:
            pass
        else:
            raise AssertionError('ineligible role refusal failed')
        result = dict(status='PASS', scientific_source_reads=0, actual_gzip_adapter=True,
                      exact_pooled_and_weighted_floors=True, same_and_cross_group=True, fold_only=True,
                      tie_and_pure_error=True, missing_count_refused=True, ineligible_role_refused=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json', result)
        print(json.dumps(result | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json', dict(type=type(error).__name__, message=str(error),
                                                         scientific_source_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit') + 1]
    reg = base.load(REG)
    assert reg['sources'] == SOURCES and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, 'tools/E1597.py', 'src/statistics/count_error_floor.py'):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    allowed = SOURCES[phase]
    closure = base.load(CLOSURE)
    assert closure['audit'] == 'PASS' and closure['passes_remaining'] == 0 and closure['protected_passes'] == 0
    assert all(closure['artifacts'][p] == h for p, h in allowed.items())
    base.write(f'{OUT}/{phase}_started.json', dict(freeze_commit=freeze, sources=allowed, role='TRAIN_ONLY'))
    start, peak = time.monotonic(), 0
    consumed = []

    def budget():
        nonlocal peak
        assert time.monotonic() - start < 180, 'TIME_CAP'
        peak = max(peak, working_set())
        assert peak < 512 * 1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(prior.encode(row))
                progress.flush()
                assert progress.tell() < 4 * 1024**2

            path, digest = next(iter(allowed.items()))
            base.write(f'{OUT}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            saved = read(path, digest)
            result = evaluate(saved, base.load(SPLIT), base.load(FOLDS)['folds'], audit, budget, checkpoint)
        budget()
        print(json.dumps(finalize(result, audit, freeze, OUT, consumed, time.monotonic()-start, peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',
                   dict(error_type=type(error).__name__, error=str(error), consumed=consumed,
                        remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
