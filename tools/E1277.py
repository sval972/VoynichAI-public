"""Add short gap context to the length-only cut placement baseline."""

from collections import defaultdict
from functools import cache
import json
from math import exp, fsum, log, log1p, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.boundary_masks import GraphicGaps
from tools import E1120_mask_oracle as gap_audit, E1276 as length

prior = length.prior
base, archive = prior.base, prior.archive
OUT = 'results/E1277'
METRICS = ('word_local', 'local_length', 'word_length', 'word_odds', 'local_odds', 'length_odds')
NEG_INF = float('-inf')


def stream(row):
    return tuple(prior.paired.address.STATES[i] for i in row['glyphs'])


def split_words(glyphs, lengths):
    result = []
    start = 0
    for n in lengths:
        result.append(glyphs[start:start+n])
        start += n
    assert start == len(glyphs)
    return result


def fit_gap(rows, audit):
    words = [split_words(stream(row), prior.masks.control.word_lengths(row, audit)) for row in rows]
    return gap_audit.gap_counts(words) if audit else GraphicGaps(words)


def log_gap_odds(probabilities):
    assert all(0 < p < 1 for p in probabilities)
    return [0., *(log(p)-log1p(-p) for p in probabilities), 0.]


def normalizer(n, k, weights, gaps, audit):
    cap = len(weights['first'])
    assert len(gaps) == n+1 and gaps[0] == gaps[n] == 0 and 3 <= k <= n
    roles = length.roles(range(k))
    if audit:
        @cache
        def suffix(start, rank):
            if rank == k:
                return 0. if start == n else NEG_INF
            words_left = k-rank-1
            low = max(1, n-start-cap*words_left)
            high = min(cap, n-start-words_left)
            terms = [weights[roles[rank]][j-1]+gaps[start+j]+suffix(start+j, rank+1)
                     for j in range(low, high+1)]
            return float(np.logaddexp.reduce(terms)) if terms else NEG_INF

        return suffix(0, 0)
    mass = np.full(n+1, NEG_INF)
    mass[0] = 0.
    for role in roles:
        nxt = np.full(n+1, NEG_INF)
        for j in range(1, min(cap, n)+1):
            nxt[j:] = np.logaddexp(nxt[j:], mass[:-j]+weights[role][j-1])
        mass = nxt+gaps
    return float(mass[n])


def compare(row, saved, glyphs, model, weights, audit):
    probabilities = gap_audit.gap_probabilities(model, glyphs) if audit else model.probabilities(glyphs)
    gaps = log_gap_odds(probabilities)
    logs = {r: [log(n) for n in xs] for r, xs in weights.items()}
    placements, partitions = [], []
    for mask, lengths, old_num, old_den in zip([saved['inserted'], saved['omitted']], saved['lengths'],
                                               saved['numerator'], saved['denominator'], strict=True):
        assert length.mask_lengths(mask, len(glyphs)) == lengths
        numerator, denominator = length.placement(lengths, weights, audit)
        assert str(numerator) == old_num and str(denominator) == old_den
        mass = fsum(logs[r][n-1] for r, n in zip(length.roles(lengths), lengths, strict=True))
        mass += fsum(gaps[i] for i in mask)
        denom = normalizer(len(glyphs), len(lengths), logs, gaps, audit)
        partitions.append(denom/prior.LOG2)
        placements.append((mass-denom)/prior.LOG2)
    assert all(x <= 1e-8 for x in placements)
    count_logs = [j-p for j, p in zip(saved['length_mask_bits'], saved['length_placement_bits'], strict=True)]
    joint = [p+c for p, c in zip(placements, count_logs, strict=True)]
    mass = float(np.logaddexp2(*joint))
    assert mass <= 1e-8
    p = [exp((x-mass)*prior.LOG2) for x in joint]
    assert abs(sum(p)-1) < 1e-10
    word, leng = (saved['metrics'][k] for k in ('word_odds', 'length_odds'))
    local = joint[0]-joint[1]
    metrics = dict(word_local=word-local, local_length=local-leng, word_length=word-leng,
                   word_odds=word, local_odds=local, length_odds=leng)
    assert abs(metrics['word_length']-saved['metrics']['word_length']) < 1e-9
    assert abs(metrics['word_length']-metrics['word_local']-metrics['local_length']) < 1e-9
    ident = {k: row[k] for k in ('locus', 'page', 'fold', 'group')}
    return dict(ident, extra_view=saved['extra_view'], extra_cut=saved['extra_cut'], metrics=metrics,
                insert_gap_probability=probabilities[saved['extra_cut']-1], local_placement_bits=placements,
                local_log_partitions_bits=partitions, local_mask_bits=joint, local_alternative_probability=p)


