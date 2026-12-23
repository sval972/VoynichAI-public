"""Transport the frozen word-edge contrast within the standing EVA scope."""

from collections import Counter, defaultdict
import io
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1194 as transport, E1213 as edge
from tools.E1194 import base, address

OUT = 'results/E1215'
REG = 'data/metadata/E1215_registration.json'
AUTH = 'data/metadata/E1215_standing_authority_application.json'
ELIGIBLE = {'ZL_EVA': 307, 'IT_EVA': 668}
CONTRASTS = {'start_minus_end': (1, 2), 'start_minus_pooled': (1, 0), 'end_minus_pooled': (2, 0)}
SCOPE = ('sources', 'groups', 'pages', 'per_study_maximum')


def check_scope(reg, grant):
    assert all(reg[key] == grant[key] for key in SCOPE)
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert grant['per_study_maximum'] == dict(producer_passes_per_file=1, auditor_passes_per_file=1)
    assert set(grant['sources']) == {f'results/E1111/v1/{view}/occurrences.jsonl.gz' for view in base.VIEWS}
    assert len(grant['groups']) == 17 and len(grant['pages']) == 34
    assert not {'f7', 'f57'} & set(grant['groups'])
    assert grant['requires_documented_frozen_routine_test'] and grant['no_expansion_of_sources_roles_or_external_actions']


def check_reg():
    reg, grant = base.load(REG), base.load(transport.GRANT)
    check_scope(reg, grant)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    return reg, grant


def recover(cubes):
    assert cubes.shape[0] == 5 and np.issubdtype(cubes.dtype, np.integer) and np.all(cubes >= 0)
    summed = cubes.sum(axis=0)
    assert not np.any(summed % 4)
    result = summed // 4
    assert np.all(result >= cubes)
    return result


def build_model(packet, ready, interior_total, split, folds, audit):
    rows = ready['records']
    by_index = {row['source_index']: row for row in rows}
    assert len(rows) == len(by_index) == len(packet['rows'])
    for row in packet['rows']:
        prior = by_index[row['source_index']]
        assert all(prior[key] == row[key] for key in ('locus', 'group', 'glyphs', 'shifted'))
    groups = {row['group'] for row in rows}
    assert not groups & {'f2', 'f7'}
    assert all(split[r['group']]['split'] == 'train' and r['page'] in split[r['group']]['pages']
               and r['fold'] == folds[r['group']] for r in rows)
    fits = [packet['fits'][str(i)] for i in range(5)]
    for fold, fit in enumerate(fits):
        assert set(fit['groups']) == {group for group in groups if folds[group] != fold}
    pooled = np.array([fit['pooled'] for fit in fits])
    clocks = np.array([fit['counts'] for fit in fits])
    size = len(base.UNITS)
    assert pooled.shape == (5, size, size, size)
    assert clocks.shape == (5, 2, 5, size, size, size)
    assert np.array_equal(clocks[:, 0].sum(axis=1), clocks[:, 1].sum(axis=1))
    pooled_full, clocks_full = recover(pooled), recover(clocks)
    assert int(pooled_full.sum()) == interior_total
    assert np.all(clocks_full[0].sum(axis=0) <= pooled_full)
    expected = np.zeros(5, dtype=int)
    for position, length, count in ready['matched_by_position_length']:
        assert edge.matched.eligible(position, length + 1 - position)
        expected[position - 3] += count
    assert np.array_equal(clocks_full.sum(axis=(2, 3, 4)), np.stack((expected, expected)))
    assert sum(row['shifted'] for row in rows) == ready['shifted']
    for fold in range(5):
        held = [row for row in rows if row['fold'] == fold]
        glyphs = sum(row['glyphs'] for row in held)
        words = sum(row['supplied_tail_words'] for row in held)
        interior = int((pooled_full - pooled[fold]).sum())
        assert glyphs - 2 * words <= interior <= glyphs - words
        matched = int((clocks_full[0] - clocks[fold, 0]).sum())
        assert sum(row['shifted'] for row in held) <= matched <= interior
    prior = address.probability_tables(pooled_full + .5, audit)[1]
    tables = np.array([[edge.matched.position.fit_position(cube, prior, audit)[0] for cube in side]
                       for side in clocks_full])
    assert np.max(np.abs(tables.sum(axis=-1) - 1)) < 1e-14
    return dict(groups=sorted(groups), interior_events=interior_total, matched_by_position=expected.tolist(),
                prior=prior.tolist(), tables=tables.tolist())


