"""Integrate all tail word counts under one shared leaf count law."""

from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import count_hidden as gamma
from tools import E1180_oracle as gamma_audit, E1182 as base, E1192 as address, E1194 as archive, E1204 as spaces

OUT = 'results/E1205'
LOG2 = math.log(2)
CONTRASTS = {'age_minus_full_hidden_counts': (2, 1, 'hidden'), 'age_minus_sep_hidden_counts': (2, 0, 'hidden'),
             'age_minus_full_known_counts': (2, 1, 'known'), 'age_minus_full_count_posterior': (2, 1, 'posterior')}


def spectrum_forward(continuing, stopping):
    n, models, cap = continuing.shape
    cap = min(n, cap)
    states = np.zeros((models, n + 1, cap))
    states[:, 0, 0] = 1
    scales = np.zeros(models)
    for i in range(n):
        waiting = states[:, :i + 1].copy()
        states.fill(0)
        states[:, :i + 1, 1:] = waiting[:, :, :-1] * continuing[i, :, None, :cap - 1]
        states[:, 1:i + 2, 0] = np.einsum('mka,ma->mk', waiting, stopping[i, :, :cap])
        peak = states.max(axis=(1, 2))
        assert np.all(peak > 0)
        states /= peak[:, None, None]
        scales += np.log(peak)
    with np.errstate(divide='ignore'):
        return scales[:, None] + np.log(states[:, :, 0])


def spectrum_backward(continuing, stopping):
    n, models, cap = continuing.shape
    cap = min(n, cap)
    future = np.zeros((models, n + 1, cap))
    future[:, 0, 0] = 1
    scales = np.zeros(models)
    for i in range(n - 1, -1, -1):
        current = np.zeros_like(future)
        waiting = n - i
        current[:, 1:waiting + 1] = future[:, :waiting, :1] * stopping[i, :, None, :cap]
        current[:, :waiting, :-1] += future[:, :waiting, 1:] * continuing[i, :, None, :cap - 1]
        peak = current.max(axis=(1, 2))
        assert np.all(peak > 0)
        future = current / peak[:, None, None]
        scales += np.log(peak)
    with np.errstate(divide='ignore'):
        return scales[:, None] + np.log(future[:, :, 0])


def gamma_group(spectra, mu, audit, budget):
    engine = gamma_audit if audit else gamma
    factorial = {n: [math.lgamma(i + 1) for i in range(n)] for n in {len(s[0]) - 2 for s in spectra}}
    result = []
    for m in range(len(spectra[0])):
        coeffs = [(s[m, 2:] - factorial[len(s[m]) - 2]).tolist() for s in spectra]
        result.append(engine.group_component(coeffs, mu, budget)['log_probability'] / LOG2)
    return result


def true_count_prior(counts, mu):
    excess = [k - 2 for k in counts]
    assert min(excess) >= 0
    s = sum(excess)
    beta = float(2 / mu)
    return (2 * math.log(beta) + math.lgamma(2 + s) - (2 + s) * math.log(beta + len(counts)) -
            math.fsum(math.lgamma(x + 1) for x in excess)) / LOG2


def evaluate(lines, original, aged, visible, view_index, audit, budget):
    records, groups, count_fits = [], [], []
    archived = {r['source_index']: r for r in visible['records']}
    assert len(archived) == len(lines)
    for fold in range(5):
        model = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        fitting = [r for r in lines if r['fold'] != fold]
        assert {r['group'] for r in fitting} == set(original['folds'][str(fold)]['groups'])
        mu = Fraction(sum(r['supplied_tail_words'] - 2 for r in fitting), len(fitting))
        assert mu > 0
        count_fits.append(dict(fold=fold, mu=str(mu), fit_lines=len(fitting)))
        queries = defaultdict(list)
        for line in lines:
            if line['fold'] == fold:
                queries[line['group']].append(line)
        for group, group_lines in sorted(queries.items()):
            spectra, queried = [], []
            for line in group_lines:
                events = line['events']
                glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
                initial = address.INDEX[events[0][0][0]]
                factors = spaces.weights(glyphs, initial, *model)
                values = (spectrum_backward if audit else spectrum_forward)(*factors)
                assert np.all(np.isneginf(values[:, 0])) and float(values.max()) <= 1e-8
                spectra.append(values)
                queried.append((line, values))
                budget()
            hidden = gamma_group(spectra, mu, audit, budget)
            original_counts, terms = [], []
            for line, values in queried:
                index = line['source_index']
                old = archived[index]
                k = line['supplied_tail_words']
                assert k == old['words'] and all(line[key] == old[key] for key in ('group', 'locus'))
                digest = hashlib.sha256(json.dumps(line['events'], separators=(',', ':')).encode('ascii')).hexdigest()
                assert digest == old['event_sha256'] and old['glyphs'] == len(line['events'])
                known = (values[:, k] / LOG2).tolist()
                assert max(abs(a - b) for a, b in zip(known, old['hidden'], strict=True)) < 2e-8
                terms.append(known)
                original_counts.append(k)
                coefficients = [[float(v) if math.isfinite(v) else None for v in row[2:]] for row in values]
                records.append(dict(source_index=index, group=group, locus=line['locus'], glyphs=len(line['events']),
                                    original_count_audit_only=k, event_sha256=digest, log_coefficients_by_count=coefficients))
            known = [math.fsum(t) for t in zip(*terms)]
            prior = true_count_prior(original_counts, mu)
            posterior = [k + prior - h for k, h in zip(known, hidden)]
            assert max(posterior) < 2e-8
            groups.append(dict(group=group, fold=fold, glyphs=sum(len(r['events']) for r in group_lines),
                               lines=len(group_lines), known=known, hidden=hidden, posterior=posterior, true_count_prior=prior))
    groups.sort(key=lambda r: r['group'])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for name, (hi, lo, field) in CONTRASTS.items():
        contrasts[name] = sampler([dict(group=r['group'], glyphs=r['glyphs'], gain_bits=r[field][hi] - r[field][lo])
                                   for r in groups], 1205000 + view_index)
    return dict(records=records, groups=groups, count_fits=count_fits, contrasts=contrasts)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1205_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        previous = base.load(f'{OUT}/producer_complete.json')
        for path, digest in previous['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries = [], {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for i, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            lines, excluded = base.project(frame, audit)
            original, aged, visible = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198','E1204')]
            assert excluded == original['excluded'] == visible['excluded']
            result = evaluate(lines, original, aged, visible, i, audit, budget)
            result['excluded'] = excluded
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(result['records']), len(result['groups']), sum(r['glyphs'] for r in result['records'])) == expected
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                saved = base.readgz(f'{OUT}/producer/{view}.json.gz')
                for key in ('records', 'groups', 'count_fits', 'excluded'):
                    base.near(result[key], saved[key], key)
                base.near(result['contrasts'], saved['contrasts'], 'bootstrap')
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            summaries[view] = {k: r['summary'] for k, r in result['contrasts'].items()}
            budget()
        assert set(consumed) == set(allowed)
        primary = [v['age_minus_full_hidden_counts'] for v in summaries.values()]
        outcome = 'POSITION_ADVANTAGE_WITH_COUNTS_HIDDEN' if all(v['mean'] > .005 and v['low'] > 0 for v in primary) else 'MISSED'
        if audit:
            base.near(summaries, previous['summaries'], 'summaries')
            assert outcome == previous['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
