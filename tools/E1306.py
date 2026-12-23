"""Qualify the conditional intermediate test on visible word tails."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1299 as incidence, E1300 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1306'
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')


def train_tails(frame, audit):
    rows, excluded = [], []
    for row in frame:
        ident = {k: row[k] for k in IDENTITY}
        if row['group'] in base.EXCLUDED_GROUPS:
            excluded.append(dict(ident, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        tail = row['line'].partition(' ')[2]
        words = [base.segment(w, audit) for w in tail.split(' ')]
        if any(w is None or len(w) >= base.AGE_CAP for w in words):
            excluded.append(dict(ident, reason='UNSUPPORTED_VISIBLE_TAIL'))
        else:
            rows.append((ident, tuple(tuple(w) for w in words)))
    return rows, excluded


def locus_key(row):
    prefix, _, number = row['locus'].rpartition('.')
    if not prefix or not number.isascii() or not number.isdecimal():
        return None
    return (row['page'], prefix), int(number)


def visible_targets(rows, budget):
    keys = Counter(locus_key(row) for row, _ in rows)
    indexed = defaultdict(dict)
    counts = Counter()
    for row, words in rows:
        budget()
        key = locus_key(row)
        if key is None:
            counts['NONNUMERIC_LINE'] += 1
        elif keys[key] != 1:
            counts['AMBIGUOUS_NUMERIC_LINE'] += 1
        else:
            (page, prefix), number = key
            indexed[page, prefix][number] = row, words
    cases = []
    for slots in indexed.values():
        for number, (row, words) in sorted(slots.items()):
            budget()
            if number-1 not in slots:
                counts['NO_PREVIOUS_LABEL'] += 1
                continue
            counts['WITH_PREVIOUS_LABEL'] += 1
            pred = slots[number-1][0]
            assert all(pred[k] == row[k] for k in ('page', 'group', 'fold'))
            bins = defaultdict(list)
            for old_number in sorted((n for n in slots if n < number-1), reverse=True):
                donor, spellings = slots[old_number]
                assert all(donor[k] == row[k] for k in ('page', 'group', 'fold'))
                for w in spellings:
                    bucket = bins[len(w)]
                    if len(bucket) < 24:
                        bucket.append(w)
            for i, word in enumerate(words[1:], 1):
                n = len(word)
                if n < 3:
                    counts['TOO_SHORT'] += 1
                elif not bins[n]:
                    counts['NO_DONOR_LENGTH'] += 1
                else:
                    counts['TARGET'] += 1
                    entry = dict(row, word_index=i+1, length=n, donor_count=len(bins[n]), previous_locus=pred['locus'])
                    cases.append((entry, word, words[i-1][-1], None, bins[n]))
    return cases, dict(counts)


def prepare(rows, excluded, budget):
    cases, layout = visible_targets(rows, budget)
    expected = incidence.matched_support(cases, budget)['two']
    result, pairs = prior.prepare(dict(support={}, excluded=excluded), cases, expected, budget)
    support = result['support']
    support.update(lines=len(rows), visible_targets=len(cases), layout=layout,
                   passes=support['pairs'] >= 100 and support['groups'] >= 10
                   and min(support['mutable_bridged'], support['mutable_unbridged']) >= 15
                   and min(support['bridged_groups'], support['unbridged_groups']) >= 6
                   and support['candidates'] <= 2000000 and support['factors'] <= 20000000)
    result.pop('old_support')
    return result, pairs


def run(audit, read, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train_tails(frame, audit)
        result, pairs = prepare(rows, excluded, budget)
        prepared[view] = result, pairs, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = prior.evaluate(*row, audit, 6000+i, budget)
    outcome = prior.decide(summaries) if summaries else 'UNASSESSABLE_VISIBLE_TAIL_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1306_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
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
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'visible tail bridge')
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
