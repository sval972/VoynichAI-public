"""Isolate glyph-specific disputed cut odds from learned word lengths."""

from collections import Counter, defaultdict
from functools import cache
import json
from math import exp, fsum, log2, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1275 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1276'
METRICS = ('word_length', 'length_count', 'word_count', 'word_odds', 'length_odds', 'count_odds')
ROLES = ('first', 'interior', 'last')


def roles(lengths):
    assert len(lengths) >= 3
    return ('first', *('interior' for _ in lengths[1:-1]), 'last')


def fit_weights(lines, audit, cap=base.AGE_CAP):
    counts = Counter()
    for row in lines:
        lengths = prior.masks.control.word_lengths(row, audit)
        assert all(1 <= n <= cap for n in lengths)
        counts.update(zip(roles(lengths), lengths, strict=True))
    return {role: [2*counts[role, n]+1 for n in range(1, cap+1)] for role in ROLES}


def coefficient(total, count, weights, audit):
    cap = len(weights['first'])
    if audit:
        # Peel off the first word, recurse over interiors, then leave one last word.
        @cache
        def suffix(n, words_left):
            if words_left == 1:
                return weights['last'][n-1] if 1 <= n <= cap else 0
            return sum(weights['interior'][j-1]*suffix(n-j, words_left-1)
                       for j in range(max(1, n-cap*(words_left-1)), min(cap, n-words_left+1)+1))

        return sum(weights['first'][j-1]*suffix(total-j, count-1) for j in range(1, min(cap, total)+1))
    # Convolve first, interior and last vectors in left-to-right order.
    mass = [1]+[0]*total
    for role in roles(range(count)):
        nxt = [0]*(total+1)
        for start, value in enumerate(mass):
            if value:
                for j, weight in enumerate(weights[role][:total-start], 1):
                    nxt[start+j] += value*weight
        mass = nxt
    return mass[total]


def mask_lengths(cuts, total):
    assert sorted(set(cuts)) == cuts and 0 < cuts[0] < cuts[-1] < total
    return [b-a for a, b in zip([0, *cuts], [*cuts, total], strict=True)]


def placement(lengths, weights, audit):
    numerator = prod(weights[role][n-1] for role, n in zip(roles(lengths), lengths, strict=True))
    normalizer = coefficient(sum(lengths), len(lengths), weights, audit)
    assert 0 < numerator <= normalizer
    return numerator, normalizer


def compare(old, total, weights, audit):
    cuts = [old['inserted'], old['omitted']]
    lengths = [mask_lengths(mask, total) for mask in cuts]
    counts = [len(ls) for ls in lengths]
    assert counts[0] == counts[1]+1 and counts == old['counts']
    uniform_counts = [prior.mask_count(total, k, base.AGE_CAP, audit) for k in counts]
    assert uniform_counts == old['count_opportunities']
    masses = old['log_mask_probability_bits']
    count_logs = [p+log2(n) for p, n in zip(masses['count'], uniform_counts, strict=True)]
    numerators, denominators = zip(*(placement(ls, weights, audit) for ls in lengths), strict=True)
    length_placement = [log2(n)-log2(d) for n, d in zip(numerators, denominators, strict=True)]
    length_joint = [p+q for p, q in zip(count_logs, length_placement, strict=True)]
    length_total = float(np.logaddexp2(*length_joint))
    assert length_total <= 1e-8
    length_probs = [exp((x-length_total)*prior.LOG2) for x in length_joint]
    assert abs(sum(length_probs)-1) < 1e-10
    count, word, length = [x[0]-x[1] for x in (masses['count'], masses['word'], length_joint)]
    count_ratio = count_logs[0]-count_logs[1]
    assert abs(count_ratio-old['metrics']['posterior_count_ratio']) < 1e-9
    assert abs(word-old['metrics']['word_odds']) < 1e-9 and abs(count-old['metrics']['count_odds']) < 1e-9
    assert abs(word-count-old['metrics']['increment']) < 1e-9
    metrics = dict(word_length=word-length, length_count=length-count, word_count=word-count,
                   word_odds=word, length_odds=length, count_odds=count)
    assert abs(metrics['word_length']+metrics['length_count']-metrics['word_count']) < 1e-9
    return dict(metrics=metrics, lengths=lengths, numerator=list(map(str, numerators)),
                denominator=list(map(str, denominators)), length_mask_bits=length_joint,
                length_placement_bits=length_placement, length_alternative_probability=length_probs)


