"""Compare opposite-face spelling evidence with a matched different leaf."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1142_metadata as annotations, E1296 as prior

base, archive, flank = prior.base, prior.archive, prior.flank
OUT = 'results/E1297'
META = annotations.PATH
FACE = re.compile(r'f([0-9]+)([rv])')
COUNTS = {'CD': 914, 'FG': 1862, 'GC': 2799, 'IT': 2647, 'ZL': 2817}


def read_annotations(payload, split, folds, hashes, budget):
    records = {s: {} for s in ('ZL', 'IT')}
    pages = {s: defaultdict(set) for s in records}
    counts = Counter()
    for raw in payload.splitlines():
        budget()
        row = json.loads(raw)
        source = row['source']
        assert set(row) == annotations.KEYS and row['split'] == 'train' and source in COUNTS
        counts[source] += 1
        if source not in records:
            continue
        group, page = row['folio_group'], row['page']
        assert row['source_sha256'] == hashes[source] and row['fold'] == folds[group]
        assert split[group]['split'] == 'train' and page in split[group]['pages']
        signature = tuple((row['states'][k], row['codes'][k]) for k in ('H', 'L', 'I'))
        assert signature[0][0] == signature[2][0] == 'known'
        assert row['locus_id'] not in records[source]
        records[source][row['locus_id']] = page, group, row['fold']
        pages[source][page].add((group, row['fold'], signature))
    assert counts == COUNTS
    return records, {s: {p: next(iter(values)) for p, values in rs.items() if len(values) == 1}
                     for s, rs in pages.items()}, dict(counts)


def control_face(own, group, fold, n, size, pages, pools):
    info = pages.get(own)
    if info is None:
        return None
    assert info[:2] == (group, fold)
    match = FACE.fullmatch(own)
    assert match is not None
    origin, side = int(match[1]), match[2]
    eligible = []
    for page, (g, f, signature) in pages.items():
        m = FACE.fullmatch(page)
        if m is None or m[2] != side or g == group or f != fold or signature != info[2]:
            continue
        number = int(m[1])
        if number != origin and len(pools.get((page, n), ())) >= size:
            eligible.append((abs(number-origin), number, page))
    return min(eligible)[2] if eligible else None


def prepare(frame, geometry, aged, split, folds, expected, prev_old, prev_face, metadata, audit, budget):
    old, cases = prior.prepare(frame, geometry, aged, split, folds, expected, prev_old, audit, budget)
    assert old['support'] == prev_face
    by_locus, by_page = prior.index_words(frame, geometry, audit, budget)
    records, pages = metadata
    for row in geometry:
        if row['locus'] in by_locus:
            assert records[row['locus']] == (row['page'], row['group'], row['fold'])
    pools = defaultdict(list)
    for page, loci in by_page.items():
        if page in pages and FACE.fullmatch(page):
            for locus in loci:
                for n, donors in by_locus[locus].items():
                    pools[page, n].extend(donors)
    ranked = {}
    selected, groups, distinct_groups = [], set(), set()
    counts = Counter()
    controls = set()
    chosen = {}
    for row, target, context, donors in cases:
        budget()
        own, group, fold, n, size = (row[k] for k in ('opposite_face', 'group', 'fold', 'length', 'matched_size'))
        if own not in pages:
            counts['NO_UNIQUE_METADATA'] += 1
            continue
        key = own, group, fold, n, size
        if key not in chosen:
            chosen[key] = control_face(*key, pages, pools)
        other = chosen[key]
        if other is None:
            counts['NO_MATCHED_CONTROL'] += 1
            continue
        counts['ELIGIBLE'] += 1
        controls.add(other)
        if (other, n) not in ranked:
            ranked[other, n] = sorted(pools[other, n])
        sample = ranked[other, n][:size]
        words = [record[3] for record in sample]
        same_leaf = donors['following']
        assert len(words) == len(same_leaf) == size
        groups.add(group)
        different = flank.earlier.different(same_leaf, words)
        if different:
            counts['DIFFERENT'] += 1
            distinct_groups.add(group)
        entry = dict(row, other_face=other, other_group=pages[other][0],
                     other_donors=[[line, i] for _, line, i, _ in sample], leaf_different=different)
        selected.append((entry, target, context, dict(preceding=same_leaf, following=words)))
    support = dict(original_cases=len(cases), cases=len(selected), groups=len(groups), control_faces=len(controls),
                   different=counts['DIFFERENT'], different_groups=len(distinct_groups), dispositions=dict(counts),
                   passes=len(selected) >= 150 and len(groups) >= 12
                   and counts['DIFFERENT'] >= 100 and len(distinct_groups) >= 10)
    return dict(support=support, excluded=old['excluded'], eligible=[r for r, *_ in selected]), selected


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_LEAF_CONTROL_SUPPORT'
    rows = [r['preceding_minus_following'] for r in summaries.values()]
    if all(r['mean'] > .02 and r['low'] > 0 for r in rows):
        return 'SAME_LEAF_ADVANTAGE'
    if all(r['mean'] < -.02 and r['high'] < 0 for r in rows):
        return 'OTHER_LEAF_ADVANTAGE'
    if all(r['low'] >= -.02 and r['high'] <= .02 for r in rows):
        return 'WITHIN_LEAF_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, metadata, budget):
    phase = 'auditor' if audit else 'producer'
    earlier, faces = [base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support']
                      for s in ('E1290', 'E1296')]
    records, pages, counts = metadata
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        source = view[:2]
        result, cases = prepare(frame, geometry, aged, split, folds, prior.geometry_tools.EXPECTED_LINKS[view],
                                earlier[view], faces[view], (records[source], pages[source]), audit, budget)
        prepared[view] = result, cases, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = flank.evaluate(*row, audit, 3000+i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries, metadata_counts=counts)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1297_registration.json')
    assert reg['sources'] == dict(base.SOURCES, **{META: annotations.EXPECTED_SHA}) and reg['passes_per_file'] == dict(producer=1, auditor=1)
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

    def take(path, parse=True):
        assert path in allowed and path not in consumed
        consumed.append(path)
        payload = archive.read_once(path, allowed[path])
        return json.loads(payload) if parse else payload

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        return frame, original, aged, geometry

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        metadata = read_annotations(take(META, False), split, folds, reg['metadata_witness_hashes'], budget)
        result = run(audit, read, split, folds, metadata, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'same leaf versus matched control')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