def prepare(audit, reg):
    phase = 'auditor' if audit else 'producer'
    sources = reg['train_sources'][phase]
    base.write(f'{OUT}/model/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    consumed, outputs = [], {}
    start = time.monotonic()

    def read(path):
        assert path in sources and path not in consumed
        consumed.append(path)
        return json.loads(transport.read_once(path, sources[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        counts = base.load('data/metadata/E1193_exposure_and_closure.json')[phase]['descriptive']
        bundle = {}
        for view in base.VIEWS:
            packet = read(f'results/E1213/{phase}/{view}.json.gz')
            ready = read(f'results/E1213/{phase}/{view}_readiness.json.gz')
            bundle[view] = build_model(packet, ready, counts[view][0]['events'], split, folds, audit)
        assert set(consumed) == set(sources)
        if audit:
            producer = base.load(f'{OUT}/model/producer_complete.json')
            previous = f'{OUT}/model/producer.json.gz'
            old = json.loads(transport.read_once(previous, producer['outputs'][previous]))
            base.near(bundle, old, 'model')
        path = f'{OUT}/model/{phase}.json.gz'
        base.write(path, bundle, True)
        outputs[path] = base.sha(path)
        assert (ROOT / path).stat().st_size < 16 * 1024**2 and time.monotonic() - start < 600
        base.write(f'{OUT}/model/{phase}_complete.json', dict(status='AUDIT_PASS' if audit else 'COMPLETE',
                   outputs=outputs, consumed=consumed, seconds=time.monotonic() - start))
    except BaseException as error:
        base.write(f'{OUT}/model/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, outputs=outputs, remaining_passes_retired=True))
        raise


def targets(words, audit):
    for word in words:
        for start, cell in enumerate(transport.word_events(word, audit), 3):
            end = len(word) + 1 - start
            if start != end and edge.matched.eligible(start, end):
                yield cell, start, end


def readiness(rows, groups, audit):
    support = transport.readiness(rows, groups)
    shifted = Counter({group: 0 for group in groups})
    for row, words in rows:
        shifted[row['group']] += sum(1 for _ in targets(words, audit))
    total, enough = sum(shifted.values()), sum(value >= 10 for value in shifted.values())
    return dict(support, shifted=total, shifted_by_group=dict(shifted), shifted_groups_with_ten=enough,
                ready=support['ready'] and total >= 300 and enough >= 10)


def score_line(identity, words, prior, tables, audit):
    scores = {key: [] for key in CONTRASTS}
    shifted = 0
    for cell, start, end in targets(words, audit):
        idx = tuple(address.INDEX[glyph] for glyph in cell)
        values = prior[idx], tables[(0, start - 3, *idx)], tables[(1, end - 3, *idx)]
        for key, (hi, lo) in CONTRASTS.items():
            p, q = values[hi], values[lo]
            scores[key].append(math.log2(p) - math.log2(q) if audit else math.log2(p / q))
        shifted += 1
    return dict(identity, glyphs=sum(map(len, words)), shifted=shifted,
                gains={key: math.fsum(values) for key, values in scores.items()})


def evaluate(rows, model, index, audit):
    prior, tables = np.asarray(model['prior']), np.asarray(model['tables'])
    records, by_group = [], defaultdict(list)
    for identity, words in rows:
        row = score_line(identity, words, prior, tables, audit)
        records.append(row)
        by_group[row['group']].append(row)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in CONTRASTS:
        groups = [dict(group=g, glyphs=sum(r['glyphs'] for r in rs), shifted=sum(r['shifted'] for r in rs),
                       gain_bits=math.fsum(r['gains'][key] for r in rs)) for g, rs in sorted(by_group.items())]
        primary = [dict(group=r['group'], glyphs=r['shifted'], gain_bits=r['gain_bits']) for r in groups if r['shifted']]
        contrasts[key] = dict(groups=groups, shifted=sampler(primary, 1215000 + index),
                              all_tail=sampler(groups, 1215000 + index))
    return dict(records=records, contrasts=contrasts)


def check_application(auth, reg, grant, models):
    assert auth['status'] == 'APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY' and auth['not_a_new_human_reply'] is True
    assert all(auth[key] == reg[key] == grant[key] for key in SCOPE)
    assert auth['models'] == models and len(models) == 2


def run(audit, reg, grant):
    phase = 'auditor' if audit else 'producer'
    auth = base.load(AUTH)
    receipts = [base.load(f'{OUT}/model/{name}_complete.json') for name in ('producer', 'auditor')]
    assert [receipt['status'] for receipt in receipts] == ['COMPLETE', 'AUDIT_PASS']
    models = {path: digest for receipt in receipts for path, digest in receipt['outputs'].items()}
    check_application(auth, reg, grant, models)
    assert auth['registration_sha256'] == base.sha(REG) and auth['standing_grant_sha256'] == base.sha(transport.GRANT)
    model_path = f'{OUT}/model/{phase}.json.gz'
    bundle = json.loads(transport.read_once(model_path, models[model_path]))
    if audit:
        producer = base.load(f'{OUT}/val/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/val/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/val/{phase}_started.json', dict(sources=grant['sources'], model=model_path, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries, all_tail = [], {}, {}, {}, {}, {}
    output_bytes = 0

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/val/{phase}/{name}.json.gz'
        if audit:
            base.near(result, base.readgz(f'{OUT}/val/producer/{name}.json.gz'), name)
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        parser = transport.oracle.project if audit else transport.production.project
        for view in base.VIEWS:
            path = f'results/E1111/v1/{view}/occurrences.jsonl.gz'
            assert path not in consumed
            consumed.append(path)
            raw = transport.read_once(path, grant['sources'][path])
            original = parser(io.BytesIO(raw), grant, split, base.ALPHABET)
            assert len(original) == transport.EXPECTED[view][1] and {r['group'] for r in original} == set(grant['groups'])
            rows, excluded = transport.segment_rows(original, audit)
            assert len(rows) == ELIGIBLE[view]
            prepared[view] = rows
            gates[view] = readiness(rows, grant['groups'], audit)
            output(f'{view}_readiness', dict(original_lines=len(original), excluded=excluded, support=gates[view],
                                             admitted=[row for row, _ in rows]))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], bundle[view], index, audit)
                assert sum(row['shifted'] for row in result['records']) == gates[view]['shifted']
                output(view, result)
                summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
                all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            outcome = edge.decide(summaries).replace('_ADVANTAGE', '_TRANSPORT')
        assert set(consumed) == set(grant['sources'])
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, gates=gates, summaries=summaries,
                       all_tail=all_tail, seconds=time.monotonic() - start, consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/val/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key not in ('gates', 'outputs')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/val/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, outputs=outputs, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    reg, grant = check_reg()
    audit = '--audit' in sys.argv
    if '--prepare' in sys.argv:
        prepare(audit, reg)
    else:
        run(audit, reg, grant)
