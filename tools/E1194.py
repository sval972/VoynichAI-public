"""Transport the interior emission contrast under the exact standing VAL scope."""

from collections import Counter, defaultdict
import gzip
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
from src.statistics import noninitial_transport as production
from tools import E1151_oracle as oracle, E1182 as base, E1192 as address

OUT = 'results/E1194'
GRANT = 'data/metadata/standing_reused_EVA_VAL_authority_20261031.json'
REG = 'data/metadata/E1194_registration.json'
AUTH = 'data/metadata/E1194_standing_authority_application.json'
EXPECTED = {'ZL_EVA': (22792, 307), 'IT_EVA': (53168, 702)}


def recover(cubes, expected_events):
    assert cubes.shape == (5, *address.SHAPE) and np.issubdtype(cubes.dtype, np.integer)
    assert np.all(cubes >= 0) and not np.any(cubes[:, -1, -1])
    summed = cubes.sum(axis=0)
    assert not np.any(summed % 4)
    all_counts = summed // 4
    assert np.all(all_counts >= cubes) and int(all_counts.sum()) == expected_events
    return all_counts


def models(counts, audit):
    interior = counts[:-1, :-1] + .5
    tables = address.probability_tables(interior, audit)
    return dict(full=tables[2].tolist(), hybrid=tables[1].tolist())


def check_reg():
    reg = base.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('tools/', 'src/', 'tests/', 'data/metadata/', 'experiments/', 'logs/'))
        assert base.sha(path) == digest
    grant = base.load(GRANT)
    assert reg['sources'] == grant['sources'] and reg['groups'] == grant['groups'] and reg['pages'] == grant['pages']
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert len(reg['sources']) == 2 and len(grant['groups']) == 17 and len(grant['pages']) == 34
    assert not {'f7', 'f57'} & set(grant['groups'])
    return reg, grant


def read_once(path, digest, cap=64*1024**2):
    blob = (ROOT / path).read_bytes()
    assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == digest
    raw = gzip.decompress(blob)
    assert len(raw) <= cap
    return raw


