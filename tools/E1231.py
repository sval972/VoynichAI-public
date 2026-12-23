"""Decompose directional likelihood into length and conditional glyph terms."""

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
from src.statistics.directional_length import line_length_spectra, word_lengths
from tools import E1205 as count_model, E1228 as opened, E1230 as directional

base = opened.base
OUT = 'results/E1231'
METRICS = ('raw', 'length', 'conditional')


def leaf_components(lengths, spectra, mu, raw, audit, budget):
    coeffs = [np.pad(np.stack([table[n, :n-2] for table in spectra]),
                     ((0, 0), (2, 0)), constant_values=-np.inf) for n in lengths]
    normalizers = count_model.gamma_group(coeffs, mu, audit, budget)
    conditional = [x-y for x, y in zip(raw, normalizers, strict=True)]
    assert all(math.isfinite(v) and v <= 1e-8 for v in conditional)
    parts = dict(raw=raw, length=normalizers, conditional=conditional)
    return parts, {name: pair[1]-pair[0] for name, pair in parts.items()}


def evaluate(frame, forward, counts, joint, index, audit, budget):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == forward['excluded'] == joint['excluded']
    raw = {row['source_index']: row['line'] for row in frame}
    old_rows = {row['source_index']: row for row in joint['rows']}
    old_groups = {row['group']: row for row in joint['groups']}
    count_groups = {row['group']: row for row in counts['groups']}
    fit_info = {row['fold']: row for row in joint['fits']}
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    assert len(lines) == len(old_rows) and old_groups.keys() == count_groups.keys()
    mirrored, lengths = [], []
    for row in lines:
        key = row['source_index']
        old = old_rows[key]
        assert all(row[field] == old[field] for field in ('group', 'locus', 'event_sha256'))
        assert len(row['glyphs']) == old['glyphs']
        reverse = directional.mirror_line(row, raw[key], audit)
        event_bytes = json.dumps(reverse['events'], separators=(',', ':')).encode('ascii')
        assert hashlib.sha256(event_bytes).hexdigest() == old['reverse_event_sha256']
        mirrored.append(reverse)
        lengths.append(dict(source_index=key, group=row['group'], glyphs=old['glyphs'], fold=row['fold']))
    groups, fits = [], []
    for fold in range(5):
        fit = [row for row in mirrored if row['fold'] != fold]
        saved = forward['folds'][str(fold)]
        info = fit_info[fold]
        assert info['lines'] == len(fit) and info['events'] == sum(len(row['events']) for row in fit)
        assert saved['groups'] == info['groups'] == sorted({row['group'] for row in fit})
        assert mu[fold] == Fraction(info['mu']) == Fraction(sum(row['supplied_tail_words']-2 for row in fit), len(fit))
        visits, stops = (np.asarray(saved[key]) for key in ('visits', 'stops'))
        forward_law = np.asarray(saved['tables'][2]), (stops+.5)/(visits+1)
        tables, hazard, _, _ = directional.address.fit(fit, audit)
        reverse_law = tables[2], hazard
        by_group = defaultdict(list)
        for row in lengths:
            if row['fold'] == fold:
                by_group[row['group']].append(row['glyphs'])
        maximum = max(n for values in by_group.values() for n in values)
        assert maximum <= 512, 'Frozen maximum grouped line length exceeded'
        spectra = []
        for full, stop in (forward_law, reverse_law):
            kernel = word_lengths(full, stop, base.AGE_CAP, audit)
            spectra.append(line_length_spectra(kernel, maximum, audit))
            budget()
        fits.append(dict(fold=fold, maximum=maximum, groups=info['groups'], mu=info['mu']))
        for group, values in sorted(by_group.items()):
            old = old_groups[group]
            assert len(values) == old['lines'] and sum(values) == old['glyphs']
            raw = [old[f'{direction}_log_evidence']['pooled_full'] for direction in ('forward', 'reverse')]
            parts, gains = leaf_components(values, spectra, mu[fold], raw, audit, budget)
            assert math.isclose(gains['raw'], -old['gains']['forward_minus_reverse_pooled'], rel_tol=0, abs_tol=1e-10)
            groups.append(dict(group=group, lines=len(values), glyphs=sum(values), parts=parts, gains=gains))
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['glyphs'], gain_bits=row['gains'][name]) for row in groups],
                               1231000 + index) for name in METRICS}
    totals = dict(lines=len(lengths), groups=len(groups), glyphs=sum(row['glyphs'] for row in lengths))
    assert totals == joint['totals']
    return dict(rows=lengths, groups=groups, fits=fits, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    conditional = [row['conditional'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in conditional):
        return 'REVERSE_GLYPH_GAIN'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in conditional):
        return 'FORWARD_GLYPH_GAIN'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in conditional):
        return 'CONDITIONAL_EQUIVALENCE'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1231_registration.json')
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
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            sealed = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1205', 'E1230')]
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
