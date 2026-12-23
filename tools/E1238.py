"""Decode complete masks from unspaced lines under the fixed pooled models."""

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
from tools import E1227 as lattice, E1236 as masks

base, opened, control = masks.base, masks.opened, masks.control
OUT = 'results/E1238'
FITS = ('forward', 'reverse', 'control_forward', 'control_reverse')
METRICS = (*FITS, 'forward_gain', 'reverse_gain')


def segment_table(glyphs, model, audit):
    opened = masks.opened
    cont, stop = opened.spaces.weights(glyphs, 0, *model)
    opening = opened.opening_weights(glyphs, model, cont, stop, audit)
    weights = opened.segments(cont[:, 1:2], stop[:, 1:2], audit)[:, :, 0]
    weights[0, :len(opening)] = opening
    return weights


def lattice_paths(segments, audit):
    solver = lattice.suffix_lattice if audit else lattice.prefix_lattice
    return solver(segments)


def complete_decode(paths, log_counts, audit):
    """Find the most probable mask for one line, summing over other lines."""
    total, best, second, pointer = paths
    log_counts = np.asarray(log_counts)
    assert len(log_counts) == len(total)-3
    assert abs(float(np.logaddexp.reduce(log_counts))) < 1e-9
    compatible = np.isfinite(log_counts)
    assert np.array_equal(compatible, np.isfinite(total[3:]))
    offset = np.full_like(best, -np.inf)
    offset[3:][compatible] = log_counts[compatible]-total[3:][compatible]
    candidates = best+offset
    count = int(np.argmax(candidates))
    highest = float(candidates[count])
    candidates[count] = second[count]+offset[count]
    runner = float(candidates.max())
    assert count >= 3 and math.isfinite(highest) and runner <= highest+1e-12
    tied = highest-runner <= lattice.TIE
    cuts = None if tied else lattice.trace(pointer, count, audit)
    return dict(cuts=cuts, count=None if tied else count, tied=tied, log_top=highest/masks.opened.LOG2,
                log_runner=runner/masks.opened.LOG2 if math.isfinite(runner) else None)


def recorded_coordinates(cuts, length, reverse):
    if cuts is None or not reverse:
        return cuts
    return [length-cut for cut in reversed(cuts)]


def path_log(table, cuts):
    bounds = [0, *cuts, len(table)]
    return math.fsum(float(table[a, b-a-1]) for a, b in zip(bounds, bounds[1:]))


def score_leaf(records, mu, old, audit):
    predictions = [{} for _ in records]
    for i, fit in enumerate(FITS):
        spectra = [r['fits'][i][1][0][3:] for r in records]
        evidence, log_counts = opened.outside_posteriors(spectra, mu, audit)
        assert math.isclose(evidence/opened.LOG2, old['marginal'][i], rel_tol=0, abs_tol=2e-8)
        count_prior = control.count_model.true_count_prior([len(r['true']) for r in records], mu)
        fixed_sum = 0.
        for j, (row, counts) in enumerate(zip(records, log_counts, strict=True)):
            table, paths = row['fits'][i]
            n = len(table)
            reverse = i % 2 == 1
            true = row['true']
            true_scan = recorded_coordinates(true, n, reverse)
            fixed = path_log(table, true_scan)
            fixed_sum += fixed
            k = len(true)+1
            log_recorded = float((fixed-paths[0][k]+counts[k-3])/opened.LOG2)
            result = complete_decode(paths, counts, audit)
            if not result['tied']:
                cuts = result['cuts']
                chosen = path_log(table, cuts)-paths[0][result['count']]+counts[result['count']-3]
                assert math.isclose(chosen/opened.LOG2, result['log_top'], rel_tol=0, abs_tol=2e-8)
            result['cuts'] = recorded_coordinates(result['cuts'], n, reverse)
            predicted = result['cuts']
            assert result['log_top']+2e-8 >= log_recorded
            exact = predicted == true
            if log_recorded > -1+lattice.TIE/opened.LOG2:
                assert exact
            predictions[j][fit] = dict(result, log_recorded=log_recorded, exact=exact,
                                       count_exact=result['count'] == k,
                                       first_exact=predicted is not None and predicted[0] == true[0],
                                       false_cuts=None if predicted is None else len(set(predicted)-set(true)),
                                       missed_cuts=None if predicted is None else len(set(true)-set(predicted)))
        joint = (fixed_sum-evidence)/opened.LOG2+count_prior
        assert math.isclose(joint, old['mask'][i], rel_tol=0, abs_tol=2e-8)
    return [dict(row['identity'], true=row['true'], predictions=predicted)
            for row, predicted in zip(records, predictions, strict=True)]


