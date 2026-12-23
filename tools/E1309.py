"""Compare earlier and later spelling bridges with the donor held fixed."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1301 as order, E1306 as train

base, archive, prior = train.base, train.archive, train.prior
OUT = 'results/E1309'
REG = 'data/metadata/E1309_registration.json'
ORIGINAL = 'data/metadata/E1306_exposure_and_closure.json'


def index_lines(rows, budget):
    positions = Counter(train.locus_key(row) for row, _ in rows)
    sections = defaultdict(dict)
    for row, words in rows:
        budget()
        key = train.locus_key(row)
        if key is not None and positions[key] == 1:
            section, number = key
            sections[section][number] = row, words
    return sections


def matched_pools(slots, target, n):
    earlier = {target-number for number in slots if target-number >= 2}
    later = {number-target for number in slots if number-target >= 2}
    before, after = [], []
    for distance in sorted(earlier & later):
        pools = []
        for number in (target-distance, target+distance):
            row, words = slots[number]
            pools.append([(distance, row['source_index'], i+1, tuple(prior.mass.address.INDEX[g] for g in w))
                          for i, w in enumerate(words) if len(w) == n])
        count = min(len(pools[0]), len(pools[1]), 24-len(before))
        before.extend(pools[0][:count])
        after.extend(pools[1][:count])
        if len(before) == 24:
            break
    return before, after


def prepare(original, pairs, rows, budget):
    sections = index_lines(rows, budget)
    pool_cache, work = {}, {}
    selected, unmatched = [], []
    groups, different, discordant = set(), set(), set()
    counts = Counter()
    for row, job in pairs:
        budget()
        fold, context, donor, _ = job
        section, number = train.locus_key(row)
        group = row['group']
        key = section, number, len(donor)
        if key not in pool_cache:
            pool_cache[key] = matched_pools(sections[section], number, len(donor))
        pools = pool_cache[key]
        if not pools[0]:
            unmatched.append({k: row[k] for k in ('source_index', 'word_index', 'donor', 'page', 'group')})
            continue
        target = row['target']
        changed = prior.changes(donor, target)
        jobs, flags, sources = {}, {}, {}
        for side, pool in zip(order.SIDES, pools, strict=True):
            available = prior.anchors(donor, {item[-1] for item in pool})
            scoring_job = fold, context, donor, available
            if scoring_job not in work:
                work[scoring_job] = prior.candidate_count(available, len(base.UNITS))
            jobs[side] = scoring_job
            flags[side] = any(target[i] in available[i] for i in changed)
            sources[side] = [list(item[:3]) for item in pool]
        groups.add(group)
        if jobs['before'] != jobs['after']:
            counts['different'] += 1
            different.add(group)
        if flags['before'] != flags['after']:
            counts['discordant'] += 1
            discordant.add(group)
        selected.append((dict(row, ordered_flags=flags, matched_size=len(pools[0]), ordered_sources=sources), jobs))
    candidates = sum(work.values())
    factors = sum(len(key[2])*count for key, count in work.items())
    support = dict(original_pairs=len(pairs), pairs=len(selected), unmatched=len(unmatched), groups=len(groups),
                   different=counts['different'], different_groups=len(different),
                   discordant=counts['discordant'], discordant_groups=len(discordant),
                   jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(selected) >= 100 and len(groups) >= 12
                   and counts['different'] >= 60 and len(different) >= 10
                   and counts['discordant'] >= 30 and len(discordant) >= 8
                   and candidates <= 2000000 and factors <= 20000000)
    assert len(selected)+len(unmatched) == len(pairs)
    return dict(support=support, original_support=original['support'], excluded=original['excluded'],
                unmatched=unmatched, eligible=[row for row, _ in selected]), selected


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        previous, pairs = train.prepare(rows, excluded, budget)
        base.near(previous['support'], old_support[view], 'E1306 support')
        result, selected = prepare(previous, pairs, rows, budget)
        prepared[view] = result, selected, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = order.evaluate(*row, audit, 8000+i, budget)
    outcome = order.decide(summaries) if summaries else 'UNASSESSABLE_TARGET_SIDE_SUPPORT'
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
            base.near(result, base.readgz(producer_path), 'matched target-side bridge')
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
