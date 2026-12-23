"""Score each recorded line segmentation under the sealed hidden-count laws."""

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
from src.statistics.count_hidden import convolution
from tools import E1182 as base, E1194 as archive

OUT = 'results/E1226'
MODELS = {'pooled_full': 1, 'age_sep': 2}
COMPONENTS = ('mask', 'count', 'within_count')
LOG2 = math.log(2)


def gamma_moments(mu, lines, width):
    beta = float(2 / mu)
    return np.asarray([math.lgamma(total+2) + 2*math.log(beta) - (total+2)*math.log(beta+lines)
                       for total in range(width)])


def outside_posteriors(spectra, mu, audit):
    """Return log likelihood and all one-line count marginals in natural logs."""
    coeffs = [np.asarray(line) - np.asarray([math.lgamma(i+1) for i in range(len(line))]) for line in spectra]
    if audit:
        coeffs.reverse()
    prefix = [np.zeros(1)]
    for line in coeffs:
        if audit:
            old = prefix[-1]
            result = np.full(len(old)+len(line)-1, -np.inf)
            for i, mass in enumerate(old):
                result[i:i+len(line)] = np.logaddexp(result[i:i+len(line)], line+mass)
        else:
            result = np.asarray(convolution(prefix[-1], line))
        prefix.append(result)
    moment = gamma_moments(mu, len(coeffs), len(prefix[-1]))
    evidence = float(np.logaddexp.reduce(prefix[-1] + moment))
    posterior = []
    for i in range(len(coeffs)-1, -1, -1):
        line, other = coeffs[i], prefix[i]
        if audit:
            terms = [moment[j:j+len(other)] + value for j, value in enumerate(line)]
            scores = np.array([np.logaddexp.reduce(other+term) for term in terms])
            moment = np.logaddexp.reduce(np.stack(terms), axis=0)
        else:
            a = np.arange(len(line))[:, None] + np.arange(len(other))
            terms = moment[a] + line[:, None]
            scores = np.logaddexp.reduce(other[None, :] + terms, axis=1)
            moment = np.logaddexp.reduce(terms, axis=0)
        result = scores - evidence
        assert abs(float(np.logaddexp.reduce(result))) < 1e-9
        posterior.append(result)
    assert abs(evidence - float(moment[0])) < 1e-8
    return evidence, posterior if audit else posterior[::-1]


def join(visible, hidden):
    left = {row['source_index']: row for row in visible['records']}
    right = {row['source_index']: row for row in hidden['records']}
    assert len(left) == len(visible['records']) and len(right) == len(hidden['records']) and left.keys() == right.keys()
    assert visible['excluded'] == hidden['excluded']
    groups = defaultdict(list)
    for key in sorted(left):
        a, b = left[key], right[key]
        assert all(a[field] == b[field] for field in ('locus', 'group', 'glyphs', 'event_sha256'))
        assert a['words'] == b['original_count_audit_only'] and 2 <= a['words'] <= a['glyphs']
        assert all(len(a[field]) == 3 for field in ('hidden', 'visible', 'mask'))
        coefficients = b['log_coefficients_by_count']
        assert len(coefficients) == 3 and all(len(row) == a['glyphs']-1 for row in coefficients)
        assert all(abs(estimate-actual) < 2e-8 for estimate, actual in
                   zip((row[a['words']-2]/LOG2 for row in coefficients), a['hidden'], strict=True))
        assert all(abs(v-h-m) < 2e-8 for v, h, m in zip(a['visible'], a['hidden'], a['mask'], strict=True))
        groups[a['group']].append((a, coefficients))
    return groups