def evaluate(frame, emission, counts, old, index, audit, budget):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == emission['excluded'] == old['excluded']
    raw = {row['source_index']: row['line'] for row in frame}
    old_rows = {row['source_index']: row for row in old['rows']}
    old_groups = {row['group']: row for row in old['groups']}
    assert len(lines) == len(old_rows)
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    prepared = []
    for line in lines:
        key = line['source_index']
        archived = old_rows[key]
        assert all(line[k] == archived[k] for k in ('group', 'fold'))
        assert len(line['glyphs']) == archived['glyphs']
        reverse = control.directional.mirror_line(line, raw[key], audit)
        perm_f, perm_r, _ = control.control_line(line, base.VIEWS[index], audit)
        prepared.append((line, reverse, perm_f, perm_r))
    rows, groups = [], []
    for fold in range(5):
        fitting = [pair for pair in prepared if pair[0]['fold'] != fold]
        saved = emission['folds'][str(fold)]
        assert set(saved['groups']) == {pair[0]['group'] for pair in fitting}
        assert mu[fold] == Fraction(sum(pair[0]['supplied_tail_words']-2 for pair in fitting), len(fitting))
        visits, stops = (np.asarray(saved[k]) for k in ('visits', 'stops'))
        models = [masks.pooled_model(np.asarray(saved['tables'][2]), (stops+.5)/(visits+1))]
        models.extend(masks.refit([pair[i] for pair in fitting], audit) for i in (1, 2, 3))
        query = defaultdict(list)
        for a, b, _, _ in prepared:
            if a['fold'] == fold:
                query[a['group']].append((a, b))
        for group, lines in sorted(query.items()):
            records = []
            for a, b in lines:
                fits = []
                for line, model in zip((a, b, a, b), models, strict=True):
                    segments = segment_table(line['glyphs'], model, audit)
                    fits.append((segments, lattice_paths(segments, audit)))
                lengths = control.word_lengths(a, audit)
                true = np.cumsum(lengths)[:-1].tolist()
                identity = {key: a[key] for key in ('source_index', 'group', 'fold')}
                records.append(dict(identity=dict(identity, glyphs=len(a['glyphs'])), true=true, fits=fits))
                budget()
            archived = old_groups[group]
            assert len(records) == archived['lines'] and sum(r['identity']['glyphs'] for r in records) == archived['glyphs']
            scores = score_leaf(records, mu[fold], archived['posterior'], audit)
            exact = {fit: sum(row['predictions'][fit]['exact'] for row in scores) for fit in FITS}
            exact.update(forward_gain=exact['forward']-exact['control_forward'],
                         reverse_gain=exact['reverse']-exact['control_reverse'])
            groups.append(dict(group=group, lines=len(scores), exact=exact))
            rows.extend(scores)
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['lines'], gain_bits=row['exact'][name]) for row in groups],
                               1238000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == old['totals']
    diagnostics = {}
    for fit in FITS:
        cases = [row['predictions'][fit] for row in rows]
        diagnostics[fit] = {key: sum(r[key] for r in cases) for key in ('exact', 'count_exact', 'first_exact', 'tied')}
        diagnostics[fit].update({key: sum(r[key] for r in cases if r[key] is not None)
                                 for key in ('false_cuts', 'missed_cuts')})
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, diagnostics=diagnostics, excluded=excluded)


def decision(summaries):
    relative = all(row[f'{direction}_gain']['mean'] > .05 and row[f'{direction}_gain']['low'] > 0
                   for row in summaries.values() for direction in ('forward', 'reverse'))
    absolute = all(row[direction]['mean'] > .50 and row[direction]['low'] > .50
                   for row in summaries.values() for direction in ('forward', 'reverse'))
    return 'EXACT_RECOVERY_ADVANTAGE' if relative and absolute else 'RELATIVE_GAIN_ONLY' if relative else 'CRITERIA_UNMET'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1238_registration.json')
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
    consumed, outputs, summaries, totals, diagnostics = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 900 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            sealed = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1205', 'E1236')]
            result = evaluate(frame, *sealed, index, audit, budget)
            totals[view] = result['totals']
            diagnostics[view] = result['diagnostics']
            summaries[view] = {name: item['summary'] for name, item in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals'] and diagnostics == producer['diagnostics']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, diagnostics=diagnostics, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
