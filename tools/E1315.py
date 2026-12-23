"""Test same-spelling replacement history from other TRAIN leaves."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1313 as prior, E1314 as history

base, archive, mass, train = prior.base, prior.archive, prior.mass, prior.train
OUT = 'results/E1315'
REG = 'data/metadata/E1315_registration.json'
ORIGINAL = 'data/metadata/E1313_exposure_and_closure.json'


def history_key(row):
    return row['length'], row['position'], row['source_sign']


def matched_reference(by_group, row):
    same, different = [], []
    for group, records in sorted(by_group.items()):
        a, b = {}, {}
        for old in records:
            if old['fold'] == row['fold']:
                continue
            assert old['group'] == group and group != row['group']
            key = history.identity(old)
            side = a if old['skeleton'] == row['skeleton'] else b
            side.setdefault(key, [group, *key, old['target_sign']])
        size = min(len(a), len(b), 24-len(same))
        same.extend(list(a.values())[:size])
        different.extend(list(b.values())[:size])
        if len(same) == 24:
            break
    return same, different


def reference_counts(rows, budget):
    all_words = Counter()
    own_fold = defaultdict(Counter)
    glyph = mass.address.INDEX.__getitem__
    for row, words in rows:
        budget()
        counts = Counter(tuple(map(glyph, word)) for word in words)
        all_words.update(counts)
        own_fold[row['fold']].update(counts)
    lexicons = {fold: all_words-counts for fold, counts in own_fold.items()}
    lengths = {fold: Counter() for fold in lexicons}
    for fold, lexicon in lexicons.items():
        for word, count in lexicon.items():
            lengths[fold][len(word)] += count
    return lexicons, lengths


def prepare(original, records, rows, budget):
    index = defaultdict(lambda: defaultdict(list))
    for row in records:
        budget()
        index[history_key(row)][row['group']].append(row)
    for by_group in index.values():
        for entries in by_group.values():
            entries.sort(key=lambda r: (*history.identity(r), r['donor']))
    lexicons, lengths = reference_counts(rows, budget)
    selected, unmatched = [], []
    informative = []
    v = len(base.UNITS)
    for row in records:
        budget()
        same, different = matched_reference(index[history_key(row)], row)
        donor, j, source, fold = (row[key] for key in ('donor', 'position', 'source_sign', 'fold'))
        if not same:
            unmatched.append(dict(source_index=row['source_index'], word_index=row['word_index'],
                                  donor=list(donor), group=row['group']))
            continue
        counts = lexicons[fold]
        total = lengths[fold][len(donor)]
        assert total > 0
        exact = [counts[donor[:j]+(g,)+donor[j+1:]] for g in range(v)]
        a, b = [Counter(x[-1] for x in refs) for refs in (same, different)]
        n = len(same)
        differs = history.unequal(exact, source, a, b, n)
        if differs:
            informative.append(row)
        selected.append(dict(row, donor=list(donor), skeleton=list(row['skeleton']),
                             exact_counts=exact, exact_total=total, informative=differs, matches=n,
                             same=same, different=different))
    groups = len({row['group'] for row in selected})
    info_groups = len({row['group'] for row in informative})
    work = len(selected)*(v-1)
    support = dict(original_pairs=len(records), pairs=len(selected), groups=groups, unmatched=len(unmatched),
                   informative=len(informative), informative_groups=info_groups, candidate_sign_weights=work,
                   passes=len(selected) >= 100 and groups >= 12 and len(informative) >= 30
                   and info_groups >= 8 and work <= 2000000)
    assert len(records) == len(selected)+len(unmatched)
    return dict(support=support, original_support=original['support'], excluded=original['excluded'],
                unmatched=unmatched, eligible=selected), selected


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        previous, records = prior.prepare(rows, excluded, old_support[view], budget)
        base.near(previous['support'], old_support[view], 'E1313 support')
        result, selected = prepare(previous, records, rows, budget)
        prepared[view] = result, selected, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = history.evaluate(*row, audit, 1000+i, budget)
    outcome = history.decide(summaries) if summaries else 'UNASSESSABLE_CROSS_LEAF_REPLACEMENT_HISTORY'
    return dict(outcome=outcome, results=results, summaries=summaries)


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
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198')]
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget, base.load(ORIGINAL)[phase]['support'])
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'cross-leaf replacement history')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = train.prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
