"""Complete recorded mask scoring under the matched interior-cut fits."""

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
from tools import E1235 as control

base, opened, address = control.base, control.opened, control.address
OUT = 'results/E1236'
METRICS = ('forward_mask', 'reverse_mask', 'forward_placement', 'reverse_placement',
           'forward_count', 'reverse_count')


def fixed_mask_log(glyphs, lengths, full, hazard, cap, audit):
    """Log probability of glyphs and a specified mask conditional on its count."""
    size = full.shape[2]
    assert sum(lengths) == len(glyphs) and 1 <= min(lengths) <= max(lengths) <= cap
    cursor, log_words = 0, []
    for length in lengths:
        word = glyphs[cursor:cursor+length]
        first = word[0]
        rate = 1. if cap == 1 else hazard[:size, size, first]
        factor = full[:size, size, first] * (rate if length == 1 else 1.-rate)
        if cursor:
            first_mass = float(factor[glyphs[cursor-1]])
        elif audit:
            first_mass = math.fsum(float(p) for p in factor)/size
        else:
            first_mass = float(factor.mean())
        log_factors = [math.log(first_mass)]
        for i, glyph in enumerate(word[1:], 1):
            cell = (size if i == 1 else word[i-2], word[i-1], glyph)
            rate = 1. if i+1 == cap else hazard[cell]
            log_factors.append(math.log(full[cell] * (rate if i+1 == length else 1.-rate)))
        log_words.append(math.fsum(log_factors))
        cursor += length
    return math.fsum(log_words)


def unrestricted_and_fixed(line, model, audit):
    glyphs = line['glyphs']
    lengths = control.word_lengths(line, audit)
    cont, stop = control.opened.spaces.weights(glyphs, 0, *model)
    opening = control.opened.opening_weights(glyphs, model, cont, stop, audit)
    weights = control.opened.segments(cont[:, 1:2], stop[:, 1:2], audit)
    full = (control.opened.suffix_spectra(weights, opening)[0] if audit
            else control.opened.prefix_spectrum(weights, opening))[0, :-1]
    fixed = fixed_mask_log(glyphs, lengths, model[1], model[3], control.base.AGE_CAP, audit)
    assert fixed <= full[len(lengths)-3]+1e-8
    return full, fixed


def pooled_model(full, hazard):
    return full, full, {age: full[:-1, :-1] for age in opened.spaces.position.AGES}, hazard


def refit(lines, audit):
    tables, hazard, _, _ = address.fit(lines, audit)
    return pooled_model(tables[2], hazard)


def posterior_components(records, mu, audit, budget):
    spectra = [np.pad(row['spectra'], ((0, 0), (2, 0)), constant_values=-np.inf) for row in records]
    count_prior = control.count_model.true_count_prior([row['count'] for row in records], mu)
    marginal = control.count_model.gamma_group(spectra, mu, audit, budget)
    known = [math.fsum(row['spectra'][m, row['count']-2] for row in records)/opened.LOG2 for m in range(4)]
    fixed = [math.fsum(row['fixed'][m] for row in records)/opened.LOG2 for m in range(4)]
    mask = [p + count_prior - q for p, q in zip(fixed, marginal, strict=True)]
    placement = [p-q for p, q in zip(fixed, known, strict=True)]
    count = [p + count_prior - q for p, q in zip(known, marginal, strict=True)]
    assert all(math.isfinite(x) and x <= 1e-8 for x in (*mask, *placement, *count))
    base.near(mask, [p+q for p, q in zip(placement, count, strict=True)], 'posterior decomposition')
    return dict(mask=mask, placement=placement, count=count, marginal=marginal)