def prepare(audit):
    reg, _ = check_reg()
    phase = 'auditor' if audit else 'producer'
    closure = base.load('data/metadata/E1193_exposure_and_closure.json')
    sources = closure[phase]['outputs']
    assert sources == reg['train_numeric_sources'][phase]
    base.write(f'{OUT}/model/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    consumed = []
    start = time.monotonic()
    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        bundle = {}
        for view in base.VIEWS:
            path = f'results/E1193/{phase}/{view}.json.gz'
            consumed.append(path)
            output = json.loads(read_once(path, sources[path]))
            fold_data = output['folds']
            group_set = {r['group'] for r in output['line_scores']}
            assert not group_set & {'f2', 'f7'} and all(split[g]['split'] == 'train' for g in group_set)
            assert all(set(fold_data[str(i)]['groups']) == {g for g in group_set if folds[g] != i} for i in range(5))
            cubes = np.array([fold_data[str(i)]['visits'] for i in range(5)])
            counts = recover(cubes, EXPECTED[view][0])
            assert int(counts[:-1, :-1].sum()) == closure[phase]['descriptive'][view][0]['events']
            bundle[view] = dict(groups=sorted(group_set), events=int(counts.sum()),
                                interior_events=int(counts[:-1, :-1].sum()), **models(counts, audit))
        if audit:
            previous = base.load(f'{OUT}/model/producer_complete.json')
            assert base.sha(previous['path']) == previous['sha256']
            base.near(bundle, base.readgz(previous['path']), 'model')
        path = f'{OUT}/model/{phase}.json.gz'
        base.write(path, bundle, True)
        assert time.monotonic() - start < 600 and (ROOT / path).stat().st_size < 128 * 1024**2
        base.write(f'{OUT}/model/{phase}_complete.json', dict(status='AUDIT_PASS' if audit else 'COMPLETE',
                   path=path, sha256=base.sha(path), sources=consumed, seconds=time.monotonic() - start))
    except BaseException as error:
        base.write(f'{OUT}/model/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def segment_rows(original, audit):
    supported, excluded = [], []
    for row in original:
        units = [base.segment(word, audit) for word in row['tail'].split(' ')]
        identity = {key: row[key] for key in ('source_index', 'locus', 'page', 'group', 'K',
                                             'original_derived_start', 'original_derived_end_exclusive')}
        if any(word is None for word in units):
            excluded.append(dict(identity, reason='UNSUPPORTED_UNIT_IN_KNOWN_TAIL'))
        else:
            assert len(units) == row['K'] - 1 and max(map(len, units)) < base.AGE_CAP
            supported.append((identity, units))
    return supported, excluded


def readiness(rows, original_groups):
    by_group = Counter({group: 0 for group in original_groups})
    present = set()
    for row, words in rows:
        present.add(row['group'])
        by_group[row['group']] += sum(max(0, len(word) - 2) for word in words)
    interior = sum(by_group.values())
    multi = sum(value >= 10 for value in by_group.values())
    return dict(lines=len(rows), groups=len(present), interior=interior, groups_with_ten=multi,
                interior_by_group=dict(by_group), ready=present == set(original_groups) and
                len(rows) >= 100 and interior >= 400 and multi >= 10)


def word_events(word, audit):
    if audit:
        return [tuple(word[i - 2:i + 1]) for i in range(2, len(word))]
    return list(zip(word, word[1:], word[2:]))


def evaluate(rows, tables, view_index, audit):
    full, hybrid = (np.array(tables[key]) for key in ('full', 'hybrid'))
    records = []
    grouped = defaultdict(list)
    for row, words in rows:
        events = [cell for word in words for cell in word_events(word, audit)]
        indexes = [tuple(address.INDEX[glyph] for glyph in cell) for cell in events]
        if audit:
            gains = [math.log2(full[index]) - math.log2(hybrid[index]) for index in indexes]
        else:
            gains = [math.log2(full[index] / hybrid[index]) for index in indexes]
        record = dict(row, glyphs=sum(map(len, words)), interior=len(indexes), gain_bits=math.fsum(gains),
                      event_sha256=hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest())
        records.append(record)
        grouped[row['group']].append(record)
    groups = [dict(group=group, glyphs=sum(row['glyphs'] for row in recs),
                   gain_bits=math.fsum(row['gain_bits'] for row in recs)) for group, recs in sorted(grouped.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return dict(line_scores=records, groups=groups, bootstrap=sampler(groups, 1194000 + view_index))


def run(audit):
    reg, grant = check_reg()
    auth = base.load(AUTH)
    assert auth['status'] == 'APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY'
    assert auth['standing_grant_sha256'] == base.sha(GRANT) and auth['registration_sha256'] == base.sha(REG)
    assert auth['sources'] == grant['sources'] and auth['groups'] == grant['groups'] and auth['pages'] == grant['pages']
    assert auth['per_study_maximum'] == grant['per_study_maximum'] and auth['not_a_new_human_reply'] is True
    phase = 'auditor' if audit else 'producer'
    model_path = f'{OUT}/model/{phase}.json.gz'
    model = json.loads(read_once(model_path, auth['models'][model_path]))
    if audit:
        previous = base.load(f'{OUT}/val/producer_complete.json')
        for path, digest in previous['outputs'].items():
            assert path.startswith(f'{OUT}/val/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/val/{phase}_started.json', dict(sources=grant['sources'], model=model_path,
                                                       standing_grant=GRANT, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, summaries = [], {}, {}, {}
    decoded = output_bytes = 0

    def output(name, data):
        nonlocal output_bytes
        path = f'{OUT}/val/{phase}/{name}.json.gz'
        if audit:
            saved = base.readgz(f'{OUT}/val/producer/{name}.json.gz')
            if 'bootstrap' in data:
                base.near(data['bootstrap'], saved['bootstrap'], 'bootstrap')
                for key in ('line_scores', 'groups'):
                    assert len(data[key]) == len(saved[key])
                    for current, original in zip(data[key], saved[key]):
                        assert {k: v for k, v in current.items() if k != 'gain_bits'} == {
                            k: v for k, v in original.items() if k != 'gain_bits'}
                        assert abs(current['gain_bits'] - original['gain_bits']) < 1e-8
            else:
                assert data == saved
        base.write(path, data, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        parser = oracle.project if audit else production.project
        for view in base.VIEWS:
            path = f'results/E1111/v1/{view}/occurrences.jsonl.gz'
            consumed.append(path)
            raw = read_once(path, grant['sources'][path])
            decoded += len(raw)
            original = parser(io.BytesIO(raw), grant, split, base.ALPHABET)
            assert len(original) == EXPECTED[view][1] and {r['group'] for r in original} == set(grant['groups'])
            rows, excluded = segment_rows(original, audit)
            support = readiness(rows, grant['groups'])
            prepared[view] = rows, support
            output(f'{view}_readiness', dict(original_lines=len(original), excluded=excluded, support=support,
                                             admitted=[row for row, _ in rows]))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(support['ready'] for _, support in prepared.values()):
            for index, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view][0], model[view], index, audit)
                output(view, result)
                summaries[view] = result['bootstrap']['summary']
            outcome = 'TRANSPORT' if all(s['mean'] > .005 and s['low'] > 0 for s in summaries.values()) else 'MISSED'
        if audit:
            base.near(summaries, previous['summaries'], 'summaries')
            assert outcome == previous['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       supports={view: support for view, (_, support) in prepared.items()}, outputs=outputs,
                       seconds=time.monotonic() - start, decoded_bytes=decoded, sources_consumed=consumed)
        base.write(f'{OUT}/val/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key not in ('outputs', 'supports')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/val/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), consumed=consumed, outputs=outputs, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    (prepare if '--prepare' in sys.argv else run)('--audit' in sys.argv)
