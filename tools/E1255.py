"""Compare complete spellings inside exact within-word transition classes."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import comb, fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1240 as native

base, opened = native.base, native.opened
OUT = 'results/E1255'
ORDER_CAP = 4_096


def signature(word):
    counts = Counter(zip(word, word[1:]))
    return word[0], word[-1], tuple((a, b, n) for (a, b), n in sorted(counts.items()))


def order_bound(rows):
    def arrangements(counts):
        remaining = sum(counts.values())
        bound = 1
        for n in counts.values():
            bound *= comb(remaining, n)
            remaining -= n
        return bound
    return prod(arrangements(counts) for counts in rows.values())


def forward_paths(first, last, outgoing, length):
    found = set()

    def visit(path, remaining):
        if not remaining:
            if path[-1] == last:
                found.add(tuple(path))
            return
        row = outgoing.get(path[-1], {})
        for unit, count in row.items():
            if count:
                row[unit] -= 1
                path.append(unit)
                visit(path, remaining-1)
                path.pop()
                row[unit] += 1

    visit([first], length-1)
    return found


def queue_orders(counts, remaining):
    if remaining == 0:
        yield ()
        return
    for unit, n in counts.items():
        if n:
            counts[unit] -= 1
            for suffix in queue_orders(counts, remaining-1):
                yield (unit, *suffix)
            counts[unit] += 1


def backward_paths(first, last, incoming, length):
    nodes = list(incoming)
    options = [queue_orders(counts, sum(counts.values())) for counts in incoming.values()]
    found = set()
    for choice in product(*options):
        queue = {v: iter(order) for v, order in zip(nodes, choice, strict=True)}
        path = [last]
        for _ in range(length-1):
            previous = next(queue.get(path[-1], iter(())), None)
            if previous is None:
                break
            path.append(previous)
        if len(path) == length and path[-1] == first:
            found.add(tuple(reversed(path)))
    return found


def spellings(key, audit):
    first, last, counts = key
    incoming, outgoing = defaultdict(dict), defaultdict(dict)
    length = 1
    for a, b, n in counts:
        outgoing[a][b] = n
        incoming[b][a] = n
        length += n
    bounds = [order_bound(outgoing), order_bound(incoming)]
    if max(bounds) > ORDER_CAP:
        return bounds, []
    variants = (backward_paths(first, last, incoming, length) if audit
                else forward_paths(first, last, outgoing, length))
    assert variants and all(signature(word) == key for word in variants)
    return bounds, sorted(variants)


def prepare(frame, audit, budget):
    occurrences, excluded = native.project(frame, audit)
    bucket = defaultdict(list)
    for row in occurrences:
        bucket[signature(row['word'])].append(row)
    records, groups = [], set()
    active, active_words, capped = 0, 0, 0
    for key, rows in sorted(bucket.items()):
        budget()
        bounds, variants = spellings(key, audit)
        if variants:
            assert all(row['word'] in variants for row in rows)
        mutable = len(variants) > 1
        capped += not variants
        if mutable:
            groups.update(row['group'] for row in rows)
            active += 1
            active_words += len(rows)
        records.append(dict(first=key[0], last=key[1], transitions=[list(x) for x in key[2]], bounds=bounds,
                            variants=[list(word) for word in variants],
                            status='VARIABLE' if mutable else 'SINGLETON' if variants else 'OVER_CAP',
                            occurrences=[dict(native.occurrence_id(r), word=list(r['word'])) for r in rows]))
    support = dict(eligible=len(occurrences), classes=len(records), variable=active, words=active_words,
                   groups=len(groups), over_cap=capped, all_groups=len({r['group'] for r in occurrences}),
                   passes=active_words >= 30 and active >= 12 and len(groups) >= 8)
    return occurrences, dict(support=support, exclusions=excluded, classes=records)


def vocabulary(occurrences, audit):
    if audit:
        all_counts = Counter(r['word'] for r in occurrences)
        held_out = [Counter() for _ in range(5)]
        for row in occurrences:
            held_out[row['fold']][row['word']] += 1
        return [all_counts-counts for counts in held_out]
    return [Counter(r['word'] for r in occurrences if r['fold'] != fold) for fold in range(5)]


def metrics(attested, size, hits):
    assert 0 <= hits <= size and (not attested or hits >= 1)
    excess = Fraction(attested) - Fraction(hits, size)
    prefer = Fraction((2 if attested else 1)*size, size+hits)
    avoid = Fraction((1 if attested else 2)*size, 2*size-hits)
    return excess, prefer, avoid


def evaluate(occurrences, result, seed, audit, budget):
    vocab = vocabulary(occurrences, audit)
    by_group = defaultdict(list)
    for record in result['classes']:
        if record['status'] != 'VARIABLE':
            continue
        budget()
        forms = [tuple(w) for w in record['variants']]
        group_hits = [[counts[w] for w in forms] for counts in vocab]
        record['off_fold_counts'] = group_hits
        for row in record['occurrences']:
            counts = group_hits[row['fold']]
            attested = counts[forms.index(tuple(row['word']))] > 0
            hits = sum(n > 0 for n in counts)
            gain, prefer, avoid = metrics(attested, len(forms), hits)
            row['scored'] = dict(observed=attested, expected=str(Fraction(hits, len(forms))), excess=str(gain),
                                 prefer_lr=str(prefer), avoid_lr=str(avoid))
            by_group[row['group']].append((gain, log2(prefer), log2(avoid)))
    assert len(by_group) == result['support']['groups']
    names = ('attestation', 'prefer', 'avoid')
    groups = [dict(group=group, words=len(rows),
                   gains={name: fsum(float(item[i]) for item in rows) for i, name in enumerate(names)})
              for group, rows in sorted(by_group.items())]
    sample = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sample([dict(glyphs=row['words'], gain_bits=row['gains'][name])
                               for row in groups], seed) for name in names}
    result.update(groups=groups, contrasts=contrasts)
    return {name: values['summary'] for name, values in contrasts.items()}


def decision(summaries):
    if all(row['attestation']['mean'] > .05 and row['attestation']['low'] > 0
           and row['prefer']['mean'] > 0 for row in summaries.values()):
        return 'WHOLE_FORM_ATTESTATION_GAIN'
    if all(row['attestation']['mean'] < -.05 and row['attestation']['high'] < 0
           and row['avoid']['mean'] > 0 for row in summaries.values()):
        return 'WHOLE_FORM_ATTESTATION_DEFICIT'
    return 'UNRESOLVED'


def run(audit, read, write, budget, prior=None):
    prepared = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    support = {view: r['support'] for view, (_, r) in prepared.items()}
    summaries = {}
    if all(s['passes'] for s in support.values()):
        for i, (view, (occurrences, result)) in enumerate(prepared.items()):
            summaries[view] = evaluate(occurrences, result, 1255000+i, audit, budget)
    outcome = decision(summaries) if summaries else 'UNASSESSABLE_WORD_CLASS_SUPPORT'
    for view, (_, result) in prepared.items():
        if prior is not None:
            base.near(result, prior(view), view)
        write(view, result)
    return dict(outcome=outcome, summaries=summaries, support=support)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1255_registration.json')
    assert reg['sources'] == base.SOURCES and not reg['archives'][phase]
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in reg['sources'] and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=reg['sources'][path]))
        consumed.append(path)
        frame = json.loads(opened.archive.read_once(path, reg['sources'][path]))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return frame

    def write(view, result):
        path = f'{OUT}/{phase}/{view}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prior = (lambda view: base.readgz(f'{OUT}/producer/{view}.json.gz')) if audit else None
        result = run(audit, read, write, budget, prior)
        assert set(consumed) == set(reg['sources'])
        if audit:
            base.near(result, {k: producer[k] for k in result}, 'receipt')
        receipt = dict(result, status='AUDIT_PASS' if audit else 'COMPLETE', outputs=outputs,
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_word_transition_class import fixture
    saved = {}
    inputs = fixture()
    produced = run(False, lambda _: inputs,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}), lambda: None)
    audited = run(True, lambda _: inputs, lambda *_: None, lambda: None, saved.__getitem__)
    base.near(produced, audited, 'fixture summaries')
    assert produced['outcome'] == 'WHOLE_FORM_ATTESTATION_GAIN', produced
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
