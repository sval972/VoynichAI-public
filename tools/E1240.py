"""Compare spelling attestation under an exact paired local-factor exchange."""

from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1228 as opened

base = opened.base
OUT = 'results/E1240'
CUT = 3


def project(frame, audit):
    lines, excluded = base.project(frame, audit)
    raw = {row['source_index']: row['line'] for row in frame}
    occurrences = []
    for line in lines:
        words = [tuple(base.segment(w, audit)) for w in raw[line['source_index']].split(' ')]
        assert list(base.events(words, audit)) == line['events']
        for position, (prev, word) in enumerate(zip(words, words[1:]), 1):
            identity = {name: line[name] for name in ('group', 'fold', 'source_index', 'locus')}
            occurrences.append(dict(identity, position=position, terminal=position == len(words)-1,
                                    previous=prev[-1], word=word))
    return occurrences, excluded


def identity(row):
    return row['source_index'], row['position']


def bucket(row):
    word = row['word']
    return row['group'], len(word), word[CUT-2:CUT], word[-1], row['terminal']


def pair_occurrences(occurrences, audit):
    buckets = defaultdict(list)
    for row in occurrences:
        if len(row['word']) >= CUT+2:
            buckets[bucket(row)].append(row)
    pairs, unmatched = [], []
    for _, values in sorted(buckets.items()):
        ordered = sorted(values, key=identity)
        used = set()
        for i, a in enumerate(ordered):
            if i in used:
                continue
            def compatible(j):
                b = ordered[j]
                return j not in used and a['source_index'] != b['source_index'] and a['word'][0] != b['word'][0]
            if audit:
                choices = [j for j in range(i+1, len(ordered)) if compatible(j)]
                partner = min(choices, default=None)
            else:
                partner = next((j for j in range(i+1, len(ordered)) if compatible(j)), None)
            if partner is None:
                unmatched.append(a)
            else:
                pairs.append((a, ordered[partner]))
                used.add(partner)
    return pairs, unmatched


def exchange(a, b, audit):
    x, y = a['word'], b['word']
    assert bucket(a) == bucket(b) and a['fold'] == b['fold']
    assert x[0] != y[0] and a['source_index'] != b['source_index']
    u, v = x[:CUT]+y[CUT:], y[:CUT]+x[CUT:]
    assert u[-1] == x[-1] and v[-1] == y[-1]
    def factors(p, q):
        return [*base.events([(a['previous'],), p], audit), *base.events([(b['previous'],), q], audit)]
    if audit:
        assert sorted(factors(x, y)) == sorted(factors(u, v))
    else:
        assert Counter(factors(x, y)) == Counter(factors(u, v))
    return (x, y, u, v), (x, y) != (u, v)


def occurrence_id(row):
    return {k: row[k] for k in ('source_index', 'locus', 'position', 'group', 'fold', 'terminal')}


def prepare(frame, audit):
    occurrences, excluded = project(frame, audit)
    pairs, unmatched = pair_occurrences(occurrences, audit)
    rows = []
    for a, b in pairs:
        words, mutable = exchange(a, b, audit)
        digest = hashlib.sha256(json.dumps(words, separators=(',', ':')).encode('ascii')).hexdigest()
        evidence = dict(sources=[occurrence_id(a), occurrence_id(b)], mutable=mutable, length=len(words[0]),
                        orbit_sha256=digest)
        rows.append((a['group'], a['fold'], words, evidence))
    active = [row for row in rows if row[3]['mutable']]
    groups = len({row[0] for row in active})
    support = dict(pairs=len(rows), mutable=len(active), groups=groups, passes=len(active) >= 40 and groups >= 10,
                   unmatched=len(unmatched), eligible=sum(len(row['word']) >= CUT+2 for row in occurrences))
    assert support['eligible'] == 2*len(rows)+len(unmatched)
    result = dict(support=support, exclusions=excluded, pair_design=[row[3] for row in rows],
                  unmatched=[occurrence_id(row) for row in unmatched])
    return occurrences, rows, result


def evaluate(occurrences, rows, result, index, audit):
    vocab = [Counter(row['word'] for row in occurrences if row['fold'] != fold) for fold in range(5)]
    by_group = defaultdict(list)
    details = []
    for group, fold, words, evidence in rows:
        counts = [vocab[fold][word] for word in words]
        original = sum(value > 0 for value in counts[:2])
        swapped = sum(value > 0 for value in counts[2:])
        hit = original-swapped
        frequency = math.fsum(math.log2(1+count) for count in counts[:2])-math.fsum(math.log2(1+count) for count in counts[2:])
        row = dict(evidence, counts=counts, original=original, exchanged=swapped, hit=hit, frequency=frequency)
        if evidence['mutable']:
            by_group[group].append(row)
        else:
            assert hit == frequency == 0.
        details.append(row)
    groups = [dict(group=group, words=2*len(rs), hit=sum(r['hit'] for r in rs), frequency=math.fsum(r['frequency'] for r in rs))
              for group, rs in sorted(by_group.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {key: sampler([dict(glyphs=row['words'], gain_bits=row[key]) for row in groups], 1240000 + index)
                 for key in ('hit', 'frequency')}
    active = [r for r in details if r['mutable']]
    totals = dict(original=sum(row['original'] for row in active), exchanged=sum(row['exchanged'] for row in active),
                  words=2*len(active))
    return dict(result, pairs=details, groups=groups, contrasts=contrasts, totals=totals)


def decision(summaries):
    cells = [row['hit'] for row in summaries.values()]
    if all(row['mean'] > .05 and row['low'] > 0 for row in cells):
        return 'ORIGINAL_ATTESTATION_GAIN'
    if all(row['mean'] < -.05 and row['high'] < 0 for row in cells):
        return 'EXCHANGED_ATTESTATION_GAIN'
    if all(row['low'] >= -.03 and row['high'] <= .03 for row in cells):
        return 'ATTESTATION_EQUIVALENT'
    return 'UNRESOLVED'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1240_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals = [], {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 300 and output_bytes < 32 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prepared, supports = [], {}
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            occurrences, pairs, result = prepare(frame, audit)
            supports[view] = result['support']
            prepared.append((index, view, occurrences, pairs, result))
        sufficient = all(support['passes'] for support in supports.values())
        for index, view, occurrences, pairs, result in prepared:
            if sufficient:
                result = evaluate(occurrences, pairs, result, index, audit)
            totals[view] = result.get('totals', {})
            summaries[view] = {name: item['summary'] for name, item in result.get('contrasts', {}).items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries) if sufficient else 'UNASSESSABLE_EXCHANGE_SUPPORT'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals'] and supports == producer['support']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, support=supports, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