def evaluate(result, by_group, fitting, old, audit, budget):
    weights = {}
    for fold in range(5):
        selected = [row for row in fitting if row['fold'] != fold]
        saved = old['fits'][fold]
        assert len(selected) == saved['lines'] and saved['fold'] == fold
        assert sorted({row['group'] for row in selected}) == saved['groups']
        weights[fold] = fit_weights(selected, audit)
    original = {row['locus']: row for row in old['scored']}
    assert len(original) == len(old['scored']) == result['support']['query_lines']
    scored, groups = [], defaultdict(list)
    for (fold, group), rows in sorted(by_group.items()):
        for row, query in rows:
            if query is None:
                continue
            budget()
            saved = original.pop(row['locus'])
            ident = {key: row[key] for key in ('locus', 'page', 'fold', 'group')}
            assert all(saved[key] == val for key, val in dict(ident, **query).items())
            assert group not in old['fits'][fold]['groups']
            entry = dict(ident, **query, **compare(saved, len(row['glyphs']), weights[fold], audit))
            scored.append(entry)
            groups[group].append(entry['metrics'])
    assert not original
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in METRICS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1276000)
    for key, old_key in (('word_odds', 'word_odds'), ('count_odds', 'count_odds'), ('word_count', 'increment')):
        assert abs(contrasts[key]['summary']['mean']-old['contrasts'][old_key]['summary']['mean']) < 1e-9
    descriptive = {}
    for view in base.VIEWS:
        cells = [r['metrics'] for r in scored if r['extra_view'] == view]
        item = {m+'_inserts': sum(r[m+'_odds'] > 1e-10 for r in cells) for m in ('word', 'length', 'count')}
        item['word_length_reversals'] = sum((r['word_odds'] > 1e-10 and r['length_odds'] < -1e-10) or
                                            (r['word_odds'] < -1e-10 and r['length_odds'] > 1e-10) for r in cells)
        descriptive[view] = dict(n=len(cells), **item)
    result.update(scored=scored, fits={str(k): v for k, v in weights.items()},
                  contrasts=contrasts, preference=descriptive)
    return {key: val['summary'] for key, val in contrasts.items()}


def decide(row, high, low):
    if row['mean'] > .25 and row['low'] > 0:
        return high
    if row['mean'] < -.25 and row['high'] < 0:
        return low
    if row['low'] >= -.25 and row['high'] <= .25:
        return 'SIMILAR_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, old, budget, expected=prior.EXPECTED):
    result, groups, fitting = prior.prepare([read(view) for view in base.VIEWS], audit, expected)
    saved = old['results']['paired']
    for key in ('dispositions', 'exclusions', 'support'):
        assert result[key] == saved[key], key
    summaries = evaluate(result, groups, fitting, saved, audit, budget) if result['support']['passes'] else {}
    outcome = (decide(summaries['word_length'], 'WORD_BEYOND_LENGTH', 'LENGTH_STRONGER')
               if summaries else 'UNASSESSABLE_SINGLE_CUT_SUPPORT')
    diagnostic = (decide(summaries['length_count'], 'LENGTH_OVER_UNIFORM', 'UNIFORM_OVER_LENGTH')
                  if summaries else 'NOT_SCORED')
    return dict(outcome=outcome, diagnostic=diagnostic, results={'paired': result}, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'], diagnostic=result['diagnostic'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1276_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    closure = base.load('data/metadata/E1275_exposure_and_closure.json')
    archive_path = f'results/E1275/{phase}.json.gz'
    assert reg['archives'][phase] == closure[phase]['outputs']
    assert set(reg['archives'][phase]) == {archive_path}
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        consumed.append(archive_path)
        saved = json.loads(archive.read_once(archive_path, allowed[archive_path]))
        assert saved['outcome'] == closure[phase]['outcome']
        base.near(saved['summaries'], closure[phase]['summaries'])
        result = run(audit, read, saved, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'length-matched single-cut odds')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'diagnostic', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
