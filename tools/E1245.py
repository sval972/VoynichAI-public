"""Test how far the matched preceding-y association extends."""

from collections import Counter
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1244 as reference

base, opened, native = reference.base, reference.opened, reference.native
OUT = 'results/E1245'


def prepare(frame, audit):
    occurrences, excluded = native.project(frame, audit)
    words = {(row['source_index'], row['position']): row['word'] for row in occurrences}
    pages = {row['source_index']: row['page'] for row in frame}
    ledger, strata = [], {}
    for row in occurrences:
        index, position = row['source_index'], row['position']
        word = row['word']
        q = word[0] == 'q'
        skeleton = word[1:] if q else word
        near_y = row['previous'] == 'y'
        far_y = words[index, position-2][-1] == 'y' if position >= 3 else None
        if far_y is not None:
            assert row['previous'] == words[index, position-1][-1]
        status = ('TOO_EARLY' if far_y is None else 'EMPTY_BASE' if not skeleton
                  else 'CONCORDANT' if near_y == far_y else 'DISCORDANT')
        role = 'LAST' if row['terminal'] else 'FOURTH' if position == 3 else 'INTERIOR'
        page = pages[index]
        ledger.append(dict(native.occurrence_id(row), page=page, role=role, q=q,
                           near_y=near_y, far_y=far_y, status=status))
        if status == 'DISCORDANT':
            assert word[-1] == skeleton[-1]
            key = page, skeleton, role
            record = strata.setdefault(key, dict(group=row['group'], counts=Counter()))
            assert record['group'] == row['group']
            cell = ('last_' if near_y else 'interior_')+('m' if q else 'r')
            record['counts'][cell] += 1
    formatted = []
    for key, row in sorted(strata.items()):
        counts = {cell: row['counts'][cell] for cell in reference.CELLS}
        n = sum(counts.values())
        q = counts['interior_m']+counts['last_m']
        near = counts['last_r']+counts['last_m']
        formatted.append(dict(key=key, group=row['group'], n=n, counts=counts,
                              variable=0 < q < n and 0 < near < n))
    live = [row for row in formatted if row['variable']]
    n = sum(row['n'] for row in live)
    groups = len({row['group'] for row in live})
    support = dict(discordant=sum(row['n'] for row in formatted), variable=n, strata=len(live), groups=groups,
                   passes=n >= 30 and len(live) >= 6 and groups >= 4)
    return dict(ledger=ledger, strata=formatted, excluded=excluded, support=support)


def evaluate(results, audit):
    for result in results.values():
        result['effect'] = reference.score(result['strata'], audit)
    outcome = reference.summarize(results)
    names = {'PRECEDING_FLANK_SUPPORTED': 'IMMEDIATE_LAG_SUPPORTED',
             'FOLLOWING_FLANK_SUPPORTED': 'TWO_BACK_LAG_SUPPORTED', 'UNRESOLVED': 'UNRESOLVED'}
    for result in results.values():
        effect = result['effect']
        for a, b in (('preceding_or2', 'immediate_or2'), ('following_or2', 'two_back_or2'),
                     ('preceding_vs_following', 'immediate_vs_two_back')):
            effect[b] = effect.pop(a)
    return names[outcome]


def entrypoint_check():
    strata = [dict(n=2, counts=dict(last_r=0,last_m=1,interior_r=1,interior_m=0))]*8
    for audit in (False, True):
        result = {view: {'strata': strata} for view in base.VIEWS}
        assert evaluate(result, audit) == 'IMMEDIATE_LAG_SUPPORTED'
    print('Entry point and exact outcome fixture passed')



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1245_registration.json')
    assert reg['sources'] == base.SOURCES and not reg['archives'][phase]
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, results = [], {}, {}
    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            assert path in reg['sources'] and path not in consumed
            consumed.append(path)
            frame = json.loads(opened.archive.read_once(path, reg['sources'][path]))
            base.validate_frame(frame, split, folds, base.ALPHABET)
            results[view] = prepare(frame, audit)
        outcome, summaries = 'UNASSESSABLE_LAG_SUPPORT', {}
        if all(value['support']['passes'] for value in results.values()):
            outcome = evaluate(results, audit)
            summaries = {view: {k: v for k, v in result['effect'].items() if k != 'distribution'}
                         for view, result in results.items()}
        for view, result in results.items():
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            assert time.monotonic()-start < 300 and (ROOT/path).stat().st_size < 16*1024**2
        assert set(consumed) == set(reg['sources'])
        support = {view: value['support'] for view, value in results.items()}
        if audit:
            assert outcome == producer['outcome'] and support == producer['support']
            base.near(summaries, producer['summaries'], 'summaries')
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, support=support,
                       summaries=summaries, seconds=time.monotonic()-start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic()-start, sources_consumed=consumed, outputs=outputs,
                   remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        entrypoint_check()
    else:
        main('--audit' in sys.argv)
