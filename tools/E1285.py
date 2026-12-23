"""Score adjacency of two substitutions in equal-length neighboring words."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1284 as prior

base, archive, address, spaces = prior.base, prior.archive, prior.address, prior.spaces
OUT = 'results/E1285'
MODELS = ('cluster', 'spread', 'base')
CONTRASTS = (('cluster', 'spread'), ('cluster', 'base'), ('spread', 'base'))


def pairs(words):
    for i, (donor, target) in enumerate(zip(words, words[1:]), 1):
        if len(donor) != len(target):
            yield i, 'DIFFERENT_LENGTH', None
        elif len(target) < 3:
            yield i, 'TOO_SHORT', None
        else:
            changed = [j for j, (a, b) in enumerate(zip(donor, target, strict=True)) if a != b]
            if len(changed) != 2:
                yield i, 'NOT_TWO', None
            else:
                yield i, 'ELIGIBLE', changed


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    saved = {r['source_index']: r for r in old['rows']}
    assert len(lines) == len(old['rows']) == len(saved)
    raw = {r['source_index']: r['line'] for r in frame}
    cases, groups, categories = [], set(), defaultdict(set)
    counts, dispositions = Counter(), Counter()
    for line in lines:
        budget()
        ident = {k: line[k] for k in prior.prior.IDENTITY}
        old_line = saved[line['source_index']]
        assert all(old_line[k] == v for k, v in ident.items())
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old_line['event_sha256'] and len(events) == old_line['events']
        tail, _ = prior.prior.common.cut(events, audit)
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old_line['supplied_tail_words']
        words = [first, *tail]
        for i, status, changed in pairs(words):
            dispositions[status] += 1
            if status != 'ELIGIBLE':
                continue
            adjacent = changed[1]-changed[0] == 1
            kind = 'contiguous' if adjacent else 'separated'
            counts[kind] += 1
            categories[kind].add(line['group'])
            groups.add(line['group'])
            entry = dict(ident, word_index=i, length=len(words[i]), positions=changed, contiguous=adjacent)
            cases.append((entry, words[i-1], words[i]))
    names = ('contiguous', 'separated')
    support = dict(lines=len(lines), cases=len(cases), groups=len(groups),
                   categories={r: counts[r] for r in names},
                   category_groups={r: len(categories[r]) for r in names}, dispositions=dict(dispositions),
                   passes=len(cases) >= 100 and len(groups) >= 15
                   and all(counts[r] >= 20 and len(categories[r]) >= 8 for r in names))
    return dict(support=support, excluded=excluded, eligible=[r for r, _, _ in cases]), cases


def factor(model, n, pos, left, right, glyph):
    _, full, ages, hazard = model
    cell = left, right, glyph
    age = pos+1
    emit = (ages[age] if age in ages else full)[cell]
    h = 1. if age == base.AGE_CAP else hazard[cell]
    return np.log2(emit)+np.log2(h if age == n else 1-h)


def local_masses(donor, model):
    """Return one log partition term per pair of changed positions."""
    ids = [address.INDEX[g] for g in donor]
    ctx, space = ids[-1], address.INDEX[base.SPACE]
    n, v = len(ids), len(base.UNITS)
    others = [np.asarray([g for g in range(v) if g != val]) for val in ids]
    fixed = {j: ids[j] for j in range(n)}
    fixed.update({-2: ctx, -1: space})

    def values(pos, changes):
        return factor(model, n, pos, *(changes.get(i, fixed[i]) for i in range(pos-2, pos+1)))

    terms = [values(j, {}) for j in range(n)]
    full = fsum(terms)
    single = []
    for i, candidates in enumerate(others):
        parts = [values(j, {i: candidates})-terms[j] for j in range(i, min(i+3, n))]
        single.append(float(np.logaddexp2.reduce(sum(parts))))
    out = {}
    for i, j in combinations(range(n), 2):
        if j-i >= 3:
            out[i, j] = full+single[i]+single[j]
            continue
        choices = {i: others[i][:, None], j: others[j][None, :]}
        differences = [values(pos, choices)-terms[pos] for pos in range(i, min(j+3, n))]
        mass = sum(differences)
        assert mass.shape == (v-1, v-1)
        out[i, j] = full+float(np.logaddexp2.reduce(mass.ravel()))
    return out


def complete_masses(donor, model):
    ids = [address.INDEX[g] for g in donor]
    ctx, space = ids[-1], address.INDEX[base.SPACE]
    n, v = len(ids), len(base.UNITS)
    all_units = np.arange(v)
    out = {}
    for i, j in combinations(range(n), 2):
        a, b = [all_units[all_units != ids[p]] for p in (i, j)]
        words = np.tile(ids, ((v-1)**2, 1))
        words[:, i], words[:, j] = np.repeat(a, v-1), np.tile(b, v-1)
        previous = np.column_stack((np.full(len(words), space), words[:, :-1]))
        earlier = np.column_stack((np.full(len(words), ctx), previous[:, :-1]))
        logs = np.zeros(len(words))
        for p in range(n):
            logs += factor(model, n, p, earlier[:, p], previous[:, p], words[:, p])
        out[i, j] = float(np.logaddexp2.reduce(logs))
    return out


def predict(donor, target, positions, model, audit):
    masses = complete_masses(donor, model) if audit else local_masses(donor, model)
    assert len(masses) == len(donor)*(len(donor)-1)//2
    flags = {k: int(k[1]-k[0] == 1) for k in masses}
    z = prior.prior.prior.logsum(list(masses.values()))
    z_cluster = prior.prior.prior.logsum([v+flags[k] for k, v in masses.items()])
    z_spread = prior.prior.prior.logsum([v+1-flags[k] for k, v in masses.items()])
    changed = tuple(i for i, (a, b) in enumerate(zip(donor, target, strict=True)) if a != b)
    assert tuple(positions) == changed and changed in masses
    contiguous = flags[changed]
    p = prior.prior.direct_word_log(target, donor[-1], model)
    logs = dict(cluster=p+contiguous-z_cluster, spread=p+1-contiguous-z_spread, base=p-z)
    probability = fsum(2**(v-z) for k, v in masses.items() if flags[k])
    assert 0 < probability < 1 and all(v <= 1e-10 for v in logs.values())
    return dict(logs=logs, base_contiguous_probability=probability,
                pair_mass_logs=[[i, j, v] for (i, j), v in masses.items()],
                normalizers=dict(cluster=z_cluster, spread=z_spread, base=z))


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups = [], defaultdict(list)
    for entry, donor, target in cases:
        budget()
        fold, group = entry['fold'], entry['group']
        assert group not in fitting[fold]
        predicted = predict(donor, target, entry['positions'], models[fold], audit)
        logs = predicted['logs']
        gains = {a+'_'+b: logs[a]-logs[b] for a, b in CONTRASTS}
        groups[group].append(gains)
        rows.append(dict(entry, donor=list(donor), target=list(target), gains=gains, **predicted))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1285000+index)
    totals = dict(observed=sum(r['contiguous'] for r in rows),
                  expected=fsum(r['base_contiguous_probability'] for r in rows))
    result.update(scored=rows, contrasts=contrasts, contiguous_totals=totals)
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
            return a.upper()+'_CLUSTERING_ADVANTAGE'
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
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_CLUSTERING_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1285_registration.json')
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
            base.near(result, base.readgz(producer_path), 'double substitution clustering')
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
