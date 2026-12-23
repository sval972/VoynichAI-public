"""Score remaining lines after a fixed calibration line on each TRAIN leaf."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1316 as prior, E1318 as length

io = prior.io
OUT = 'results/E1319'
REG = 'data/metadata/E1319_registration.json'
VIEWS = prior.VIEWS
MODELS = ('anchor', 'length', 'annotated')
CONTRASTS = (('anchor', 'length'), ('annotated', 'anchor'), ('annotated', 'length'))


def frame_path(view):
    return f'results/E1155/v1/{view}/length_frame.json.gz'


def choose_anchors(frame, groups, view):
    rows = frame['rows']
    assert (len(rows), len(groups)) == prior.EXPECTED[view]
    by_group = defaultdict(list)
    for row in rows:
        assert row['analysis_role'] == 'train' and row['actual_glyphs_or_firstword_supplied'] is False
        assert type(row['source_index']) is int and row['source_index'] >= 0
        by_group[row['group']].append(row)
    assert len({r['source_index'] for r in rows}) == len(rows)
    assert set(by_group) == {g['group'] for g in groups}
    anchors = {}
    for g in groups:
        lines = by_group[g['group']]
        assert len(lines) == g['lines'] and all(row['fold'] == g['fold'] for row in lines)
        assert sum(r['observed_words'] for r in lines) == g['observed_words']
        anchors[g['group']] = min(lines, key=lambda r: r['source_index'])
    return anchors


def anchor_paths(view, row):
    suffix = f'v1/{view}/fold{row["fold"]}/prediction_{row["source_index"]}.json.gz'
    spell, shape = prior.SPELL+suffix, prior.SHAPE+suffix
    assert row['source_path'] == spell
    return spell, shape


def calibrated(group, anchor, words, full, shape, p):
    condition = {c: fsum((group['lengths'][c], full[c], -shape[c])) for c in prior.CLASSES}
    assert all(group['spelling'][c] <= condition[c]+1e-8 <= group['lengths'][c]+2e-8
               for c in prior.CLASSES)
    remaining = group['observed_words']-words
    assert remaining >= 0
    if group['lines'] == 1:
        assert remaining == 0
        assert max(abs(group['spelling'][c]-condition[c]) for c in prior.CLASSES) < 1e-8
        condition = dict(group['spelling'])
    return dict(group, condition=condition, scored_words=remaining, anchor=anchor,
                length_bin=length.length_bin(group['lengths'], p), anchor_bin=length.length_bin(condition, p))


def conditional(groups, priors, model, audit):
    bins = defaultdict(list)
    field = {'anchor':'anchor_bin', 'length':'length_bin', 'annotated':'cell'}[model]
    for row in groups:
        bins[row['fold'], row[field]].append(row)
    scores = []
    for (fold, _), rows in sorted(bins.items()):
        p = float(prior.Fraction(priors[str(fold)]))
        weights = log(p), log(1-p)
        terms = []
        for role in ('spelling', 'condition'):
            a, b = [w+fsum(r[role][c] for r in rows) for c, w in zip(prior.CLASSES, weights, strict=True)]
            terms.append(float(np.logaddexp(a, b)) if audit else prior.cohort.logsum((a, b)))
        score = terms[0]-terms[1]
        assert score <= 1e-8
        scores.append(score)
    return fsum(scores)


def contrasts(rows, priors, audit):
    words = sum(r['scored_words'] for r in rows)
    assert words > 0
    scores = {k: conditional(rows, priors, k, audit) for k in MODELS}
    return {a+'_'+b: (scores[a]-scores[b])/(log(2)*words) for a, b in CONTRASTS}


def support(rows):
    scored = [r for r in rows if r['scored_words']]
    n = sum(r['lines']-1 for r in scored)
    return dict(groups=len(rows), scored_groups=len(scored), scored_lines=n,
                scored_words=sum(r['scored_words'] for r in scored),
                singleton_groups=len(rows)-len(scored),
                reassigned_groups=sum(r['length_bin'] != r['anchor_bin'] for r in rows),
                length_bins=dict(Counter(r['length_bin'] for r in rows)),
                anchor_bins=dict(Counter(r['anchor_bin'] for r in rows)),
                passes=n >= 100 and len(scored) >= 10 and {r['fold'] for r in scored} == set(range(5)))


def summarize(rows, priors, seed, audit):
    by = [sorted((r for r in rows if r['fold'] == f), key=lambda r: r['group']) for f in range(5)]
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = [rng.integers(0, len(rs), size=(2000, len(rs))).tolist() for rs in by]
    draws = defaultdict(list)
    for i in range(2000):
        sample = [rs[j] for rs, ix in zip(by, indices, strict=True) for j in ix[i]]
        for k, value in contrasts(sample, priors, audit).items():
            draws[k].append(value)
    q = prior.oracle.quantile if audit else np.quantile
    summary = {k: dict(mean=v, low=float(q(draws[k], .025)), high=float(q(draws[k], .975)))
               for k, v in contrasts(rows, priors, audit).items()}
    return dict(summary=summary, indices=indices, draws=dict(draws))


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_ANCHOR_SUPPORT'
    values = [s['anchor_length'] for s in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in values):
        if all(s['annotated_anchor']['high'] < .01 for s in summaries.values()):
            return 'ANCHOR_MATCHES_ANNOTATION_AT_MARGIN'
        return 'ANCHOR_SPELLING_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in values):
        return 'LENGTH_ADVANTAGE'
    return 'UNRESOLVED'


def run(old, frames, read, manifests, split, fitting, audit):
    assert old['outcome'] == 'UNRESOLVED'
    views, summaries = {}, {}
    for view in VIEWS:
        packet = old['views'][view]
        groups, priors = packet['groups'], packet['priors']
        anchors = choose_anchors(frames[view], groups, view)
        rows = []
        for group in groups:
            row = anchors[group['group']]
            spell_path, shape_path = anchor_paths(view, row)
            spell, shape = read(spell_path), read(shape_path)
            assert all(row[k] == shape[k] for k in (*prior.IDENTITY, 'lengths', 'source_path', 'source_sha256'))
            words, full, lengths = prior.check_pair(spell, shape, spell_path, manifests['E1150'][spell_path],
                                                    split, fitting[view])
            ident = {k: row[k] for k in prior.IDENTITY}
            rows.append(calibrated(group, ident, words, full, lengths, priors[str(group['fold'])]))
        views[view] = dict(groups=rows, support=support(rows), priors=priors)
    if all(r['support']['passes'] for r in views.values()):
        for i, (view, result) in enumerate(views.items()):
            result['bootstrap'] = summarize(result['groups'], result['priors'], 1319000+i, audit)
            summaries[view] = result['bootstrap']['summary']
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = io.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('tools/', 'src/', 'tests/', 'data/metadata/', 'experiments/', 'logs/'))
        assert io.sha(path) == digest, path
    manifests = {}
    for study, digest in reg['manifest_sha256'].items():
        path = f'results/{study}/manifest.json'
        assert io.sha(path) == digest
        manifests[study] = io.load(path)['bindings']
    source = f'results/E1317/{phase}.json.gz'
    allowed = dict(reg['sources'][phase])
    assert set(allowed) == {source, *(frame_path(view) for view in VIEWS)}
    assert all(allowed[frame_path(v)] == manifests['E1155'][frame_path(v)] for v in VIEWS)
    assert reg['files_per_phase'] == 179 and reg['passes_per_file'] == dict(producer=1, auditor=1)
    if preflight:
        print(f'{phase}: archived scalar sources and prediction manifests bound')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        old = io.load(f'{OUT}/producer_complete.json')
        assert old['status'] == 'COMPLETE' and old['outputs'] == {producer_path: io.sha(producer_path)}
    io.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, manifest_sha256=reg['manifest_sha256']))
    start = time.monotonic()
    consumed = []

    def read(path):
        assert time.monotonic()-start < 300 and path in allowed and path not in consumed
        consumed.append(path)
        blob = (ROOT/path).read_bytes()
        assert len(blob) <= 8*1024**2 and hashlib.sha256(blob).hexdigest() == allowed[path]
        return json.loads(gzip.decompress(blob))

    try:
        old = read(source)
        frames = {view: read(frame_path(view)) for view in VIEWS}
        for view in VIEWS:
            for row in choose_anchors(frames[view], old['views'][view]['groups'], view).values():
                a, b = anchor_paths(view, row)
                allowed[a], allowed[b] = manifests['E1150'][a], manifests['E1155'][b]
        assert len(allowed) == reg['files_per_phase']
        io.write(f'{OUT}/{phase}_anchor_paths.json', allowed)
        result = run(old, frames, read, manifests, io.load('data/metadata/folio_split.json'),
                     io.load('data/metadata/E1155_preregistration.json')['fit_groups'], audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 300
        if audit:
            io.near(result, io.readgz(producer_path), 'one-line calibration')
        output = f'{OUT}/{phase}.json.gz'
        io.write(output, result, True)
        assert (ROOT/output).stat().st_size < 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs={output:io.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        io.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k:v for k,v in receipt.items() if k != 'sources_consumed'}, indent=2))
    except BaseException as error:
        io.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                 message=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
