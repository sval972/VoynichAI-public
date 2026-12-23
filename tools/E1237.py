"""Cross-score disputed cuts on identical glyph strings and matched TRAIN folds."""

from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1236 as masks

base, opened, address = masks.base, masks.opened, masks.address
OUT = 'results/E1237'
METRICS = ('interaction', 'zl_fit', 'it_fit')


def key(row):
    return row['page'], row['locus']


def projected(frame, audit):
    lines, excluded = base.project(frame, audit)
    raw = {row['source_index']: row for row in frame}
    for row in lines:
        text = raw[row['source_index']]['line']
        glyphs = opened.decode_stream(text.replace(' ', ''), audit)
        first = base.segment(text.split(' ', 1)[0], audit)
        assert glyphs == first + [cell[2] for cell, _, _ in row['events']]
        row['glyphs'] = [address.INDEX[g] for g in glyphs]
        row['actual_first'] = len(first)
    result = {key(row): row for row in lines}
    assert len(result) == len(lines)
    return result, excluded


def matched_lines(frames, audit):
    projected_views = [projected(frame, audit) for frame in frames]
    (left, left_excluded), (right, right_excluded) = projected_views
    pairs, dispositions = [], []
    for k in sorted(left.keys() | right.keys()):
        a, b = left.get(k), right.get(k)
        status = 'MATCHED'
        if a is None or b is None:
            status = 'MISSING_ADMITTED_WITNESS'
        elif (a['group'], a['fold']) != (b['group'], b['fold']):
            status = 'IDENTITY_MISMATCH'
        elif a['glyphs'] != b['glyphs']:
            status = 'DIFFERENT_GLYPH_STREAM'
        identity = dict(page=k[0], locus=k[1],
                        sources=[None if row is None else {f: row[f] for f in ('source_index', 'group', 'fold')}
                                 for row in (a, b)])
        if status == 'MATCHED':
            zl, it = [masks.control.word_lengths(row, audit) for row in (a, b)]
            disputed = zl != it
            status = 'DISPUTED_MASK' if disputed else 'SAME_MASK'
            pairs.append((a, b, disputed))
            identity['counts'] = [len(zl), len(it)]
        dispositions.append(dict(identity, status=status))
    disputed = [a for a, _, flag in pairs if flag]
    fit_counts = [sum(a['fold'] != fold for a, _, _ in pairs) for fold in range(5)]
    fit_disputes = [sum(a['fold'] != fold for a in disputed) for fold in range(5)]
    groups = len({a['group'] for a in disputed})
    support = dict(matched=len(pairs), disputes=len(disputed), groups=groups, fit_counts=fit_counts,
                   fit_disputes=fit_disputes,
                   passes=len(disputed) >= 30 and groups >= 10 and min(fit_counts) >= 100 and min(fit_disputes) >= 20)
    return pairs, dict(dispositions=dispositions, exclusions=[left_excluded, right_excluded], support=support)


def score_pair(a, b, model, audit):
    spectra, fixed_a = masks.unrestricted_and_fixed(a, model, audit)
    known_a, known_b = (row['supplied_tail_words']-2 for row in (a, b))
    fixed_b = masks.fixed_mask_log(b['glyphs'], masks.control.word_lengths(b, audit),
                                  model[1], model[3], base.AGE_CAP, audit)
    result = [(fixed_a-spectra[known_a])/opened.LOG2, (fixed_b-spectra[known_b])/opened.LOG2]
    assert all(math.isfinite(score) and score <= 1e-8 for score in result)
    return result


def evaluate(pairs, audit, budget):
    rows = []
    grouped = defaultdict(list)
    for fold in range(5):
        train = [(a, b) for a, b, _ in pairs if a['fold'] != fold]
        fit_groups = {a['group'] for a, _ in train}
        assert not fit_groups & {a['group'] for a, _, _ in pairs if a['fold'] == fold}
        models = [masks.refit([p[i] for p in train], audit) for i in (0, 1)]
        for a, b, flag in pairs:
            if a['fold'] != fold or not flag:
                continue
            scores = [score_pair(a, b, model, audit) for model in models]
            zl, it = [x-y for x, y in scores]
            record = dict(group=a['group'], locus=a['locus'], page=a['page'], fold=fold,
                          source_indices=[a['source_index'], b['source_index']], scores=scores,
                          counts=[a['supplied_tail_words']+1, b['supplied_tail_words']+1],
                          gains=dict(interaction=zl-it, zl_fit=zl, it_fit=it))
            rows.append(record)
            grouped[a['group']].append(record)
            budget()
    groups = [dict(group=g, lines=len(items), gains={name: math.fsum(row['gains'][name] for row in items)
                                                    for name in METRICS})
              for g, items in sorted(grouped.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['lines'], gain_bits=row['gains'][name]) for row in groups],
                               1237000) for name in METRICS}
    return dict(rows=rows, groups=groups, contrasts=contrasts)


def decision(primary):
    if primary['mean'] > .1 and primary['low'] > 0:
        return 'SOURCE_FIT_INTERACTION'
    if primary['mean'] < -.1 and primary['high'] < 0:
        return 'CROSSED_FIT_INTERACTION'
    if primary['low'] >= -.05 and primary['high'] <= .05:
        return 'PRACTICALLY_EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1237_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert not reg['archives'][phase]
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic() - start < 300

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        frames = []
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            assert path in reg['sources'] and path not in consumed
            consumed.append(path)
            frame = json.loads(opened.archive.read_once(path, reg['sources'][path]))
            base.validate_frame(frame, split, folds, base.ALPHABET)
            frames.append(frame)
        pairs, result = matched_lines(frames, audit)
        support = result['support']
        summary = {}
        if support['passes']:
            result.update(evaluate(pairs, audit, budget))
            assert len(result['rows']) == support['disputes']
            summary = {name: value['summary'] for name, value in result['contrasts'].items()}
            outcome = decision(summary['interaction'])
        else:
            outcome = 'UNASSESSABLE_PAIRED_SUPPORT'
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer/paired.json.gz'), 'paired')
            assert outcome == producer['outcome']
        path = f'{OUT}/{phase}/paired.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        assert (ROOT / path).stat().st_size <= 32*1024**2 and set(consumed) == set(reg['sources'])
        budget()
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, support=support, summary=summary,
                       seconds=time.monotonic()-start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic()-start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
