"""Transport the word-edge context interaction under the existing EVA scope."""

from collections import defaultdict
import io
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1215 as edge, E1219 as context
from tools.E1215 import base, transport

OUT = 'results/E1220'
REG = 'data/metadata/E1220_registration.json'
AUTH = 'data/metadata/E1220_standing_authority_application.json'
EXPECTED = {'ZL_EVA': 1528, 'IT_EVA': 3262}


def check_reg():
    reg, grant = base.load(REG), base.load(transport.GRANT)
    edge.check_scope(reg, grant)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    return reg, grant


def mirrored_packet(packet, ready):
    assert packet['excluded'] == ready['excluded'] and packet['totals']['shifted'] == ready['shifted']
    fits = {key: dict(groups=fit['groups'], pooled=fit['pooled'], counts=fit['counts_end_then_start'])
            for key, fit in packet['fits'].items()}
    return dict(rows=packet['rows'], fits=fits)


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
            packet = read(f'results/E1219/{phase}/{view}.json.gz')
            ready = read(f'results/E1213/{phase}/{view}_readiness.json.gz')
            bundle[view] = edge.build_model(mirrored_packet(packet, ready), ready,
                                           counts[view][0]['events'], split, folds, audit)
        assert set(consumed) == set(sources)
        if audit:
            producer = base.load(f'{OUT}/model/producer_complete.json')
            path = f'{OUT}/model/producer.json.gz'
            old = json.loads(transport.read_once(path, producer['outputs'][path]))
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


def pair(left, reverse):
    assert left.keys() == reverse.keys()
    assert all(left[key] == value for key, value in reverse.items() if key != 'gains')
    reflected = reverse['gains']
    right = dict(gains={'grouped_minus_literal': -reflected['start_minus_end'],
                       'grouped_minus_pooled': reflected['start_minus_pooled'],
                       'literal_minus_pooled': reflected['end_minus_pooled']})
    return dict(left, gains=context.line_scores(left, right))


def evaluate(rows, left, bundle, index, audit):
    archive = {row['source_index']: row for row in left['records']}
    assert len(archive) == len(left['records']) == len(rows)
    prior, tables = np.asarray(bundle['prior']), np.asarray(bundle['tables'])
    records, by_group = [], defaultdict(list)
    for identity, words in rows:
        reverse = edge.score_line(identity, [word[::-1] for word in words], prior, tables, audit)
        row = pair(archive[identity['source_index']], reverse)
        records.append(row)
        by_group[row['group']].append(row)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in context.MEASURES:
        groups = [dict(group=group, glyphs=sum(row['glyphs'] for row in records),
                       shifted=sum(row['shifted'] for row in records),
                       gain_bits=math.fsum(row['gains'][key] for row in records)) for group, records in sorted(by_group.items())]
        primary = [dict(group=row['group'], glyphs=row['shifted'], gain_bits=row['gain_bits'])
                   for row in groups if row['shifted']]
        contrasts[key] = dict(groups=groups, shifted=sampler(primary, 1220000 + index),
                              all_tail=sampler(groups, 1220000 + index))
    old_mean = left['contrasts']['start_minus_end']['shifted']['summary']['mean']
    assert abs(contrasts['left_end_minus_start']['shifted']['summary']['mean'] + old_mean) < 1e-12
    return dict(records=records, contrasts=contrasts)


def decide(summaries):
    if all(view['interaction']['mean'] > .005 and view['interaction']['low'] > 0 for view in summaries.values()):
        return 'EDGE_REVERSAL_TRANSPORT' if context.decide(summaries) == 'EDGE_REVERSAL' else 'INTERACTION_TRANSPORT'
    return 'UNRESOLVED'


def run(audit, reg, grant):
    phase = 'auditor' if audit else 'producer'
    auth = base.load(AUTH)
    receipts = [base.load(f'{OUT}/model/{name}_complete.json') for name in ('producer', 'auditor')]
    assert [receipt['status'] for receipt in receipts] == ['COMPLETE', 'AUDIT_PASS']
    models = {path: digest for receipt in receipts for path, digest in receipt['outputs'].items()}
    edge.check_application(auth, reg, grant, models)
    assert auth['registration_sha256'] == base.sha(REG) and auth['standing_grant_sha256'] == base.sha(transport.GRANT)
    model_path = f'{OUT}/model/{phase}.json.gz'
    bundle = json.loads(transport.read_once(model_path, models[model_path]))
    numeric = reg['left_sources'][phase]
    if audit:
        producer = base.load(f'{OUT}/val/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/val/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/val/{phase}_started.json', dict(sources=grant['sources'], numeric=numeric, model=model_path, one_pass_each=True))
    start = time.monotonic()
    consumed, consumed_numeric, outputs, prepared, gates, summaries, all_tail = [], [], {}, {}, {}, {}, {}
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
            assert len(rows) == edge.ELIGIBLE[view]
            prepared[view] = rows
            gates[view] = edge.readiness(rows, grant['groups'], audit)
            assert gates[view]['shifted'] == EXPECTED[view]
            output(f'{view}_readiness', dict(original_lines=len(original), excluded=excluded, support=gates[view],
                                             admitted=[row for row, _ in rows]))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                path = f'results/E1215/val/{phase}/{view}.json.gz'
                assert path not in consumed_numeric
                consumed_numeric.append(path)
                left = json.loads(transport.read_once(path, numeric[path]))
                result = evaluate(prepared[view], left, bundle[view], index, audit)
                assert sum(row['shifted'] for row in result['records']) == gates[view]['shifted']
                output(view, result)
                summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
                all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            outcome = decide(summaries)
        assert set(consumed) == set(grant['sources'])
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, gates=gates, summaries=summaries,
                       all_tail=all_tail, seconds=time.monotonic() - start, consumed=consumed, outputs=outputs,
                       consumed_numeric=consumed_numeric, retired_numeric=sorted(set(numeric) - set(consumed_numeric)))
        base.write(f'{OUT}/val/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key not in ('gates', 'outputs', 'all_tail')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/val/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, consumed_numeric=consumed_numeric, outputs=outputs,
                   remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    reg, grant = check_reg()
    audit = '--audit' in sys.argv
    if '--prepare' in sys.argv:
        prepare(audit, reg)
    else:
        run(audit, reg, grant)
