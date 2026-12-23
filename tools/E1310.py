"""Qualify the exact-versus-variant comparison on visible word tails."""

import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1291 as variant, E1306 as train

base, archive = train.base, train.archive
OUT = 'results/E1310'
REG = 'data/metadata/E1310_registration.json'
ORIGINAL = 'data/metadata/E1306_exposure_and_closure.json'


def prepare(rows, excluded, expected, budget):
    cases, layout = train.visible_targets(rows, budget)
    assert layout == expected['layout']
    assert len(cases) == expected['visible_targets'] and len(rows) == expected['lines']
    hits = variant.matched_support(cases, budget)
    groups, jobs = set(), set()
    for entry, _, context, _, donors in cases:
        budget()
        groups.add(entry['group'])
        jobs.update((entry['fold'], context, donor) for donor in donors)
    steps = sum(len(donor) for _, _, donor in jobs)
    support = dict(lines=len(rows), targets=len(cases), groups=len(groups), layout=layout,
                   observed_matches=hits, distinct_jobs=len(jobs), donor_glyph_steps=steps,
                   passes=len(cases) >= 100 and len(groups) >= 12 and steps <= 250000
                   and all(r['targets'] >= 20 and r['groups'] >= 8 for r in hits.values()))
    eligible = [entry for entry, *_ in cases]
    return dict(support=support, excluded=excluded, eligible=eligible), cases


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        result, cases = prepare(rows, excluded, old_support[view], budget)
        prepared[view] = result, cases, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = variant.evaluate(*row, audit, 19000+i, budget)
    return dict(outcome=variant.decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193', 'E1198') for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths verified')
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
        budget()
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget, base.load(ORIGINAL)[phase]['support'])
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'visible tail variants')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = variant.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
