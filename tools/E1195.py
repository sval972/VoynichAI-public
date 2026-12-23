"""Match interior targets under grouped and literal EVA representations."""

from collections import Counter, defaultdict
import gzip
import hashlib
from itertools import accumulate
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1192 as address

OUT = 'results/E1195'
ALPHABETS = {'grouped': base.UNITS, 'literal': tuple(sorted(set(''.join(base.UNITS))))}
COMPOUND_LETTERS = set(''.join(unit for unit in base.UNITS if len(unit) > 1))
SHARED = tuple(sorted(unit for unit in base.UNITS if len(unit) == 1 and unit not in COMPOUND_LETTERS))


def word_triples(units, audit):
    if audit:
        offsets = list(accumulate(map(len, units)))
        return [(offsets[i] - 1, tuple(units[i - 2:i + 1])) for i in range(2, len(units))]
    result = []
    end = -1
    left = right = None
    for glyph in units:
        end += len(glyph)
        if left is not None:
            result.append((end, (left, right, glyph)))
        left, right = right, glyph
    return result


def project(frame, audit):
    lines, excluded = [], []
    for row in frame:
        identity = {k: row[k] for k in ('source_index', 'locus', 'page', 'group', 'fold')}
        if row['group'] in base.EXCLUDED_GROUPS:
            excluded.append(dict(identity, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        words = row['line'].split(' ')
        grouped = [base.segment(word, audit) for word in words]
        if any(word is None for word in grouped):
            excluded.append(dict(identity, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        all_cells = {name: [] for name in ALPHABETS}
        common = []
        for index, (compound, literal) in enumerate(zip(grouped[1:], words[1:]), start=1):
            matches = []
            for name, units in (('grouped', compound), ('literal', literal)):
                triples = word_triples(units, audit)
                all_cells[name].extend(cell for _, cell in triples)
                matches.append([(index, offset, cell) for offset, cell in triples if set(cell) <= set(SHARED)])
            assert matches[0] == matches[1]
            common.extend(matches[0])
        lines.append(dict(identity, grouped_tail=sum(map(len, grouped[1:])), all_cells=all_cells, common=common))
    return lines, excluded


def fit(lines, representation, audit):
    alphabet = ALPHABETS[representation]
    index = {unit: i for i, unit in enumerate(alphabet)}
    counts = np.zeros((len(alphabet),) * 3, dtype=int)
    if audit:
        for cell, frequency in Counter(cell for line in lines for cell in line['all_cells'][representation]).items():
            counts[tuple(index[glyph] for glyph in cell)] = frequency
    else:
        for line in lines:
            for l, r, c in line['all_cells'][representation]:
                counts[index[l], index[r], index[c]] += 1
    tables = address.probability_tables(counts + .5, audit)
    shared_indices = [index[glyph] for glyph in SHARED]
    selected = tables[[1, 2]][:, shared_indices][:, :, shared_indices][:, :, :, shared_indices]
    selected /= selected.sum(axis=3, keepdims=True)
    assert np.max(np.abs(selected.sum(axis=3) - 1)) < 1e-14
    return counts.tolist(), selected


def prepare(frame, view, audit):
    rows, excluded = project(frame, audit)
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    groups = {row['group'] for row in rows}
    assert (len(rows), len(groups), sum(row['grouped_tail'] for row in rows)) == expected
    support = Counter({group: 0 for group in groups})
    records = []
    for row in rows:
        support[row['group']] += len(row['common'])
        encoded = json.dumps(row['common'], separators=(',', ':')).encode('ascii')
        records.append(dict(**{k: v for k, v in row.items() if k not in ('all_cells', 'common')},
                            matched=len(row['common']), event_sha256=hashlib.sha256(encoded).hexdigest(),
                            grouped_interior=len(row['all_cells']['grouped']), literal_interior=len(row['all_cells']['literal'])))
    events = sum(support.values())
    groups_with_ten = sum(v >= 10 for v in support.values())
    return rows, dict(ready=events >= 600 and groups_with_ten >= 20, events=events,
                      groups_with_ten=groups_with_ten, by_group=dict(support), lines=records, excluded=excluded)


def evaluate(rows, view_index, audit, budget):
    shared_index = {glyph: i for i, glyph in enumerate(SHARED)}
    fits, scored = {}, []
    by_group = defaultdict(list)
    for fold in range(5):
        fitting = [row for row in rows if row['fold'] != fold]
        query = [row for row in rows if row['fold'] == fold]
        fit_groups = sorted({row['group'] for row in fitting})
        assert not set(fit_groups) & {row['group'] for row in query}
        models = {name: fit(fitting, name, audit) for name in ALPHABETS}
        fits[str(fold)] = dict(groups=fit_groups, counts={name: item[0] for name, item in models.items()},
                               probabilities={name: item[1].tolist() for name, item in models.items()})
        for row in query:
            events = [tuple(shared_index[glyph] for glyph in cell) for _, _, cell in row['common']]
            gains = {}
            for name, (_, table) in models.items():
                if audit:
                    gains[name] = math.fsum(math.log2(table[(1, *i)]) - math.log2(table[(0, *i)]) for i in events)
                else:
                    gains[name] = math.fsum(math.log2(table[(1, *i)] / table[(0, *i)]) for i in events)
            record = dict(source_index=row['source_index'], group=row['group'], locus=row['locus'], matched=len(events), gains=gains)
            scored.append(record)
            if events:
                by_group[row['group']].append(record)
        budget()
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for name in ALPHABETS:
        groups = [dict(group=g, glyphs=sum(row['matched'] for row in recs),
                       gain_bits=math.fsum(row['gains'][name] for row in recs)) for g, recs in sorted(by_group.items())]
        contrasts[name] = dict(groups=groups, bootstrap=sampler(groups, 1195000 + view_index))
    return dict(fits=fits, scored=scored, contrasts=contrasts)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1195_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, prepared, gates = [], {}, {}, {}, {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            saved = base.readgz(f'{OUT}/producer/{name}.json.gz')
            if 'contrasts' in result:
                base.near(result['fits'], saved['fits'], 'fits')
                base.near(result['scored'], saved['scored'], 'scored')
                for model, entry in result['contrasts'].items():
                    old = saved['contrasts'][model]
                    base.near(entry['bootstrap'], old['bootstrap'], 'bootstrap')
                    for new_group, old_group in zip(entry['groups'], old['groups'], strict=True):
                        assert new_group['group'] == old_group['group'] and new_group['glyphs'] == old_group['glyphs']
                        assert abs(new_group['gain_bits'] - old_group['gain_bits']) < 1e-8
            else:
                assert result == saved
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            source = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(source)
            blob = (ROOT / source).read_bytes()
            assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == base.SOURCES[source]
            raw = gzip.decompress(blob)
            assert len(raw) <= 64 * 1024**2
            decoded_bytes += len(raw)
            frame = json.loads(raw)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            rows, readiness = prepare(frame, view, audit)
            prepared[view] = rows
            gates[view] = {k: v for k, v in readiness.items() if k not in ('lines', 'excluded', 'by_group')}
            output(f'{view}_readiness', dict(original=original, **readiness))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(g['ready'] for g in gates.values()):
            for view_index, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], view_index, audit, budget)
                output(view, result)
                summaries[view] = {name: entry['bootstrap']['summary'] for name, entry in result['contrasts'].items()}
            criteria = [s['mean'] > .005 and s['low'] > 0 for v in summaries.values() for s in v.values()]
            outcome = 'ROBUST_ON_MATCHED_SUPPORT' if all(criteria) else 'MISSED'
        if audit:
            base.near(summaries, production['summaries'], 'summaries')
            assert outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       gates=gates, shared=list(SHARED), seconds=time.monotonic() - start, sources_consumed=consumed,
                       decoded_bytes=decoded_bytes, output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
