"""Compare fixed-length variant concentration on lines and pages."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1287 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1288'


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    assert excluded == old['excluded'] and len(lines) == old['support']['lines']
    raw = {row['source_index']: row['line'] for row in frame}
    page_bins, by_line = defaultdict(list), {}
    for line in lines:
        budget()
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == line['events'][0][0][0]
        tail, _ = prior.copy.cut(line['events'], audit)
        assert len(tail) == line['supplied_tail_words']
        words = [first, *tail]
        by_line[line['source_index']] = words
        for word in words:
            page_bins[line['page'], len(word)].append(word)
    page_prob, rows, expanded_groups = {}, [], set()
    expanded = 0
    counts = Counter()
    saved = iter(old['rows'])
    for line in lines:
        budget()
        words = by_line[line['source_index']]
        bins = defaultdict(list)
        for word in words:
            bins[len(word)].append(word)
        line_prob = {}
        for i, (far, near, target) in enumerate(zip(words, words[1:], words[2:]), 2):
            n = len(target)
            if len(far) != n or len(near) != n:
                counts['DIFFERENT_LENGTH'] += 1
                continue
            if n < 3:
                counts['TOO_SHORT'] += 1
                continue
            counts['ELIGIBLE'] += 1
            row = next(saved)
            assert row['word_index'] == i and row['length'] == n
            assert all(row[k] == line[k] for k in prior.identity.IDENTITY)
            assert row['observed'] == {k: prior.distance(d, target) in (1, 2)
                                       for k, d in (('near', near), ('far', far))}
            assert row['bin_size'] == len(bins[n])
            if n not in line_prob:
                line_prob[n] = prior.reference(bins[n], audit)
            assert Fraction(row['inventory']) == line_prob[n]
            key = line['page'], n
            if key not in page_prob:
                page_prob[key] = prior.reference(page_bins[key], audit)
            size = len(page_bins[key])
            assert size >= row['bin_size']
            if size > row['bin_size']:
                expanded += 1
                expanded_groups.add(line['group'])
            rows.append(dict(row, page_inventory=str(page_prob[key]), page_bin_size=size))
    assert next(saved, None) is None and len(rows) == old['support']['cases']
    assert counts == old['support']['dispositions']
    assert prior.totals(rows) == old['totals']
    return dict(rows=rows, excluded=excluded,
                support=dict(lines=len(lines), cases=len(rows), groups=old['support']['groups'],
                             expanded=expanded, expanded_groups=len(expanded_groups), dispositions=dict(counts),
                             passes=expanded >= 100 and len(expanded_groups) >= 15))


def totals(rows):
    result = prior.totals(rows)
    page = sum((Fraction(row['page_inventory']) for row in rows), Fraction(0))
    for row in result.values():
        row['page_inventory'] = str(page)
        row['line_minus_page'] = str(Fraction(row['inventory']) - page)
    return result


def analyze(rows, audit, index):
    groups = defaultdict(list)
    for row in rows:
        groups[row['group']].append(Fraction(row['inventory']) - Fraction(row['page_inventory']))
    data = [dict(group=g, glyphs=len(rs), gain_bits=float(sum(rs))) for g, rs in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return dict(groups=data, bootstrap=sampler(data, 1288000+index))


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_PAGE_INVENTORY_SUPPORT'
    if all(r['mean'] > .03 and r['low'] > 0 for r in summaries.values()):
        return 'LINE_CONCENTRATION'
    if all(r['mean'] < -.03 and r['high'] < 0 for r in summaries.values()):
        return 'LINE_SEPARATION'
    if all(r['low'] >= -.03 and r['high'] <= .03 for r in summaries.values()):
        return 'WITHIN_PAGE_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, old, budget):
    assert old['outcome'] == 'UNRESOLVED' and set(old['results']) == set(base.VIEWS)
    results = {}
    for view in base.VIEWS:
        result = prepare(read(view), old['results'][view], audit, budget)
        result['totals'] = totals(result['rows'])
        results[view] = result
    summaries = {}
    if all(result['support']['passes'] for result in results.values()):
        for i, (view, result) in enumerate(results.items()):
            result['line_minus_page'] = analyze(result['rows'], audit, i)
            summaries[view] = result['line_minus_page']['bootstrap']['summary']
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1288_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    archive_path = f'results/E1287/{phase}.json.gz'
    paths = {archive_path}
    assert paths == set(reg['archives'][phase])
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

    def take(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return frame

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, take(archive_path), budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'line versus page variant inventory')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = prior.prior.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
