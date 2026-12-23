"""Compare frequency, distinct-type and lexical allocation of within-line reuse."""

from collections import Counter, defaultdict
import hashlib
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1210 as prior
from tools.E1210 import address, archive, base, common, spaces

OUT = 'results/E1282'
RATE = prior.RATE
MODELS = ('count', 'type', 'lex')
CONTRASTS = (('count', 'type'), ('count', 'lex'), ('type', 'lex'))
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')


def prefix_targets(words, audit):
    prefix = Counter()
    for i, target in enumerate(words):
        if audit:
            prefix = Counter(words[:i])
        if len(prefix) > 1 and len(set(prefix.values())) > 1:
            yield i, target, words[i-1][-1], dict(prefix)
        if not audit:
            prefix[target] += 1


def prepare(frame, old, audit, budget):
    lines, excluded = base.project(frame, audit)
    prior_lines = {r['source_index']: r for r in old['rows']}
    assert len(lines) == len(old['rows']) == len(prior_lines)
    raw = {r['source_index']: r['line'] for r in frame}
    cases, groups, reused_groups = [], set(), set()
    reused = 0
    for line in lines:
        budget()
        identity = {k: line[k] for k in IDENTITY}
        previous = prior_lines[line['source_index']]
        assert all(previous[k] == v for k, v in identity.items())
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == previous['event_sha256'] and len(events) == previous['events']
        tail, _ = common.cut(events, audit)
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == previous['supplied_tail_words'] == line['supplied_tail_words']
        for i, target, context, prefix in prefix_targets([first, *tail], audit):
            flag = target in prefix
            groups.add(line['group'])
            if flag:
                reused += 1
                reused_groups.add(line['group'])
            entry = dict(identity, word_index=i, reused=flag, distinct=len(prefix), prefix_words=sum(prefix.values()))
            cases.append((entry, target, context, prefix))
    support = dict(lines=len(lines), targets=len(cases), groups=len(groups), reused=reused,
                   reused_groups=len(reused_groups),
                   passes=len(cases) >= 100 and len(groups) >= 12 and reused >= 20 and len(reused_groups) >= 8)
    return dict(support=support, excluded=excluded, eligible=[c[0] for c in cases]), cases


def allocation(target, prefix, log_word, audit):
    seen_logs = {word: log_word(word) for word in prefix}
    seen_log = prior.logsum(list(seen_logs.values()))
    seen_base = 2**seen_log
    assert 0 <= seen_base <= 1+1e-10
    if audit:
        types = list(prefix)
        expanded = [word for word, n in prefix.items() for _ in range(n)]
        q = dict(count=expanded.count(target)/len(expanded), type=types.count(target)/len(types))
    else:
        q = dict(count=prefix.get(target, 0)/sum(prefix.values()), type=int(target in prefix)/len(prefix))
    log_q = {m: log2(p) if p else float('-inf') for m, p in q.items()}
    log_q['lex'] = seen_logs[target]-seen_log if target in seen_logs else float('-inf')
    q['lex'] = 2**log_q['lex']
    rate = float(RATE)
    exact_mass = (1-rate)*seen_base+rate
    assert abs(fsum(2**(p-seen_log) for p in seen_logs.values())-1) < 1e-10
    baseline = seen_logs[target] if target in seen_logs else log_word(target)
    paid = baseline+log2(1-rate)
    if audit:
        # Scalar max factoring avoids underflow in the target probability.
        logs = {}
        for model, p in log_q.items():
            logs[model] = prior.logsum([paid, log2(rate)+p])
    else:
        logs = {m: float(np.logaddexp2(paid, log2(rate)+p)) for m, p in log_q.items()}
    assert all(p <= 1e-10 for p in logs.values())
    return dict(logs=logs, allocation=q, seen_probability=exact_mass, base_seen_probability=seen_base)


def direct_word_log(word, context, model):
    _, full, ages, hazard = model
    logs = []
    for cell, age, stop in base.events(((context,), word), True):
        index = tuple(address.INDEX[g] for g in cell)
        emit = ages[age][index] if age in ages else full[index]
        end = 1. if age == base.AGE_CAP else hazard[index]
        logs.append(log2(float(emit))+log2(float(end if stop else 1-end)))
    return fsum(logs)


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {fold: spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
              for fold in range(5)}
    fitting = {fold: set(original['folds'][str(fold)]['groups']) for fold in range(5)}
    scored, groups, reused_scores = [], defaultdict(list), defaultdict(list)
    for entry, target, context, prefix in cases:
        budget()
        group, fold = entry['group'], entry['fold']
        assert group not in fitting[fold]
        model = models[fold]
        def word_log(word):
            return (direct_word_log(word, context, model) if audit
                    else prior.anchor_log(word, address.INDEX[context], model))

        score = allocation(target, prefix, word_log, audit)
        logs = score['logs']
        gains = {a+'_'+b: logs[a]-logs[b] for a, b in CONTRASTS}
        scored.append(dict(entry, counts=[[list(w), n] for w, n in sorted(prefix.items())],
                           word=list(target), context=context, gains=gains, **score))
        groups[group].append(gains)
        if entry['reused']:
            reused_scores[group].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts, descriptive = {}, {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1282000+index)
        descriptive[key] = fsum(fsum(r[key] for r in rs)/len(rs) for rs in reused_scores.values())/len(reused_scores)
    result.update(scored=scored, contrasts=contrasts, reused_only_descriptive=descriptive)
    return {k: v['summary'] for k, v in contrasts.items()}


def decide(summaries):
    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            r = s[a+'_'+b]
            return r['mean'] > .01 and r['low'] > 0
        r = s[b+'_'+a]
        return r['mean'] < -.01 and r['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_REUSE_ADVANTAGE'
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
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_REUSE_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1282_registration.json')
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
            base.near(result, base.readgz(producer_path), 'count-weighted reuse')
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
