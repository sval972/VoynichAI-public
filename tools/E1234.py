"""Compare the directional models conditional on both observed endpoint pairs."""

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
from src.statistics.endpoint_conditioning import EndpointWords, continuous_endpoints, endpoint_spectrum
from tools import E1205 as count_model, E1230 as directional, E1232 as continuous

base, opened = continuous.base, continuous.opened
OUT = 'results/E1234'
METRICS = ('word', 'continuous', 'excess_word', 'word_endpoint', 'continuous_endpoint')


def line_record(glyphs, words, tables, old, audit):
    coeffs, endpoint, conditional = [], [], []
    length = len(glyphs)
    assert 3 <= length <= 512
    for i, line in enumerate((glyphs, glyphs[::-1])):
        first, last = tuple(line[:2]), tuple(line[-2:])
        mass = endpoint_spectrum(words[i], length, first, last, audit)
        counts = np.arange(3, length+1)
        assert np.array_equal(mass > 0, length <= counts*words[i].cap)
        assert np.all(np.isfinite(mass)) and np.all(mass <= 1.+1e-12)
        with np.errstate(divide='ignore'):
            coeffs.append(np.pad(np.log(mass), (2, 0), constant_values=-np.inf))
        edge = continuous_endpoints(tables[i], length, first, last, audit)
        raw = continuous.score(line, tables[i], words[i].g, audit)
        base.near(raw, old[i], 'E1232 continuous log score')
        assert raw <= edge+1e-8 and (length > 4 or abs(raw-edge) < 1e-8)
        endpoint.append(edge)
        conditional.append(raw-edge)
    return np.stack(coeffs), endpoint, conditional


def group_score(group, records, lengths, cont, mu, audit, budget):
    event = count_model.gamma_group([row['coefficients'] for row in records], mu, audit, budget)
    word = []
    for raw, edge, length in zip(lengths['parts']['raw'], event, lengths['parts']['length'], strict=True):
        assert raw <= edge+1e-8 and edge <= length+1e-8
        word.append(raw-edge)
    assert len(records) == lengths['lines'] == cont['lines']
    n = sum(row['glyphs'] for row in records)
    assert n == lengths['glyphs'] == cont['glyphs']
    cont_event = [math.fsum(row['continuous_endpoint'][i] for row in records) for i in range(2)]
    cont_given = [math.fsum(row['continuous_conditional'][i] for row in records) for i in range(2)]
    base.near([a+b for a, b in zip(cont_given, cont_event, strict=True)], cont['continuous'], 'continuous group total')
    word_given = word[1]-word[0]
    continuous_given = cont_given[1]-cont_given[0]
    word_endpoint = event[1]-event[0] - lengths['gains']['length']
    values = (word_given, continuous_given, word_given-continuous_given, word_endpoint, cont_event[1]-cont_event[0])
    return dict(group=group, glyphs=n, lines=len(records), word_conditional=word, word_endpoint_joint=event,
                continuous_conditional=cont_given, continuous_endpoint=cont_event, gains=dict(zip(METRICS, values, strict=True)))


def evaluate(frame, emission, counts, lengths, cont, index, audit, budget):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == emission['excluded'] == lengths['excluded'] == cont['excluded']
    old = {row['source_index']: row for row in cont['rows']}
    old_length = {row['source_index']: row for row in lengths['rows']}
    word_groups = {row['group']: row for row in lengths['groups']}
    cont_groups = {row['group']: row for row in cont['groups']}
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    raw = {row['source_index']: row['line'] for row in frame}
    assert len(lines) == len(old) == len(old_length) and word_groups.keys() == cont_groups.keys()
    mirrored, rows, groups = [], [], []
    for row in lines:
        key = row['source_index']
        assert all(row[k] == old[key][k] == old_length[key][k] for k in ('fold', 'group'))
        assert len(row['glyphs']) == old[key]['glyphs'] == old_length[key]['glyphs']
        mirrored.append(directional.mirror_line(row, raw[key], audit))
    g = len(base.UNITS)
    for fold in range(5):
        fit = [row for row in lines if row['fold'] != fold]
        reverse_fit = [row for row in mirrored if row['fold'] != fold]
        saved = emission['folds'][str(fold)]
        assert sorted({row['group'] for row in fit}) == saved['groups'] == lengths['fits'][fold]['groups']
        assert mu[fold] == Fraction(lengths['fits'][fold]['mu']) == Fraction(sum(r['supplied_tail_words']-2 for r in fit), len(fit))
        visits, stops = (np.asarray(saved[key]) for key in ('visits', 'stops'))
        reverse, hazard, _, _ = directional.address.fit(reverse_fit, audit)
        words = [EndpointWords(np.asarray(saved['tables'][2]), (stops+.5)/(visits+1), base.AGE_CAP, audit),
                 EndpointWords(reverse[2], hazard, base.AGE_CAP, audit)]
        tables = [continuous.fit_sequences((row['glyphs'] for row in r), g, audit) for r in (fit, reverse_fit)]
        by_group = defaultdict(list)
        for row in lines:
            if row['fold'] != fold:
                continue
            key = row['source_index']
            coeffs, edge, given = line_record(row['glyphs'], words, tables, old[key]['continuous'], audit)
            identity = dict(source_index=key, group=row['group'], fold=fold, glyphs=len(row['glyphs']),
                            continuous_endpoint=edge, continuous_conditional=given)
            rows.append(identity)
            by_group[row['group']].append(dict(identity, coefficients=coeffs))
            budget()
        for group, records in sorted(by_group.items()):
            groups.append(group_score(group, records, word_groups[group], cont_groups[group], mu[fold], audit, budget))
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == word_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['glyphs'], gain_bits=row['gains'][name]) for row in groups],
                               1234000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == lengths['totals'] == cont['totals']
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    primary = [row['word'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in primary):
        return 'REVERSE_INTERIOR_GAIN'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in primary):
        return 'FORWARD_INTERIOR_GAIN'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in primary):
        return 'ENDPOINT_CONDITIONAL_EQUIVALENCE'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1234_registration.json')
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
            sealed = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1205', 'E1231', 'E1232')]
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