def model_scores(group, records, column, mu, audit):
    spectra = [np.asarray([value if value is not None else -np.inf for value in row[column]])
               for _, row in records]
    evidence, posteriors = outside_posteriors(spectra, mu, audit)
    assert abs(evidence/LOG2 - group['hidden'][column]) < 2e-8
    known = math.fsum(row['hidden'][column] for row, _ in records)
    assert abs(known - group['known'][column]) < 2e-8
    counts = [row['words']-2 for row, _ in records]
    moment = gamma_moments(mu, len(records), sum(counts)+1)[-1]
    prior = (moment - math.fsum(math.lgamma(value+1) for value in counts)) / LOG2
    assert abs(prior - group['true_count_prior']) < 2e-8
    vector = known + prior - evidence/LOG2
    assert abs(vector - group['posterior'][column]) < 2e-8
    rows = []
    for (record, _), observed, posterior in zip(records, counts, posteriors, strict=True):
        count = float(posterior[observed] / LOG2)
        within = record['mask'][column]
        assert math.isfinite(count) and max(count, within) < 2e-8 and vector <= count + 2e-8
        rows.append(dict(count=count, within_count=within, mask=count+within,
                         log_count_probabilities=[float(x/LOG2) if math.isfinite(x) else None for x in posterior]))
    joint_mask = vector + math.fsum(row['within_count'] for row in rows)
    assert all(joint_mask <= row['mask'] + 2e-8 for row in rows)
    return rows, joint_mask


def evaluate(visible, hidden, index, audit, budget):
    groups = join(visible, hidden)
    summaries = {row['group']: row for row in hidden['groups']}
    fits = {row['fold']: Fraction(row['mu']) for row in hidden['count_fits']}
    assert len(groups) == len(summaries) == len(hidden['groups']) and groups.keys() == summaries.keys()
    rows, group_rows = [], []
    for group, pairs in sorted(groups.items()):
        summary = summaries[group]
        assert summary['lines'] == len(pairs) and summary['glyphs'] == sum(row['glyphs'] for row, _ in pairs)
        fits_for_group = {model: model_scores(summary, pairs, column, fits[summary['fold']], audit)
                          for model, column in MODELS.items()}
        local = []
        for i, (record, _) in enumerate(pairs):
            model = {key: value[0][i] for key, value in fits_for_group.items()}
            gains = {key: model['age_sep'][key] - model['pooled_full'][key] for key in COMPONENTS}
            assert abs(gains['mask'] - gains['count'] - gains['within_count']) < 1e-10
            local.append(dict({field: record[field] for field in ('source_index', 'locus', 'group', 'glyphs',
                                                                 'words', 'event_sha256')},
                              scores=model, gains=gains))
        rows.extend(local)
        group_rows.append(dict(group=group, lines=len(local), glyphs=summary['glyphs'],
                               joint_mask={key: value[1] for key, value in fits_for_group.items()},
                               gains={key: math.fsum(row['gains'][key] for row in local) for key in COMPONENTS}))
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in COMPONENTS:
        contrasts[key] = {unit: sampler([dict(group=row['group'], glyphs=row[unit], gain_bits=row['gains'][key])
                                        for row in group_rows], 1226000 + index) for unit in ('lines', 'glyphs')}
    absolute = {}
    for model in MODELS:
        logs = [row['scores'][model]['mask'] for row in rows]
        absolute[model] = dict(median_mask_probability=float(np.median(np.exp2(logs))),
                               majority=sum(value > -1 for value in logs), lines=len(logs))
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    return dict(rows=rows, groups=group_rows, contrasts=contrasts, absolute=absolute, totals=totals,
                excluded=visible['excluded'])


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1226_registration.json')
    allowed = reg['sources'][phase]
    assert set(allowed) == {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1204', 'E1205') for view in base.VIEWS}
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals, absolute = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    try:
        for index, view in enumerate(base.VIEWS):
            visible, hidden = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1204', 'E1205')]
            result = evaluate(visible, hidden, index, audit, budget)
            totals[view], absolute[view] = result['totals'], result['absolute']
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert tuple(totals[view][field] for field in ('lines', 'groups', 'glyphs')) == expected
            summaries[view] = {key: value['lines']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = 'MASK_ADVANTAGE' if all(view['mask']['mean'] > .05 and view['mask']['low'] > 0
                                          for view in summaries.values()) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, absolute=absolute, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
