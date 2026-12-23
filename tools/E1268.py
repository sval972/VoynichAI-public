"""Compare delayed carry, page composition, and reset on verified TRAIN links."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base
from tools.E1207 import archive

OUT = 'results/E1268'
MODELS = ('near', 'page', 'reset')
CONTRASTS = (('near', 'page'), ('near', 'reset'), ('page', 'reset'))
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')
EXPECTED_LINKS = dict(zip(base.VIEWS, (221, 1059), strict=True))


def joined(geometry, admitted, split, folds, audit):
    by_locus = {row['locus']: row for row in geometry}
    assert len(by_locus) == len(geometry)
    for locus, row in by_locus.items():
        group = row['group']
        assert row['analysis_role'] == split[group]['split'] == 'train'
        assert row['page'] in split[group]['pages'] and row['fold'] == folds[group]
        if locus in admitted:
            assert all(row[k] == admitted[locus][k] for k in IDENTITY)
        pred = row['predecessor_locus']
        if pred is not None:
            parent = by_locus[pred]
            prefix, n = locus.rsplit('.', 1)
            pred_prefix, m = pred.rsplit('.', 1)
            assert prefix == pred_prefix and int(n) == int(m) + 1
            assert all(row[k] == parent[k] for k in ('page', 'group', 'fold'))
    if audit:
        next_line = {row['predecessor_locus']: locus for locus, row in by_locus.items()
                     if row['predecessor_locus'] is not None}
        assert len(next_line) == sum(row['predecessor_locus'] is not None for row in geometry)
        pairs = [(pred, next_line[pred]) for pred in admitted if next_line.get(pred) in admitted]
    else:
        pairs = [(row['predecessor_locus'], locus) for locus, row in by_locus.items()
                 if locus in admitted and row['predecessor_locus'] in admitted]
    return sorted(pairs, key=lambda pair: admitted[pair[1]]['source_index'])


def prepare(geometry, frame, split, folds, audit):
    admitted, excluded = {}, []
    for row in frame:
        ident = {k: row[k] for k in IDENTITY}
        if row['group'] in base.EXCLUDED_GROUPS:
            excluded.append(dict(ident, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        words = [base.segment(word, audit) for word in row['line'].split(' ')]
        if any(word is None for word in words):
            excluded.append(dict(ident, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        assert row['locus'] not in admitted
        admitted[row['locus']] = dict(ident, first=words[0], terminal=words[-1][-1])
    ledger, by_page = [], defaultdict(list)
    for pred, locus in joined(geometry, admitted, split, folds, audit):
        row, donor = admitted[locus], admitted[pred]
        ident = {k: row[k] for k in IDENTITY}
        entry = dict(ident, predecessor=pred, flag=donor['terminal'] == 'y', opening=row['first'][0],
                     length_bin=min(len(row['first']), 5),
                     target=row['first'][1] if len(row['first']) > 1 else None)
        ledger.append(entry)
        by_page[row['page']].append(entry)
    cases = []
    for row in ledger:
        others = by_page[row['page']]
        if audit:
            flags = [other['flag'] for other in others if other['locus'] != row['locus']]
            n, yes = len(flags), sum(flags)
        else:
            n, yes = len(others)-1, sum(other['flag'] for other in others)-row['flag']
        row.update(other_links=n, other_y=yes)
        if row['target'] is not None:
            cases.append(row)
    flags = Counter(row['flag'] for row in cases)
    by_group = defaultdict(set)
    for row in cases:
        by_group[row['group']].add(row['flag'])
    both = sum(len(flags) == 2 for flags in by_group.values())
    page_targets = sum(row['other_links'] > 0 for row in cases)
    support = dict(links=len(ledger), eligible=len(cases), groups=len(by_group), flag_y=flags[True],
                   flag_other=flags[False], both_flags_groups=both, with_page_donor=page_targets,
                   passes=(len(cases) >= 100 and len(by_group) >= 15 and min(flags[True], flags[False]) >= 20
                           and both >= 8 and page_targets >= 60))
    return dict(support=support, ledger=ledger, excluded=excluded,
                geometry_only=sorted({r['locus'] for r in geometry} - admitted.keys()),
                frame_only=sorted(admitted.keys() - {r['locus'] for r in geometry})), cases


def fit(cases, audit):
    def key(row):
        return row['opening'], row['length_bin'], row['flag'], row['target']

    full = Counter(map(key, cases))
    if audit:
        return [full-Counter(key(r) for r in cases if r['fold'] == fold) for fold in range(5)]
    return [Counter(key(r) for r in cases if r['fold'] != fold) for fold in range(5)]


def probabilities(row, counts, audit):
    context = row['opening'], row['length_bin']
    n0 = [counts[*context, False, g] for g in base.UNITS]
    n1 = [counts[*context, True, g] for g in base.UNITS]
    total = sum(n0) + sum(n1)
    reset = [Fraction(2*(a+b)+1, 2*total+len(base.UNITS)) for a, b in zip(n0, n1, strict=True)]
    if audit:
        laws = [[Fraction(n, sum(ns)+4) + Fraction(4, sum(ns)+4)*p
                 for n, p in zip(ns, reset, strict=True)] for ns in (n0, n1)]
    else:
        laws = [[(n+4*p)/(sum(ns)+4) for n, p in zip(ns, reset, strict=True)] for ns in (n0, n1)]
    n, y = row['other_links'], row['other_y']
    page = [(y*b+(n-y)*a)/n for a, b in zip(*laws, strict=True)] if n else reset
    vectors = laws[row['flag']], page, reset
    assert all(sum(p) == 1 and min(p) > 0 for p in vectors)
    return vectors


def evaluate(result, cases, audit, budget, index):
    models = fit(cases, audit)
    scored, groups = [], defaultdict(list)
    for row in cases:
        budget()
        vectors = probabilities(row, models[row['fold']], audit)
        i = base.UNITS.index(row['target'])
        p = {name: v[i] for name, v in zip(MODELS, vectors, strict=True)}
        gains = {a+'_'+b: log2(float(p[a]/p[b])) for a, b in CONTRASTS}
        groups[row['group']].append(gains)
        scored.append(dict(locus=row['locus'], gains=gains,
                           vectors={name: list(map(str, v)) for name, v in zip(MODELS, vectors, strict=True)}))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    aggregate = {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        rows = [dict(group=group, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs))
                for group, rs in sorted(groups.items())]
        aggregate[key] = sampler(rows, 1268000+index)
    result.update(scored=scored, contrasts=aggregate)
    return {name: value['summary'] for name, value in aggregate.items()}


def decide(summaries):
    def wins(summary, a, b):
        if (a, b) in CONTRASTS:
            row = summary[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = summary[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0
    for a in MODELS:
        if all(wins(summary, a, b) for summary in summaries.values() for b in MODELS if b != a):
            return a.upper()+'_SECOND_GLYPH_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, split, folds, expected_links, budget):
    prepared = {}
    for view in base.VIEWS:
        geometry, frame = read(view)
        result, cases = prepare(geometry, frame, split, folds, audit)
        assert result['support']['links'] == expected_links[view]
        prepared[view] = result, cases
    results = {view: value[0] for view, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, budget, i)
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1268_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/E1190/{phase}/{view}_readiness.json.gz' for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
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
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return geometry, frame

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, split, folds, EXPECTED_LINKS, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'cross-line second glyph')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
    main('--audit' in sys.argv)