def evaluate(frame, emission, counts, original, permuted, index, audit, budget):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == emission['excluded'] == original['excluded'] == permuted['excluded']
    raw = {row['source_index']: row['line'] for row in frame}
    originals = {row['source_index']: row for row in original['rows']}
    controls = {row['source_index']: row for row in permuted['rows']}
    count_groups = {row['group']: row for row in counts['groups']}
    old_groups = {row['group']: row for row in original['groups']}
    control_groups = {row['group']: row for row in permuted['groups']}
    assert old_groups.keys() == control_groups.keys() == count_groups.keys()
    assert len(lines) == len(originals) == len(controls)
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    pairs = []
    for line in lines:
        key = line['source_index']
        old, shuffled = originals[key], controls[key]
        assert all(line[k] == old[k] == shuffled[k] for k in ('group', 'fold'))
        assert len(line['glyphs']) == old['glyphs'] == shuffled['glyphs']
        reverse = control.directional.mirror_line(line, raw[key], audit)
        perm_f, perm_r, changed = control.control_line(line, base.VIEWS[index], audit)
        assert changed == shuffled['changed']
        pairs.append((line, reverse, perm_f, perm_r))
    rows, groups = [], []
    for fold in range(5):
        fitting = [pair for pair in pairs if pair[0]['fold'] != fold]
        saved = emission['folds'][str(fold)]
        assert set(saved['groups']) == {pair[0]['group'] for pair in fitting}
        assert mu[fold] == Fraction(sum(pair[0]['supplied_tail_words']-2 for pair in fitting), len(fitting))
        visits, stops = (np.asarray(saved[k]) for k in ('visits', 'stops'))
        models = [pooled_model(np.asarray(saved['tables'][2]), (stops+.5)/(visits+1))]
        models.extend(refit([pair[i] for pair in fitting], audit) for i in (1, 2, 3))
        by_group = defaultdict(list)
        for forward, reverse, _, _ in pairs:
            if forward['fold'] != fold:
                continue
            evaluated = [unrestricted_and_fixed(line, model, audit)
                         for line, model in zip((forward, reverse, forward, reverse), models, strict=True)]
            spectrum, fixed = zip(*evaluated, strict=True)
            identity = {k: forward[k] for k in ('source_index', 'group', 'fold')}
            n = len(forward['glyphs'])
            rows.append(dict(identity, glyphs=n))
            by_group[forward['group']].append(dict(glyphs=n, count=forward['supplied_tail_words'],
                                                   spectra=np.stack(spectrum), fixed=fixed))
            budget()
        for group, records in sorted(by_group.items()):
            old, perm = old_groups[group], control_groups[group]
            n = sum(row['glyphs'] for row in records)
            assert n == old['glyphs'] == perm['glyphs'] and len(records) == old['lines'] == perm['lines']
            observed = posterior_components(records, mu[fold], audit, budget)
            original_joint = [a+b for a, b in zip(old['word_conditional'], old['word_endpoint_joint'], strict=True)]
            expected = [*original_joint, *perm['control_joint']]
            np.testing.assert_allclose(observed['marginal'], expected, rtol=0, atol=2e-8)
            diffs = [observed[key][i]-observed[key][i+2] for key in ('mask', 'placement', 'count') for i in range(2)]
            groups.append(dict(group=group, glyphs=n, lines=len(records), posterior=observed,
                               gains=dict(zip(METRICS, diffs, strict=True))))
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['lines'], gain_bits=row['gains'][name]) for row in groups],
                               1236000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == original['totals'] == permuted['totals']
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    cells = [r[key] for r in summaries.values() for key in ('forward_mask', 'reverse_mask')]
    if all(row['mean'] > .05 and row['low'] > 0 for row in cells):
        return 'ORIGINAL_MASK_GAIN'
    if all(row['mean'] < -.05 and row['high'] < 0 for row in cells):
        return 'PERMUTED_MASK_GAIN'
    if all(row['low'] >= -.03 and row['high'] <= .03 for row in cells):
        return 'MASK_GAIN_EQUIVALENT'
    return 'UNRESOLVED'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1236_registration.json')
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
            sealed = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1205', 'E1234', 'E1235')]
            result = evaluate(frame, *sealed, index, audit, budget)
            totals[view] = result['totals']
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
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
