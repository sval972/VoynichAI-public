"""Compare recency ranks among older same-line word types."""

from collections import defaultdict
from fractions import Fraction
import hashlib
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1282 as prior

base, archive, address, spaces = prior.base, prior.archive, prior.address, prior.spaces
OUT = 'results/E1283'
MODELS = ('recent', 'old', 'type')
CONTRASTS = (('recent', 'old'), ('recent', 'type'), ('old', 'type'))
RATE = prior.RATE


def older_targets(words, audit):
    last = {}
    for i, target in enumerate(words):
        if audit:
            # An already-seen type in the two latest slots is ineligible even
            # if an earlier occurrence could otherwise be ranked.
            visited = set(words[max(0, i-2):i])
            ranked = []
            for j in range(i-3, -1, -1):
                w = words[j]
                if w not in visited:
                    ranked.append((w, j))
                    visited.add(w)
        else:
            ranked = sorted(((w, j) for w, j in last.items() if j <= i-3), key=lambda t: -t[1])
        if len(ranked) >= 2:
            yield i, target, words[i-1][-1], ranked
        last[target] = i


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    saved = {r['source_index']: r for r in old['rows']}
    assert len(lines) == len(old['rows']) == len(saved)
    raw = {r['source_index']: r['line'] for r in frame}
    cases, groups, reused_groups = [], set(), set()
    reused = 0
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
        for i, target, context, ranked in older_targets([first, *tail], audit):
            rank = next((r for r, (word, _) in enumerate(ranked, 1) if word == target), None)
            groups.add(line['group'])
            if rank is not None:
                reused += 1
                reused_groups.add(line['group'])
            entry = dict(ident, word_index=i, candidates=len(ranked), target_rank=rank,
                         donor_indices=[j for _, j in ranked])
            cases.append((entry, target, context))
    support = dict(lines=len(lines), targets=len(cases), groups=len(groups), reused=reused,
                   reused_groups=len(reused_groups),
                   passes=len(cases) >= 200 and len(groups) >= 15 and reused >= 25 and len(reused_groups) >= 8)
    return dict(support=support, excluded=excluded, eligible=[r for r, _, _ in cases]), cases


def rank_mass(k, rank, audit):
    assert k >= 2 and (rank is None or 1 <= rank <= k)
    if rank is None:
        return dict.fromkeys(MODELS, Fraction(0))
    total = sum(range(1, k+1)) if audit else k*(k+1)//2
    return dict(recent=Fraction(k+1-rank, total), old=Fraction(rank, total), type=Fraction(1, k))


def mixture(log_base, k, rank, audit):
    q = rank_mass(k, rank, audit)
    b = log_base+log2(1-float(RATE))
    if audit:
        scores = {m: prior.prior.logsum([b, log2(float(RATE*p))]) if p else b for m, p in q.items()}
    else:
        scores = {m: float(np.logaddexp2(b, log2(float(RATE*p)))) if p else b for m, p in q.items()}
    return scores


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {fold: spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
              for fold in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    scored, groups, reused = [], defaultdict(list), defaultdict(list)
    for entry, word, context in cases:
        budget()
        fold, group = entry['fold'], entry['group']
        assert group not in fitting[fold]
        model = models[fold]
        log_base = (prior.direct_word_log(word, context, model) if audit
                    else prior.prior.anchor_log(word, address.INDEX[context], model))
        rank = entry['target_rank']
        logs = mixture(log_base, entry['candidates'], rank, audit)
        values = {a+'_'+b: logs[a]-logs[b] for a, b in CONTRASTS}
        groups[group].append(values)
        if rank is not None:
            reused[group].append(values)
        scored.append(dict(entry, base_log=log_base, model_logs=logs, gains=values))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts, descriptive = {}, {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1283000+index)
        descriptive[key] = fsum(fsum(r[key] for r in rs)/len(rs) for rs in reused.values())/len(reused)
    result.update(scored=scored, contrasts=contrasts, reused_only_descriptive=descriptive)
    return {k: v['summary'] for k, v in contrasts.items()}


def decide(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_RECENCY_ADVANTAGE'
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
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_RECENCY_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1283_registration.json')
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
            base.near(result, base.readgz(producer_path), 'older-word recency')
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
