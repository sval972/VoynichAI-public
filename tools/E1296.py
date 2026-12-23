"""Test the face-local extent of variant evidence beyond exact reuse."""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1290 as earlier, E1294 as flank

base, archive, geometry_tools = earlier.base, earlier.archive, earlier.geometry_tools
OUT = 'results/E1296'


def counterpart(page, group, split):
    m = re.fullmatch(r'(f[0-9]+)([rv])', page)
    if m is None:
        return None
    other = m[1]+('v' if m[2] == 'r' else 'r')
    spec = split[group]
    if spec['split'] == 'train' and {page, other} <= set(spec['pages']):
        return other
    return None


def rank(locus, index):
    return hashlib.sha256(json.dumps([locus, index], separators=(',', ':')).encode()).digest()


def index_words(frame, geometry, audit, budget):
    lines, _ = base.project(frame, audit)
    known = {r['locus']: r for r in geometry}
    raw = {r['source_index']: r['line'] for r in frame}
    by_locus, by_page = {}, defaultdict(list)
    for line in lines:
        budget()
        locus = line['locus']
        if locus not in known:
            continue
        assert all(line[k] == known[locus][k] for k in flank.geometry.IDENTITY)
        tail, _ = flank.geometry.common.cut(line['events'], audit)
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == line['events'][0][0][0] and len(tail) == line['supplied_tail_words']
        by_length = defaultdict(list)
        for i, word in enumerate([first, *tail]):
            by_length[len(word)].append((rank(locus, i), locus, i, word))
        by_locus[locus] = by_length
        by_page[line['page']].append(locus)
    return by_locus, by_page


def prepare(frame, geometry, aged, split, folds, expected, previous, audit, budget):
    old, cases = earlier.prepare(frame, geometry, aged, split, folds, expected, audit, budget)
    assert old['support'] == previous
    by_locus, by_page = index_words(frame, geometry, audit, budget)
    links = {target: older for _, target, older in old['donor_links']}
    counted = Counter()
    pairs, groups, differing_groups = [], set(), set()
    cache = {}
    for entry, target, context, _, original_pool in cases:
        budget()
        group, locus, page, n = (entry[k] for k in ('group', 'locus', 'page', 'length'))
        other = counterpart(page, group, split)
        if other is None:
            counted['NO_SIMPLE_COUNTERPART'] += 1
            continue
        if (locus, n) not in cache:
            same = sorted(record for line in links[locus] for record in by_locus[line].get(n, ()))
            opposite = sorted(record for line in by_page.get(other, ()) for record in by_locus[line].get(n, ()))
            assert Counter(r[3] for r in same) == Counter(original_pool)
            cache[locus, n] = same, opposite
        same, opposite = cache[locus, n]
        if not opposite:
            counted['NO_OPPOSITE_DONOR'] += 1
            continue
        counted['ELIGIBLE'] += 1
        size = min(len(same), len(opposite), 48)
        donors = {k: [word for _, _, _, word in pool[:size]]
                  for k, pool in zip(flank.SIDES, (same, opposite), strict=True)}
        varies = flank.earlier.different(*donors.values())
        groups.add(group)
        if varies:
            counted['DIFFERENT'] += 1
            differing_groups.add(group)
        selected = {k: [[line, i] for _, line, i, _ in pool[:size]]
                    for k, pool in zip(('same', 'opposite'), (same, opposite), strict=True)}
        row = dict(entry, opposite_face=other, face_pool_sizes=[len(same), len(opposite)], matched_size=size,
                   face_donors=selected, face_different=varies)
        pairs.append((row, target, context, donors))
    support = dict(original_cases=len(cases), cases=len(pairs), groups=len(groups), different=counted['DIFFERENT'],
                   different_groups=len(differing_groups), dispositions=dict(counted),
                   passes=len(pairs) >= 150 and len(groups) >= 15
                   and counted['DIFFERENT'] >= 100 and len(differing_groups) >= 12)
    return dict(support=support, excluded=old['excluded'], eligible=[r for r, *_ in pairs]), pairs


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_LEAF_FACE_SUPPORT'
    rows = [r['preceding_minus_following'] for r in summaries.values()]
    if all(r['mean'] > .02 and r['low'] > 0 for r in rows):
        return 'SAME_FACE_ADVANTAGE'
    if all(r['mean'] < -.02 and r['high'] < 0 for r in rows):
        return 'OPPOSITE_FACE_ADVANTAGE'
    if all(r['low'] >= -.02 and r['high'] <= .02 for r in rows):
        return 'WITHIN_FACE_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    previous = base.load('data/metadata/E1290_exposure_and_closure.json')[phase]['support']
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prepare(frame, geometry, aged, split, folds, geometry_tools.EXPECTED_LINKS[view],
                                previous[view], audit, budget)
        prepared[view] = result, cases, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            # The inherited scorer's first and second slots hold same and opposite face.
            summaries[view] = flank.evaluate(*row, audit, 2000+i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1296_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
    paths |= {f'results/E1190/{phase}/{view}_readiness.json.gz' for view in base.VIEWS}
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
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        return frame, original, aged, geometry

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, split, folds, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'same versus opposite face variant gain')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
