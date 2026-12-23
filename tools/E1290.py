"""Compare an audited predecessor with older same-page donors."""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1268 as geometry_tools, E1289 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1290'


def donor_links(geometry, admitted, split, folds, audit):
    pairs = geometry_tools.joined(geometry, admitted, split, folds, audit)
    slots = Counter(prior.geometry_key(row) for row in geometry)
    ordered = defaultdict(list)
    for row in geometry:
        key = prior.geometry_key(row)
        if key is not None and slots[key] == 1 and row['locus'] in admitted:
            ordered[key[:-1]].append((key[-1], row['locus']))
    links = []
    for pred, target in pairs:
        first = prior.geometry_key(admitted[pred])
        last = prior.geometry_key(admitted[target])
        assert first is not None and last is not None and first[:-1] == last[:-1]
        if slots[first] != 1 or slots[last] != 1:
            continue
        older = [locus for number, locus in sorted(ordered[first[:-1]]) if number < first[-1]]
        links.append((pred, target, older))
    return pairs, links


def prepare(frame, geometry, aged, split, folds, expected_links, audit, budget):
    lines, excluded = base.project(frame, audit)
    admitted = {line['locus']: line for line in lines}
    raw = {row['source_index']: row['line'] for row in frame}
    saved = {row['source_index']: row for row in aged['rows']}
    assert len(lines) == len(admitted) == len(aged['rows']) == len(saved)
    pairs, links = donor_links(geometry, admitted, split, folds, audit)
    assert len(pairs) == expected_links
    words, bins = {}, {}
    for line in lines:
        budget()
        index, locus = line['source_index'], line['locus']
        old = saved[index]
        assert all(old[k] == line[k] for k in prior.identity.IDENTITY)
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256'] and len(events) == old['events']
        tail, _ = prior.copy.cut(events, audit)
        first = tuple(base.segment(raw[index].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old['supplied_tail_words']
        words[locus] = [first, *tail]
        by_length = defaultdict(list)
        for word in words[locus]:
            by_length[len(word)].append(word)
        bins[locus] = by_length
    cases, groups, distinct_groups = [], set(), set()
    counts = Counter()
    distinct = 0
    for predecessor, target, older in links:
        budget()
        near = bins[predecessor]
        page = defaultdict(list)
        for locus in older:
            for n, occurrences in bins[locus].items():
                page[n].extend(occurrences)
        line_words = words[target]
        row = admitted[target]
        ident = {k: row[k] for k in prior.identity.IDENTITY}
        for i, word in enumerate(line_words[1:], 1):
            n = len(word)
            if n < 3:
                counts['TOO_SHORT'] += 1
            elif n not in near or n not in page:
                counts['MISSING_LENGTH'] += 1
            else:
                counts['ELIGIBLE'] += 1
                groups.add(row['group'])
                unequal = prior.different(near[n], page[n])
                if unequal:
                    distinct += 1
                    distinct_groups.add(row['group'])
                entry = dict(ident, word_index=i, length=n, predecessor=predecessor,
                             donor_counts=dict(near=len(near[n]), page=len(page[n])), different=unequal)
                cases.append((entry, word, line_words[i-1][-1], near[n], page[n]))
    support = dict(lines=len(lines), verified_links=len(pairs), unambiguous_links=len(links),
                   links_with_older=sum(bool(older) for _, _, older in links),
                   cases=len(cases), groups=len(groups), distinct=distinct,
                   distinct_groups=len(distinct_groups), dispositions=dict(counts),
                   passes=len(cases) >= 100 and len(groups) >= 12
                   and distinct >= 60 and len(distinct_groups) >= 10)
    return dict(support=support, excluded=excluded, verified_pairs=[list(p) for p in pairs],
                donor_links=[list(link) for link in links], eligible=[entry for entry, *_ in cases]), cases


def run(audit, read, split, folds, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prepare(frame, geometry, aged, split, folds, geometry_tools.EXPECTED_LINKS[view], audit, budget)
        prepared[view] = result, cases, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            # The inherited scorer's "far" slot receives the pooled earlier page.
            summaries[view] = prior.evaluate(*row, audit, 1000+i, budget)
    outcome = prior.decide(summaries).replace('FAR_', 'PAGE_')
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1290_registration.json')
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
            base.near(result, base.readgz(producer_path), 'predecessor versus pooled page variants')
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
