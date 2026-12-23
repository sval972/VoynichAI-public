"""Recover agreed cuts against a one-cut interior relocation."""

from collections import defaultdict
from itertools import accumulate
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1277 as local

prior = local.prior
base, archive = prior.base, prior.archive
OUT = 'results/E1278'
EXPECTED = (470, 52, 22)
METRICS = ('word_local', 'local_uniform', 'word_uniform')


def relocations(lengths, audit):
    cuts = list(accumulate(lengths))[:-1]
    for i in range(1, len(lengths)-2):
        a, b = lengths[i:i+2]
        if a == b:
            yield dict(pair_index=i, recorded=cuts[i], relocated=None)
            continue
        if audit:
            before, after = cuts[i-1], cuts[i+1]
            moved = before+after-cuts[i]
            altered = [moved if j == i else cut for j, cut in enumerate(cuts)]
            new_lengths = local.length.mask_lengths(altered, sum(lengths))
        else:
            new_lengths = [*lengths[:i], b, a, *lengths[i+2:]]
            altered = list(accumulate(new_lengths))[:-1]
            moved = altered[i]
        assert a == new_lengths[i+1] and b == new_lengths[i]
        assert lengths[:i] == new_lengths[:i] and lengths[i+2:] == new_lengths[i+2:]
        assert sum(x != y for x, y in zip(cuts, altered, strict=True)) == 1
        yield dict(pair_index=i, recorded=cuts[i], relocated=moved, alternative_cuts=altered,
                   alternative_lengths=new_lengths)


def prepare(frames, audit, expected):
    pairs, result = prior.paired.matched_lines(frames, audit)
    old = result.pop('support')
    assert tuple(old[k] for k in ('matched', 'disputes', 'groups')) == expected
    queries, all_lines, fitting = [], [], []
    for left, right, disputed in pairs:
        if disputed:
            continue
        lengths = prior.masks.control.word_lengths(left, audit)
        assert lengths == prior.masks.control.word_lengths(right, audit)
        ledger = list(relocations(lengths, audit))
        ident = {k: left[k] for k in ('locus', 'page', 'group', 'fold')}
        ident['source_indices'] = [left['source_index'], right['source_index']]
        row = dict(ident, lengths=lengths, candidates=ledger)
        all_lines.append(row)
        fitting.append(left)
        if any(item['relocated'] is not None for item in ledger):
            queries.append((row, left))
    fit_counts = [sum(r['fold'] != fold for r in fitting) for fold in range(5)]
    groups = len({r['group'] for r, _ in queries})
    candidates = sum(c['relocated'] is not None for r in all_lines for c in r['candidates'])
    tied_lengths = sum(c['relocated'] is None for r in all_lines for c in r['candidates'])
    support = dict(matched=old['matched'], disputed=old['disputes'], agreed=len(fitting),
                   pairs=candidates, lines=len(queries), groups=groups, equal_length_pairs=tied_lengths,
                   fit_counts=fit_counts, passes=candidates >= 150 and len(queries) >= 100 and groups >= 15
                   and min(fit_counts) >= 100)
    result.update(support=support, agreed_lines=all_lines)
    return result, queries, fitting


def binary_score(ratio):
    a, b = (float(-np.logaddexp(0., -x)/prior.LOG2) for x in (ratio, -ratio))
    assert abs(float(np.logaddexp2(a, b))) < 1e-10
    return a, b


def score(row, source, model, gap, audit):
    glyphs = source['glyphs']
    glyph_names = local.stream(source)
    probabilities = (local.gap_audit.gap_probabilities(gap, glyph_names) if audit
                     else gap.probabilities(glyph_names))
    log_odds = local.log_gap_odds(probabilities)
    if audit:
        _, full, _, hazard = model
        mask_log = lambda lengths, _: prior.masks.fixed_mask_log(glyphs, lengths, full, hazard, base.AGE_CAP, True)
    else:
        table = prior.complete.segment_table(glyphs, model, audit)
        mask_log = lambda _, cuts: prior.complete.path_log(table, cuts)
    observed_cuts = list(accumulate(row['lengths']))[:-1]
    observed = mask_log(row['lengths'], observed_cuts)
    out = []
    for pair in row['candidates']:
        old, new = pair['recorded'], pair['relocated']
        if new is None:
            continue
        assert abs(old-new) > 0
        alternative = mask_log(pair['alternative_lengths'], pair['alternative_cuts'])
        word_ratio, local_ratio = observed-alternative, log_odds[old]-log_odds[new]
        word, neighbour = binary_score(word_ratio), binary_score(local_ratio)
        metrics = dict(word_local=word[0]-neighbour[0], local_uniform=neighbour[0]+1, word_uniform=word[0]+1)
        out.append(dict(pair_index=pair['pair_index'], word_log2=list(word), local_log2=list(neighbour),
                        word_log_ratio=word_ratio/prior.LOG2, local_log_ratio=local_ratio/prior.LOG2, metrics=metrics))
    return out


def evaluate(result, queries, fitting, audit, budget):
    models, fit_log = {}, []
    for fold in range(5):
        selected = [r for r in fitting if r['fold'] != fold]
        groups = sorted({r['group'] for r in selected})
        models[fold] = prior.masks.refit(selected, audit), local.fit_gap(selected, audit), groups
        fit_log.append(dict(fold=fold, lines=len(selected), groups=groups))
    scored, groups = [], defaultdict(list)
    decision_counts = {m: dict(agreed=0, moved=0, tied=0) for m in ('word', 'local')}
    for row, source in queries:
        budget()
        model, gap, fit_groups = models[row['fold']]
        assert row['group'] not in fit_groups
        pairs = score(row, source, model, gap, audit)
        ident = {k: row[k] for k in ('locus', 'page', 'group', 'fold')}
        scored.append(dict(ident, pairs=pairs))
        groups[row['group']].append({k: fsum(p['metrics'][k] for p in pairs)/len(pairs) for k in METRICS})
        for m, counts in decision_counts.items():
            for pair in pairs:
                ratio = pair[m+'_log_ratio']
                key = 'agreed' if ratio > 1e-10 else 'moved' if ratio < -1e-10 else 'tied'
                counts[key] += 1
    assert sum(len(r['pairs']) for r in scored) == result['support']['pairs']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in METRICS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(groups.items())]
        contrasts[key] = sampler(data, 1278000)
    result.update(scored=scored, fits=fit_log, contrasts=contrasts, decision_counts=decision_counts)
    return {key: val['summary'] for key, val in contrasts.items()}


def decide(summary):
    row = summary['word_local']
    if row['mean'] > .02 and row['low'] > 0:
        return 'WORD_RELOCATION_GAIN'
    if row['mean'] < -.02 and row['high'] < 0:
        return 'LOCAL_RELOCATION_GAIN'
    if row['low'] >= -.02 and row['high'] <= .02:
        return 'SIMILAR_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, budget, expected=EXPECTED):
    result, queries, fitting = prepare([read(view) for view in base.VIEWS], audit, expected)
    summary = evaluate(result, queries, fitting, audit, budget) if result['support']['passes'] else {}
    outcome = decide(summary) if summary else 'UNASSESSABLE_RELOCATION_SUPPORT'
    return dict(outcome=outcome, results={'paired': result}, summaries=summary)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1278_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert not reg['archives'][phase]
    allowed = reg['sources']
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

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'matched cut relocation')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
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
