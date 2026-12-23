"""Transport frozen age-aware glyph fits under the existing E1111 authority."""

from collections import Counter, defaultdict
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1192 as address, E1194 as transport, E1198 as position

OUT = 'results/E1199'
REG = 'data/metadata/E1199_registration.json'
AUTH = 'data/metadata/E1199_standing_authority_application.json'
GRANT = transport.GRANT
ELIGIBLE = {'ZL_EVA': 307, 'IT_EVA': 668}


def check_reg():
    reg, grant = base.load(REG), base.load(GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    assert all(reg[key] == grant[key] for key in ('sources', 'groups', 'pages', 'per_study_maximum'))
    assert len(grant['sources']) == 2 and len(grant['groups']) == 17 and len(grant['pages']) == 34
    assert not {'f7', 'f57'} & set(grant['groups'])
    return reg, grant


def recover(cubes, totals):
    size = len(base.UNITS)
    assert cubes.shape == (5, len(position.AGES), size, size, size) and np.issubdtype(cubes.dtype, np.integer)
    assert np.all(cubes >= 0)
    summed = cubes.sum(axis=0)
    assert not np.any(summed % 4)
    result = summed // 4
    assert np.all(result >= cubes) and result.sum(axis=(1, 2, 3)).tolist() == totals
    return result


def frozen_models(cubes, pooled, audit):
    hybrid, full = np.array(pooled['hybrid']), np.array(pooled['full'])
    result = []
    for cube in cubes:
        sep, joint = position.fit_position(cube, hybrid, audit)
        tables = np.stack((hybrid, full, sep, joint))
        assert np.max(np.abs(tables.sum(axis=3) - 1)) < 1e-14
        result.append(tables.tolist())
    return result


def prepare(audit):
    reg, _ = check_reg()
    phase = 'auditor' if audit else 'producer'
    sources = reg['train_sources'][phase]
    base.write(f'{OUT}/model/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    start = time.monotonic()
    consumed = []

    def read(path):
        assert path in sources and path not in consumed
        consumed.append(path)
        return json.loads(transport.read_once(path, sources[path]))

    try:
        prior = read(f'results/E1194/model/{phase}.json.gz')
        closure = base.load('data/metadata/E1198_exposure_and_closure.json')
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        bundle = {}
        for view in base.VIEWS:
            packet = read(f'results/E1198/{phase}/{view}.json.gz')
            groups = {row['group'] for row in packet['rows']}
            assert groups == set(prior[view]['groups']) and not groups & {'f2', 'f7'}
            assert all(split[g]['split'] == 'train' for g in groups)
            assert all(set(packet['fits'][str(i)]['groups']) == {g for g in groups if folds[g] != i} for i in range(5))
            cubes = np.array([packet['fits'][str(i)]['counts'] for i in range(5)])
            targets = [row['events'] for row in closure[phase]['ages'][view]]
            assert targets == [sum(row['by_age'][i]['n'] for row in packet['rows']) for i in range(len(position.AGES))]
            bundle[view] = dict(events=targets, tables=frozen_models(recover(cubes, targets), prior[view], audit))
        if audit:
            old = base.load(f'{OUT}/model/producer_complete.json')
            previous = json.loads(transport.read_once(old['path'], old['sha256']))
            for view in base.VIEWS:
                assert bundle[view]['events'] == previous[view]['events']
                assert np.max(np.abs(np.array(bundle[view]['tables']) - np.array(previous[view]['tables']))) < 1e-10
        path = f'{OUT}/model/{phase}.json.gz'
        base.write(path, bundle, True)
        assert (ROOT / path).stat().st_size < 16 * 1024**2 and time.monotonic() - start < 600
        base.write(f'{OUT}/model/{phase}_complete.json', dict(status='AUDIT_PASS' if audit else 'COMPLETE', path=path,
                   sha256=base.sha(path), sources=consumed, seconds=time.monotonic() - start))
    except BaseException as error:
        base.write(f'{OUT}/model/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def positioned(words, audit):
    return [(age_index, cell) for word in words for age_index, cell in enumerate(transport.word_events(word, audit))
            if age_index < len(position.AGES)]


def evaluate(rows, tables, index, audit):
    models = np.array(tables)
    records = []
    grouped = defaultdict(list)
    for row, words in rows:
        events = positioned(words, audit)
        factors = [models[(age, slice(None), *(address.INDEX[glyph] for glyph in cell))] for age, cell in events]
        gains = {}
        for key, (hi, lo) in position.CONTRASTS.items():
            gains[key] = math.fsum((math.log2(p[hi]) - math.log2(p[lo]) if audit else math.log2(p[hi] / p[lo])) for p in factors)
        record = dict(row, glyphs=sum(map(len, words)), targets=len(events), gains=gains,
                      event_sha256=hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest())
        records.append(record)
        grouped[row['group']].append(record)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in position.CONTRASTS:
        groups = [dict(group=group, glyphs=sum(r['glyphs'] for r in rs),
                       gain_bits=math.fsum(r['gains'][key] for r in rs)) for group, rs in sorted(grouped.items())]
        contrasts[key] = dict(groups=groups, bootstrap=sampler(groups, 1199000 + index))
    return dict(records=records, contrasts=contrasts)


def readiness(rows, groups):
    support = transport.readiness(rows, groups)
    ages = Counter({g: 0 for g in groups})
    for row, words in rows:
        ages[row['group']] += sum(min(len(position.AGES), max(0, len(word) - 2)) for word in words)
    events = sum(ages.values())
    enough = sum(v >= 10 for v in ages.values())
    return dict(support, target_events=events, target_groups=enough, target_by_group=dict(ages),
                ready=support['ready'] and events >= 400 and enough >= 10)


def run(audit):
    reg, grant = check_reg()
    auth = base.load(AUTH)
    assert auth['status'] == 'APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY' and auth['not_a_new_human_reply'] is True
    assert auth['registration_sha256'] == base.sha(REG) and auth['standing_grant_sha256'] == base.sha(GRANT)
    assert all(auth[key] == grant[key] for key in ('sources', 'groups', 'pages', 'per_study_maximum'))
    phase = 'auditor' if audit else 'producer'
    model_path = f'{OUT}/model/{phase}.json.gz'
    models = json.loads(transport.read_once(model_path, auth['models'][model_path]))
    if audit:
        old = base.load(f'{OUT}/val/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/val/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/val/{phase}_started.json', dict(sources=grant['sources'], model=model_path, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, summaries, gates = [], {}, {}, {}, {}
    output_bytes = 0

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/val/{phase}/{name}.json.gz'
        if audit:
            saved = base.readgz(f'{OUT}/val/producer/{name}.json.gz')
            if 'contrasts' in result:
                base.near(result['records'], saved['records'], 'records')
                for key, entry in result['contrasts'].items():
                    original = saved['contrasts'][key]
                    base.near(entry['bootstrap'], original['bootstrap'], 'bootstrap')
                    for a, b in zip(entry['groups'], original['groups'], strict=True):
                        assert a['group'] == b['group'] and a['glyphs'] == b['glyphs']
                        assert abs(a['gain_bits'] - b['gain_bits']) < 1e-8
            else:
                assert result == saved
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        parser = transport.oracle.project if audit else transport.production.project
        for view in base.VIEWS:
            path = f'results/E1111/v1/{view}/occurrences.jsonl.gz'
            consumed.append(path)
            raw = transport.read_once(path, grant['sources'][path])
            original = parser(io.BytesIO(raw), grant, split, base.ALPHABET)
            assert len(original) == transport.EXPECTED[view][1] and {r['group'] for r in original} == set(grant['groups'])
            rows, excluded = transport.segment_rows(original, audit)
            assert len(rows) == ELIGIBLE[view]
            prepared[view] = rows
            gates[view] = readiness(rows, grant['groups'])
            output(f'{view}_readiness', dict(original_lines=len(original), excluded=excluded, support=gates[view],
                                             admitted=[row for row, _ in rows]))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], models[view]['tables'], index, audit)
                assert sum(r['targets'] for r in result['records']) == gates[view]['target_events']
                output(view, result)
                summaries[view] = {key: e['bootstrap']['summary'] for key, e in result['contrasts'].items()}
            outcome = position.decision(summaries)
        if audit:
            base.near(summaries, old['summaries'], 'summaries')
            assert outcome == old['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       supports=gates, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/val/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'supports')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/val/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   consumed=consumed, remaining_passes_retired=True, outputs=outputs))
        raise


if __name__ == '__main__':
    (prepare if '--prepare' in sys.argv else run)('--audit' in sys.argv)
