"""Calibrate adjacent repeats given unspaced lines and hidden counts."""

from collections import defaultdict
from fractions import Fraction
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.unspaced_repeat import audit_pairs, forward_moment
from tools import E1228 as opened
from tools.E1206 import observed_repeats
from tools.E1228 import LOG2, MODELS, archive, base, outside_posteriors, spaces

OUT = 'results/E1229'


def line_spectra(line, model, audit):
    glyphs, first = line['glyphs'], line['actual_first'] - 1
    cont, stop = spaces.weights(glyphs, 0, *model)
    opening = opened.opening_weights(glyphs, model, cont, stop, audit)
    weights = opened.segments(cont[:, 1:], stop[:, 1:], audit)
    full, repeat = (audit_pairs if audit else forward_moment)(glyphs, weights, opening)
    if audit:
        baseline, restricted = opened.suffix_spectra(weights, opening)
        np.testing.assert_allclose(full, baseline, rtol=0, atol=2e-9)
        recorded = restricted[first].T
    else:
        only_first = np.full_like(opening, -np.inf)
        only_first[first] = opening[first]
        recorded = opened.prefix_spectrum(weights, only_first)
    return full, repeat, recorded


def group_scores(records, mu, archived, audit):
    estimates = [dict() for _ in records]
    for m, name in enumerate(MODELS):
        evidence, posterior = outside_posteriors([row['spectra'][0][m] for row in records], mu, audit)
        assert math.isclose(evidence/LOG2, archived['log_evidence'][name], abs_tol=2e-8, rel_tol=0)
        for i, row in enumerate(records):
            full, repeat, recorded = (values[m] for values in row['spectra'])
            first_support = np.isfinite(recorded)
            first = np.logaddexp.reduce(posterior[i][first_support] + recorded[first_support] - full[first_support])
            base.near(float(first/LOG2), row['old']['log_recorded_first'][name], 'E1228 first cut')
            repeat_support = np.isfinite(repeat)
            assert np.all(np.isfinite(full[repeat_support]))
            average = np.exp(posterior[i][repeat_support] + repeat[repeat_support] - full[repeat_support]).sum()
            assert 0 <= average <= row['old']['glyphs'] - 2
            estimates[i][name] = float(average)
    rows = [dict({key: row['old'][key] for key in ('source_index', 'locus', 'event_sha256', 'group')},
                 observed=row['observed'], expected=expected)
            for row, expected in zip(records, estimates, strict=True)]
    totals = {name: math.fsum(row['expected'][name] for row in rows) for name in MODELS}
    return rows, dict(group=archived['group'], lines=len(rows), expected=totals,
                      observed=sum(row['observed'] for row in rows))


def evaluate(frame, original, aged, previous, opening, view_index, audit, budget):
    lines, excluded = opened.prepare(frame, previous, audit)
    assert excluded == original['excluded'] == opening['excluded']
    old_lines = {row['source_index']: row for row in opening['rows']}
    old_groups = {row['group']: row for row in opening['groups']}
    assert len(lines) == len(old_lines)
    mu = {row['fold']: Fraction(row['mu']) for row in previous['count_fits']}
    rows, groups = [], []
    for fold in range(5):
        fitted = original['folds'][str(fold)]
        training = [row for row in lines if row['fold'] != fold]
        assert set(fitted['groups']) == {row['group'] for row in training}
        assert mu[fold] == Fraction(sum(row['supplied_tail_words']-2 for row in training), len(training))
        model = spaces.frozen_models(fitted, aged['fits'][str(fold)], audit)
        queries = defaultdict(list)
        for row in lines:
            if row['fold'] != fold:
                continue
            old = old_lines[row['source_index']]
            assert all(old[key] == row[key] for key in ('locus', 'group', 'event_sha256'))
            assert old['glyphs'] == len(row['glyphs']) and old['actual_first'] == row['actual_first']
            spectra = line_spectra(row, model, audit)
            observed, tail_count = observed_repeats(row['events'], audit)
            assert tail_count == row['supplied_tail_words']
            queries[row['group']].append(dict(old=old, observed=observed, spectra=spectra))
            budget()
        for group, records in sorted(queries.items()):
            assert len(records) == old_groups[group]['lines']
            scored, summary = group_scores(records, mu[fold], old_groups[group], audit)
            rows.extend(scored)
            groups.append(summary)
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    assert len(rows) == opening['totals']['lines']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for metric in (*MODELS, 'absolute_age_minus_pooled'):
        pairs = []
        for row in groups:
            residual = {name: row['observed'] - row['expected'][name] for name in MODELS}
            gain = (abs(residual['age_sep']) - abs(residual['pooled_full'])
                    if metric == 'absolute_age_minus_pooled' else residual[metric])
            pairs.append(dict(group=row['group'], glyphs=row['lines'], gain_bits=gain))
        contrasts[metric] = sampler(pairs, 1229000 + view_index)
    totals = dict(lines=len(rows), groups=len(groups), observed=sum(row['observed'] for row in rows),
                  expected={name: math.fsum(row['expected'][name] for row in rows) for name in MODELS})
    assert totals['observed'] == (49, 110)[view_index]
    return dict(rows=rows, groups=groups, excluded=excluded, contrasts=contrasts, totals=totals)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1229_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals = [], {}, {}, {}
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
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            sealed = [read(f'results/{study}/{phase}/{view}.json.gz')
                      for study in ('E1193', 'E1198', 'E1205', 'E1228')]
            result = evaluate(frame, *sealed, index, audit, budget)
            totals[view] = result['totals']
            summaries[view] = {name: data['summary'] for name, data in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        primary = [row['age_sep'] for row in summaries.values()]
        if all(row['mean'] > .02 and row['low'] > 0 for row in primary):
            outcome = 'PERSISTENT_DEFICIT'
        elif all(row['low'] >= -.01 and row['high'] <= .01 for row in primary):
            outcome = 'CALIBRATED_REPEAT_TOTAL'
        else:
            outcome = 'UNRESOLVED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            base.near(totals, producer['totals'], 'totals')
            assert outcome == producer['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome,
                       summaries=summaries, totals=totals, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
