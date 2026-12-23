"""Condition on a single substitution and test its position."""

from collections import Counter, defaultdict
import hashlib
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1282 as prior

base, archive, address, spaces = prior.base, prior.archive, prior.address, prior.spaces
OUT = 'results/E1284'
MODELS = ('edge', 'inner', 'base')
CONTRASTS = (('edge', 'inner'), ('edge', 'base'), ('inner', 'base'))


def pairs(words):
    for i, (donor, target) in enumerate(zip(words, words[1:]), 1):
        if len(donor) != len(target):
            yield i, 'DIFFERENT_LENGTH', None
        elif len(target) < 3:
            yield i, 'TOO_SHORT', None
        else:
            changed = [j for j, (a, b) in enumerate(zip(donor, target, strict=True)) if a != b]
            if len(changed) != 1:
                yield i, 'ZERO_OR_MULTIPLE', None
            else:
                yield i, 'ELIGIBLE', changed[0]


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    saved = {r['source_index']: r for r in old['rows']}
    assert len(lines) == len(old['rows']) == len(saved)
    raw = {r['source_index']: r['line'] for r in frame}
    cases, groups, categories = [], set(), defaultdict(set)
    categories_count, dispositions = Counter(), Counter()
    for line in lines:
        budget()
        ident = {k: line[k] for k in prior.IDENTITY}
        old_line = saved[line['source_index']]
        assert all(old_line[k] == v for k, v in ident.items())
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old_line['event_sha256'] and len(events) == old_line['events']
        tail, _ = prior.common.cut(events, audit)
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old_line['supplied_tail_words']
        words = [first, *tail]
        for i, status, changed in pairs(words):
            dispositions[status] += 1
            if status != 'ELIGIBLE':
                continue
            length = len(words[i])
            side = 'first' if changed == 0 else 'last' if changed == length-1 else 'inner'
            role = 'inner' if side == 'inner' else 'edge'
            entry = dict(ident, word_index=i, length=length, position=changed, side=side)
            categories[role].add(line['group'])
            categories_count[role] += 1
            groups.add(line['group'])
            cases.append((entry, words[i-1], words[i]))
    support = dict(lines=len(lines), cases=len(cases), groups=len(groups),
                   categories={r: categories_count[r] for r in ('edge', 'inner')},
                   category_groups={r: len(categories[r]) for r in ('edge', 'inner')},
                   dispositions=dict(dispositions), passes=len(cases) >= 60 and len(groups) >= 12
                   and all(categories_count[r] >= 10 and len(categories[r]) >= 6 for r in ('edge', 'inner')))
    return dict(support=support, excluded=excluded, eligible=[r for r, _, _ in cases]), cases


def alternatives(donor):
    for j, g in enumerate(donor):
        for new in base.UNITS:
            if new != g:
                yield j, donor[:j]+(new,)+donor[j+1:]


def local_candidate_logs(donor, model):
    _, full, ages, hazard = model
    def factor(word, j):
        left = address.INDEX[word[j-2]] if j >= 2 else address.INDEX[base.SPACE if j else donor[-1]]
        right = address.INDEX[word[j-1]] if j else address.INDEX[base.SPACE]
        cell = left, right, address.INDEX[word[j]]
        age = j+1
        emit = ages[age][cell] if age in ages else full[cell]
        h = 1. if age == base.AGE_CAP else hazard[cell]
        return log2(float(emit))+log2(float(h if j+1 == len(word) else 1-h))

    terms = [factor(donor, j) for j in range(len(donor))]
    baseline = fsum(terms)
    for j, word in alternatives(donor):
        affected = range(j, min(j+3, len(donor)))
        yield j, word, baseline+fsum(factor(word, i)-terms[i] for i in affected)


def candidate_logs(donor, model, audit):
    if audit:
        for i in range(len(donor)):
            for unit in base.UNITS:
                if unit == donor[i]:
                    continue
                word = tuple(unit if j == i else g for j, g in enumerate(donor))
                yield i, word, prior.direct_word_log(word, donor[-1], model)
    else:
        yield from local_candidate_logs(donor, model)


def predict(donor, target, model, audit):
    masses = [[] for _ in donor]
    target_log = None
    for j, word, log_mass in candidate_logs(donor, model, audit):
        masses[j].append(log_mass)
        if word == target:
            assert target_log is None
            target_log = log_mass, j
    assert target_log is not None and all(len(v) == len(base.UNITS)-1 for v in masses)
    p, j = target_log
    by_position = [prior.prior.logsum(row) for row in masses]
    z = prior.prior.logsum(by_position)
    z_edge = prior.prior.logsum([v+int(i in (0, len(donor)-1)) for i, v in enumerate(by_position)])
    z_inner = prior.prior.logsum([v+int(0 < i < len(donor)-1) for i, v in enumerate(by_position)])
    edge = int(j in (0, len(donor)-1))
    logs = dict(edge=p+edge-z_edge, inner=p+1-edge-z_inner, base=p-z)
    positions = [2**(v-z) for v in by_position]
    assert abs(fsum(positions)-1) < 1e-10 and all(v <= 1e-10 for v in logs.values())
    return dict(logs=logs, normalizers=dict(edge=z_edge, inner=z_inner, base=z),
                base_position_probability=positions)


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    scored, groups = [], defaultdict(list)
    for entry, donor, target in cases:
        budget()
        fold, group = entry['fold'], entry['group']
        assert group not in fitting[fold]
        prediction = predict(donor, target, models[fold], audit)
        logp = prediction['logs']
        gains = {a+'_'+b: logp[a]-logp[b] for a, b in CONTRASTS}
        groups[group].append(gains)
        scored.append(dict(entry, donor=list(donor), target=list(target), gains=gains, **prediction))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        rows = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(rows, 1284000+index)
    totals = dict(observed=dict(Counter(r['side'] for r in scored)),
                  expected_first=fsum(r['base_position_probability'][0] for r in scored),
                  expected_last=fsum(r['base_position_probability'][-1] for r in scored))
    result.update(scored=scored, contrasts=contrasts, position_totals=totals)
    return {k: v['summary'] for k, v in contrasts.items()}


def decide(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .02 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.02 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_SUBSTITUTION_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        prepared[view] = (*prepare(frame, aged, audit, budget), original, aged)
    results = {v: value[0] for v, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, i, budget)
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_SUBSTITUTION_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1284_registration.json')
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
            base.near(result, base.readgz(producer_path), 'single substitution position')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
