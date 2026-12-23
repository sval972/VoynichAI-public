"""Test local replacement history while preserving exact-repeat probabilities."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1309 as lines, E1313 as prior

base, archive, mass, train = prior.base, prior.archive, prior.mass, prior.train
OUT = 'results/E1314'
REG = 'data/metadata/E1314_registration.json'
ORIGINAL = 'data/metadata/E1313_exposure_and_closure.json'
NAMES = {'bridge': 'same', 'unbridged': 'different', 'base': 'exact'}
CONTRASTS = tuple(combinations(NAMES.values(), 2))


def identity(row):
    return row['source_index'], row['word_index']


def history_key(row):
    section, _ = train.locus_key(row)
    return section, row['length'], row['position'], row['source_sign']


def lag_band(distance):
    return 0 if distance <= 4 else 1 if distance <= 8 else 2


def matched_history(records, row):
    _, target = train.locus_key(row)
    bands = [([], []), ([], []), ([], [])]
    seen = set()
    for number, old in records:
        distance = target-number
        if distance < 2:
            continue
        key = identity(old)
        side = int(old['skeleton'] != row['skeleton'])
        if (side, key) not in seen:
            seen.add((side, key))
            bands[lag_band(distance)][side].append((distance, *key, old['target_sign']))
    same, different = [], []
    for a, b in bands:
        n = min(len(a), len(b), 24-len(same))
        same.extend(a[:n])
        different.extend(b[:n])
        if len(same) == 24:
            break
    return same, different


def exact_counts(slots, number, n):
    glyph = mass.address.INDEX.__getitem__
    return Counter(tuple(map(glyph, word)) for label, (_, words) in slots.items()
                   if label <= number-2 for word in words if len(word) == n)


def count_sets(counts, source):
    groups = defaultdict(list)
    for glyph, count in enumerate(counts):
        if glyph != source:
            groups[count].append(glyph)
    return groups.values()


def unequal(counts, source, a, b, n):
    for group in count_sets(counts, source):
        ratios = {(n+a[g], n+b[g]) for g in group}
        first, second = next(iter(ratios))
        if any(x*second != y*first for x, y in ratios):
            return True
    return False


def prepare(original, records, rows, budget):
    sections = lines.index_lines(rows, budget)
    histories = defaultdict(list)
    for row in records:
        _, n = train.locus_key(row)
        histories[history_key(row)].append((n, row))
    for group in histories.values():
        group.sort(key=lambda item: (-item[0], *identity(item[1]), item[1]['donor']))
    selected, unmatched, cache = [], [], {}
    informative = []
    v = len(base.UNITS)
    for row in records:
        budget()
        same, different = matched_history(histories[history_key(row)], row)
        if not same:
            unmatched.append(dict(source_index=row['source_index'], word_index=row['word_index'],
                                  donor=list(row['donor']), group=row['group']))
            continue
        section, number = train.locus_key(row)
        donor, j, source = row['donor'], row['position'], row['source_sign']
        key = section, number, len(donor)
        if key not in cache:
            counts = exact_counts(sections[section], number, len(donor))
            cache[key] = counts, sum(counts.values())
        counts, total = cache[key]
        assert total > 0
        exact = [counts[donor[:j]+(g,)+donor[j+1:]] for g in range(v)]
        a, b = [Counter(x[-1] for x in history) for history in (same, different)]
        n = len(same)
        differs = unequal(exact, source, a, b, n)
        if differs:
            informative.append(row)
        selected.append(dict(row, donor=list(donor), skeleton=list(row['skeleton']),
                             exact_counts=exact, exact_total=total, informative=differs, matches=n,
                             same=[list(x) for x in same], different=[list(x) for x in different]))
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


def predict(p, row, audit):
    counts = row['exact_counts']
    source = row['source_sign']
    exact = p*(1+np.asarray(counts)/row['exact_total'])
    exact /= fsum(exact)
    laws = {'exact': exact}
    for name in ('same', 'different'):
        history = Counter(entry[-1] for entry in row[name])
        weights = np.array([1+history[g]/row['matches'] for g in range(len(p))])
        weighted = exact*weights
        law = np.zeros_like(exact)
        for group in count_sets(counts, source):
            if audit:
                before = fsum(exact[i] for i in group)
                after = fsum(weighted[i] for i in group)
                for i in group:
                    law[i] = weighted[i]*before/after
            else:
                law[group] = weighted[group]*(fsum(exact[group])/fsum(weighted[group]))
            assert abs(fsum(law[group])-fsum(exact[group])) < 1e-12
        laws[name] = law
    return laws


def evaluate(result, records, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit)
              for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) | set(aged['fits'][str(f)]['groups'])
               for f in range(5)}
    rows, groups, kernels, cache = [], defaultdict(list), {}, {}
    for row in records:
        budget()
        fold, n, group = (row[k] for k in ('fold', 'length', 'group'))
        assert group not in fitting[fold]
        donor = tuple(row['donor'])
        key = fold, donor, row['position'], row['context']
        if key not in cache:
            if (fold, n) not in kernels:
                kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
            cache[key] = prior.baseline(*key[1:], kernels[fold, n], audit)
        laws = predict(cache[key], row, audit)
        scores = {k: log2(p[row['target_sign']]/laws['exact'][row['target_sign']]) for k, p in laws.items()}
        groups[group].append(scores)
        rows.append(dict(row, scores=scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1314000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_LOCAL_REPLACEMENT_HISTORY'
    mapped = {v: {a+'_'+b: s[NAMES[a]+'_'+NAMES[b]] for a, b in train.prior.CONTRASTS}
              for v, s in summaries.items()}
    outcome = train.prior.decide(mapped)
    winner = outcome.split('_')[0].lower()
    return NAMES[winner].upper()+'_HISTORY_ADVANTAGE' if winner in NAMES else outcome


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
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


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
            base.near(result, base.readgz(producer_path), 'local replacement history')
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