def evaluate(result, by_group, fitting, old, audit, budget):
    models, fits = {}, {}
    for fold in range(5):
        selected = [row for row in fitting if row['fold'] != fold]
        weights = length.fit_weights(selected, audit)
        assert weights == old['fits'][str(fold)]
        model = fit_gap(selected, audit)
        tally = model['total'] if audit else model.snapshot()['total']
        models[fold] = model, weights, {row['group'] for row in selected}
        fits[str(fold)] = dict(lines=len(selected), gaps=tally)
    original = {r['locus']: r for r in old['scored']}
    assert len(original) == len(old['scored']) == result['support']['query_lines']
    scored, groups = [], defaultdict(list)
    for (fold, group), rows in sorted(by_group.items()):
        model, weights, fit_groups = models[fold]
        assert group not in fit_groups
        for row, query in rows:
            if query is None:
                continue
            budget()
            saved = original.pop(row['locus'])
            assert all(saved[k] == row[k] for k in ('locus', 'page', 'fold', 'group'))
            assert all(saved[k] == val for k, val in query.items())
            entry = compare(row, saved, stream(row), model, weights, audit)
            scored.append(entry)
            groups[group].append(entry['metrics'])
    assert not original
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in METRICS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1277000)
    for key in ('word_length', 'word_odds', 'length_odds'):
        assert abs(contrasts[key]['summary']['mean']-old['contrasts'][key]['summary']['mean']) < 1e-9
    preference = {}
    for view in base.VIEWS:
        cells = [r['metrics'] for r in scored if r['extra_view'] == view]
        counts = {m+'_inserts': sum(r[m+'_odds'] > 1e-10 for r in cells) for m in ('word', 'local', 'length')}
        counts['word_local_reversals'] = sum((r['word_odds'] > 1e-10 and r['local_odds'] < -1e-10) or
                                            (r['word_odds'] < -1e-10 and r['local_odds'] > 1e-10) for r in cells)
        preference[view] = dict(n=len(cells), **counts)
    result.update(scored=scored, fits=fits, contrasts=contrasts, preference=preference)
    return {key: val['summary'] for key, val in contrasts.items()}


def run(audit, read, old, budget, expected=prior.EXPECTED):
    result, groups, fitting = prior.prepare([read(view) for view in base.VIEWS], audit, expected)
    saved = old['results']['paired']
    for key in ('dispositions', 'exclusions', 'support'):
        assert result[key] == saved[key], key
    summaries = evaluate(result, groups, fitting, saved, audit, budget) if result['support']['passes'] else {}
    outcome = (length.decide(summaries['word_local'], 'WORD_BEYOND_LOCAL', 'LOCAL_STRONGER')
               if summaries else 'UNASSESSABLE_SINGLE_CUT_SUPPORT')
    diagnostic = (length.decide(summaries['local_length'], 'LOCAL_OVER_LENGTH', 'LENGTH_OVER_LOCAL')
                  if summaries else 'NOT_SCORED')
    return dict(outcome=outcome, diagnostic=diagnostic, results={'paired': result}, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'], diagnostic=result['diagnostic'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1277_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    closure = base.load('data/metadata/E1276_exposure_and_closure.json')
    archive_path = f'results/E1276/{phase}.json.gz'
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
            base.near(result, base.readgz(producer_path), 'local-gap single-cut odds')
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
