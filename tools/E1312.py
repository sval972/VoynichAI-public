"""Compare local glyph exchanges and two replacements at a fixed edit count."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1306 as train

base, archive, prior = train.base, train.archive, train.prior
mass, length = prior.mass, prior.length
OUT = 'results/E1312'
REG = 'data/metadata/E1312_registration.json'
ORIGINAL = 'data/metadata/E1306_exposure_and_closure.json'
NAMES = {'bridge': 'swap', 'unbridged': 'replace', 'base': 'base'}
CONTRASTS = tuple(combinations(NAMES.values(), 2))


def exchanges(donor, audit):
    words = []
    for i, j in combinations(range(len(donor)), 2):
        if donor[i] == donor[j]:
            continue
        if audit:
            words.append(donor[:i]+(donor[j],)+donor[i+1:j]+(donor[i],)+donor[j+1:])
        else:
            candidate = list(donor)
            candidate[i], candidate[j] = candidate[j], candidate[i]
            words.append(tuple(candidate))
    return words


def is_swap(donor, target, audit):
    i, j = prior.changes(donor, target)
    if audit:
        return Counter(donor) == Counter(target)
    return donor[i] == target[j] and donor[j] == target[i]


def prepare(original, pairs, audit, budget):
    work, groups, rows = {}, set(), []
    observed, mutable_groups = Counter(), defaultdict(set)
    for row, (fold, context, donor, _) in pairs:
        budget()
        job = fold, context, donor
        if job not in work:
            work[job] = sum(a != b for a, b in combinations(donor, 2))
        alternatives = work[job]
        assert 0 <= alternatives < row['shell']
        swap = is_swap(donor, row['target'], audit)
        if alternatives:
            observed[swap] += 1
            mutable_groups[swap].add(row['group'])
        else:
            assert not swap
        groups.add(row['group'])
        rows.append((dict(row, swap=swap, swap_alternatives=alternatives), job))
    candidates = sum(work.values())
    factors = sum(len(job[2])*count for job, count in work.items())
    support = dict(pairs=len(rows), groups=len(groups), mutable_swaps=observed[True],
                   mutable_replacements=observed[False], swap_groups=len(mutable_groups[True]),
                   replacement_groups=len(mutable_groups[False]),
                   deterministic_replacements=len(rows)-sum(observed.values()),
                   distinct_jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(rows) >= 100 and len(groups) >= 10
                   and all(observed[b] >= 15 and len(mutable_groups[b]) >= 6 for b in (True, False))
                   and candidates <= 2000000 and factors <= 20000000)
    return dict(support=support, original_support=original['support'], excluded=original['excluded'],
                eligible=[row for row, _ in rows]), rows


def probability(donor, context, weights, scales, count, audit):
    words = exchanges(donor, audit)
    assert len(words) == len(set(words)) == count
    if not words:
        return 0.
    v = weights[0].shape[2]
    history = np.column_stack((np.full(count, context), np.full(count, v), words))
    mass_of_words = np.ones(count)
    indices = range(len(weights)-1, -1, -1) if audit else range(len(weights))
    for i in indices:
        mass_of_words *= weights[i][tuple(history[:, i:i+3].T)]/scales[i]
    recurrence = mass.backward if audit else mass.forward
    shell = recurrence(donor, context, weights)[2]
    p = fsum(mass_of_words)/shell
    assert 0 < p < 1
    return p


def evaluate(result, pairs, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit)
              for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) | set(aged['fits'][str(f)]['groups'])
               for f in range(5)}
    rows, groups, kernels, scales, cache = [], defaultdict(list), {}, {}, {}
    for row, job in pairs:
        budget()
        fold, context, donor = job
        assert row['group'] not in fitting[fold]
        if job not in cache:
            n = len(donor)
            if (fold, n) not in kernels:
                kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
            weights = kernels[fold, n]
            skey = fold, n, context
            if skey not in scales:
                scales[skey] = length.length_scales(weights, context, audit)
            cache[job] = probability(donor, context, weights, scales[skey], row['swap_alternatives'], audit)
        p = cache[job]
        scores = {NAMES[k]: value for k, value in prior.scores(row['swap'], p).items()}
        groups[row['group']].append(scores)
        rows.append(dict(row, expected_swap=p, scores=scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1312000+index))
    result.update(scored=rows, contrasts=contrasts, observed_swaps=sum(r['swap'] for r in rows),
                  expected_swaps=fsum(r['expected_swap'] for r in rows))
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_SWAP_SUPPORT'
    mapped = {v: {a+'_'+b: s[NAMES[a]+'_'+NAMES[b]] for a, b in prior.CONTRASTS}
              for v, s in summaries.items()}
    outcome = prior.decide(mapped)
    winner = outcome.split('_')[0].lower()
    return NAMES[winner].upper()+'_EXCHANGE_ADVANTAGE' if winner in NAMES else outcome


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        previous, pairs = train.prepare(rows, excluded, budget)
        base.near(previous['support'], old_support[view], 'E1306 support')
        result, selected = prepare(previous, pairs, audit, budget)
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
            base.near(result, base.readgz(producer_path), 'two-glyph swap')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
