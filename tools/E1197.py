"""Evaluate a normalized compound-specific alternative to full pair rules."""

from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1192 as address, E1194 as archive

OUT = 'results/E1197'
CLOSURE = 'data/metadata/E1193_exposure_and_closure.json'
SINGLE = tuple(address.INDEX[g] for g in base.UNITS if len(g) == 1)
CONTRASTS = ('full_minus_compound', 'compound_minus_hybrid')


def compound_table(hybrid, full, single):
    output = full.copy()
    section = np.ix_(single, single, single)
    mass = full[section].sum(axis=2, keepdims=True)
    terms = hybrid[section]
    output[section] = mass * (terms / terms.sum(axis=2, keepdims=True))
    assert np.max(np.abs(output.sum(axis=2) - full.sum(axis=2))) < 1e-14
    return output


def event_indexes(line):
    return [tuple(address.INDEX[glyph] for glyph in cell) for cell, _, _ in line['events']]


def prepare(frame, packet, audit):
    lines, excluded = base.project(frame, audit)
    assert excluded == packet['excluded']
    archived = {row['source_index']: row for row in packet['line_scores']}
    assert len(archived) == len(lines)
    groups = Counter({line['group']: 0 for line in lines})
    for line in lines:
        original = archived[line['source_index']]
        assert all(original[k] == line[k] for k in ('locus', 'page', 'group', 'fold', 'supplied_tail_words'))
        encoded = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
        assert hashlib.sha256(encoded).hexdigest() == original['event_sha256']
        assert len(line['events']) == original['events']
        line['triple_single'] = sum(all(len(glyph) == 1 for glyph in cell) for cell, _, _ in line['events'])
        groups[line['group']] += line['triple_single']
    events = sum(groups.values())
    support = sum(n >= 10 for n in groups.values())
    return lines, archived, dict(events=events, groups_with_ten=support, by_group=dict(groups),
                                 ready=events >= 600 and support >= 20)


def scores(line, hybrid, full, restricted, audit):
    events = event_indexes(line)
    full_logs = [math.log2(full[i]) for i in events]
    hybrid_logs = [math.log2(hybrid[i]) for i in events]
    if audit:
        special = [math.log2(restricted[i]) for i in events]
        difference = math.fsum(f - c for f, c in zip(full_logs, special))
    else:
        terms = []
        for l, r, g in events:
            if all(i in SINGLE for i in (l, r, g)):
                p = full[l, r, g] / math.fsum(full[l, r, i] for i in SINGLE)
                q = hybrid[l, r, g] / math.fsum(hybrid[l, r, i] for i in SINGLE)
                terms.append(math.log2(p / q))
        assert len(terms) == line['triple_single']
        difference = math.fsum(terms)
    return math.fsum(full_logs), math.fsum(hybrid_logs), difference


def evaluate(lines, archived, packet, view_index, audit, budget):
    groups = defaultdict(list)
    records = []
    for fold in range(5):
        fitting = packet['folds'][str(fold)]
        query = [line for line in lines if line['fold'] == fold]
        assert not {line['group'] for line in query} & set(fitting['groups'])
        tables = np.array(fitting['tables'])
        hybrid, full = tables[1], tables[2]
        restricted = compound_table(hybrid, full, SINGLE) if audit else None
        for line in query:
            index = line['source_index']
            full_bits, hybrid_bits, loss = scores(line, hybrid, full, restricted, audit)
            original = archived[index]['glyph_logps']
            assert abs(full_bits - original[2] / math.log(2)) < 1e-9
            assert abs(hybrid_bits - original[1] / math.log(2)) < 1e-9
            row = dict(source_index=index, locus=line['locus'], group=line['group'], glyphs=len(line['events']),
                       triple_single=line['triple_single'], full=full_bits, hybrid=hybrid_bits, compound=full_bits - loss,
                       full_minus_compound=loss, compound_minus_hybrid=full_bits - hybrid_bits - loss)
            records.append(row)
            groups[line['group']].append(row)
        budget()
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for name in CONTRASTS:
        contrasts[name] = sampler([dict(group=group, glyphs=sum(row['glyphs'] for row in rows),
                                        gain_bits=math.fsum(row[name] for row in rows))
                                   for group, rows in sorted(groups.items())], 1197000 + view_index)
    group_rows = [dict(group=group, glyphs=sum(r['glyphs'] for r in rows),
                       gains={name: math.fsum(r[name] for r in rows) for name in CONTRASTS})
                  for group, rows in sorted(groups.items())]
    return dict(rows=records, contrasts=contrasts, groups=group_rows)


def decision(summaries):
    if all(v[CONTRASTS[0]]['mean'] > .005 and v[CONTRASTS[0]]['low'] > 0 for v in summaries.values()):
        return 'SINGLETON_JOINT_ADVANTAGE'
    if all(v[CONTRASTS[0]]['high'] < .005 and v[CONTRASTS[1]]['mean'] > .005 and
           v[CONTRASTS[1]]['low'] > 0 for v in summaries.values()):
        return 'COMPOUND_RULE_SUFFICIENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1197_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest
    closure = base.load(CLOSURE)
    assert reg['archives'][phase] == closure[phase]['outputs']
    if audit:
        previous = base.load(f'{OUT}/producer_complete.json')
        for path, digest in previous['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], archives=reg['archives'][phase], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            original = f'results/E1165/v1/{view}/frame.json.gz'
            fitted = f'results/E1193/{phase}/{view}.json.gz'
            consumed.append(original)
            frame = json.loads(archive.read_once(original, base.SOURCES[original]))
            base.validate_frame(frame, split, folds, base.ALPHABET)
            consumed.append(fitted)
            packet = json.loads(archive.read_once(fitted, reg['archives'][phase][fitted]))
            lines, archived, support = prepare(frame, packet, audit)
            prepared[view], gates[view] = (lines, archived, packet), support
            output(f'{view}_readiness', dict(support=support, excluded=packet['excluded']))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(g['ready'] for g in gates.values()):
            for vi, view in enumerate(base.VIEWS):
                result = evaluate(*prepared[view], vi, audit, budget)
                output(view, result)
                summaries[view] = {name: r['summary'] for name, r in result['contrasts'].items()}
                prior = closure[phase]['summaries'][view]['full_minus_hybrid']['mean']
                assert abs(math.fsum(v['mean'] for v in summaries[view].values()) - prior) < 1e-10
            outcome = decision(summaries)
        if audit:
            base.near(summaries, previous['summaries'], 'summaries')
            assert outcome == previous['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       supports=gates, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'supports')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
