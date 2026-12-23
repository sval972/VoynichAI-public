"""Compare leaf and cohort spelling laws conditional on exact word lengths."""

from collections import defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
from math import fsum, isfinite
from pathlib import Path
import re
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import cohort_shape_calibration as cohort
from tools import E1157_oracle as oracle, E1180_io as io

OUT = 'results/E1316'
REG = 'data/metadata/E1316_registration.json'
VIEWS = ('ZL_EVA', 'IT_EVA')
CLASSES = ('A', 'B')
IDENTITY = ('source_index', 'locus', 'page', 'group', 'fold')
SHAPE = 'results/E1155/'
SPELL = 'results/E1150/'
PAIR = re.compile(r'results/E115[05]/v1/(ZL_EVA|IT_EVA)/fold[0-4]/prediction_[0-9]+\.json\.gz')
SCALAR = re.compile(r'results/E1157/v1/(ZL_EVA|IT_EVA)/scalar_leaf_frame\.json\.gz')
EXPECTED = {'ZL_EVA': (682, 43), 'IT_EVA': (1575, 45)}


def selected(manifests):
    pairs = {}
    for view, (count, _) in EXPECTED.items():
        shapes = sorted(p for p in manifests['E1155'] if PAIR.fullmatch(p) and f'/{view}/' in p)
        spells = {p for p in manifests['E1150'] if PAIR.fullmatch(p) and f'/{view}/' in p}
        assert len(shapes) == count and {SPELL+p[len(SHAPE):] for p in shapes} == spells
        pairs[view] = [(SPELL+p[len(SHAPE):], p) for p in shapes]
        assert f'results/E1157/v1/{view}/scalar_leaf_frame.json.gz' in manifests['E1157']
    return pairs


def check_pair(spell, shape, spell_path, spell_digest, split, fitting):
    assert all(spell[k] == shape[k] for k in IDENTITY)
    g, f = spell['group'], spell['fold']
    assert split[g]['split'] == 'train' and spell['page'] in split[g]['pages']
    assert type(f) is int and f in range(5) and g not in fitting[str(f)]
    assert spell_path.endswith(f'/fold{f}/prediction_{spell["source_index"]}.json.gz')
    assert shape['analysis_role'] == 'train' and shape['actual_glyphs_or_firstword_supplied'] is False
    assert spell['firstword_spelling_or_length_input'] is False
    assert shape['source_path'] == spell_path and shape['source_sha256'] == spell_digest
    n = spell['K']-1
    assert shape['observed_words'] == n == len(shape['lengths']) == shape['K']-1 and n >= 2
    assert all(type(x) is int and x > 0 for x in shape['lengths'])
    assert spell['observed_glyphs'] == sum(shape['lengths'])
    full = spell['component_log_probabilities']['FULL_PROFILE']
    lengths = shape['component_log_probabilities']
    assert set(full) == set(lengths) == set(CLASSES)
    assert all(isfinite(full[c]) and isfinite(lengths[c]) and full[c] <= lengths[c]+1e-10
               and lengths[c] <= 1e-10 for c in CLASSES)
    return n, full, lengths


def assemble(view, pairs, read, manifests, split, fitting, audit):
    scalar = read(f'results/E1157/v1/{view}/scalar_leaf_frame.json.gz')
    priors = scalar['priors']
    assert set(priors) == set(map(str, range(5))) and all(0 < Fraction(p) < 1 for p in priors.values())
    archived = {g['group']: g for g in scalar['groups']}
    grouped = defaultdict(list)
    indices = set()
    for full_path, shape_path in reversed(pairs) if audit else pairs:
        spell, shape = read(full_path), read(shape_path)
        words, full, lengths = check_pair(spell, shape, full_path, manifests['E1150'][full_path], split, fitting)
        assert spell['source_index'] not in indices
        indices.add(spell['source_index'])
        old = archived[spell['group']]
        assert old['source_bindings'][shape_path] == manifests['E1155'][shape_path]
        assert old['fold'] == spell['fold'] and old['analysis_role'] == 'train'
        grouped[spell['group']].append((words, full, lengths))
    assert set(grouped) == set(archived)
    groups = []
    for name, values in sorted(grouped.items()):
        old = archived[name]
        words = sum(row[0] for row in values)
        assert len(values) == old['lines'] and words == old['observed_words']
        full, lengths = ({c: fsum(row[i][c] for row in values) for c in CLASSES} for i in (1, 2))
        io.near(lengths, old['class_log_sums'], 'archived length sums')
        groups.append(dict(group=name, fold=old['fold'], lines=len(values), observed_words=words,
                           spelling=full, lengths=lengths))
    assert (len(indices), len(groups)) == EXPECTED[view]
    return groups, priors


def contrasts(groups, priors, audit):
    score = oracle.score if audit else cohort.score
    totals = {}
    for role in ('spelling', 'lengths'):
        inputs = [dict(g, class_log_sums=g[role], common_count_log_probability=0.) for g in groups]
        totals[role] = score(inputs, priors)
    words = totals['spelling']['observed_words']
    assert words == totals['lengths']['observed_words']
    fold_bits = {}
    for f, full in totals['spelling']['folds'].items():
        shape = totals['lengths']['folds'][f]
        gains = {law: full[law+'_log_probability']-shape[law+'_log_probability'] for law in ('group', 'cohort')}
        assert max(gains.values()) <= 1e-8
        fold_bits[f] = (gains['group']-gains['cohort'])/np.log(2)
    return dict(spelling=totals['spelling']['pooled_bits_per_word'], lengths=totals['lengths']['pooled_bits_per_word'],
                conditional=fsum(fold_bits.values())/words, fold_bits=fold_bits)


def summarize(groups, priors, seed, audit):
    by = [[g for g in groups if g['fold'] == f] for f in range(5)]
    assert all(len(g) >= 3 for g in by) and sum(g['lines'] for g in groups) >= 100
    rng = np.random.Generator(np.random.PCG64(seed))
    ids = [rng.integers(0, len(g), size=(2000, len(g))).tolist() for g in by]
    draws = [contrasts([g[j] for g, rows in zip(by, ids, strict=True) for j in rows[i]], priors, audit)['conditional']
             for i in range(2000)]
    point = contrasts(groups, priors, audit)
    assert abs(point['conditional']-(point['spelling']-point['lengths'])) < 1e-10
    quantile = oracle.quantile if audit else np.quantile
    summary = dict(point, low=float(quantile(draws, .025)), high=float(quantile(draws, .975)))
    return dict(summary=summary, indices=ids, draws=draws)


def decide(summaries):
    assert set(summaries) == set(VIEWS)
    if all(s['conditional'] > .01 and s['low'] > 0 for s in summaries.values()):
        return 'LEAF_CONDITIONAL_SPELLING_ADVANTAGE'
    if all(s['conditional'] < .01 and s['high'] < .01 for s in summaries.values()):
        return 'COHORT_CONDITIONAL_SPELLING_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def preflight():
    reg = io.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'src/', 'tests/', 'experiments/', 'logs/'))
        assert io.sha(path) == digest, path
    manifests = {}
    for study, digest in reg['manifest_sha256'].items():
        path = f'results/{study}/manifest.json'
        assert io.sha(path) == digest
        manifests[study] = io.load(path)['bindings']
    pairs = selected(manifests)
    sources = {p: manifests[study][p] for pp in pairs.values() for a, b in pp
               for study, p in (('E1150', a), ('E1155', b))}
    for view in VIEWS:
        path = f'results/E1157/v1/{view}/scalar_leaf_frame.json.gz'
        sources[path] = manifests['E1157'][path]
    assert len(sources) == reg['files_per_phase'] == 4516
    return manifests, pairs, sources


def main(audit, preflight_only):
    phase = 'auditor' if audit else 'producer'
    manifests, pairs, sources = preflight()
    if preflight_only:
        print(f'{phase}: {len(sources)} exact TRAIN output paths verified from frozen manifests')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        old = io.load(f'{OUT}/producer_complete.json')
        assert old['status'] == 'COMPLETE' and old['output_sha256'] == io.sha(producer_path)
    io.write(f'{OUT}/{phase}_started.json', dict(manifests=io.load(REG)['manifest_sha256'], files=len(sources)))
    start = time.monotonic()
    consumed = set()

    def read(path):
        assert time.monotonic()-start < 300
        assert (PAIR.fullmatch(path) or SCALAR.fullmatch(path)) and path in sources and path not in consumed
        consumed.add(path)
        blob = (ROOT/path).read_bytes()
        assert len(blob) < 16*1024**2 and hashlib.sha256(blob).hexdigest() == sources[path]
        raw = gzip.decompress(blob)
        assert len(raw) <= 64*1024**2
        return json.loads(raw)

    try:
        split = io.load('data/metadata/folio_split.json')
        fitting = io.load('data/metadata/E1155_preregistration.json')['fit_groups']
        views, summaries = {}, {}
        for i, view in enumerate(VIEWS):
            groups, priors = assemble(view, pairs[view], read, manifests, split, fitting[view], audit)
            packet = summarize(groups, priors, 1316000+i, audit)
            views[view] = dict(groups=groups, priors=priors, bootstrap=packet)
            summaries[view] = packet['summary']
        assert consumed == set(sources) and time.monotonic()-start < 300
        result = dict(outcome=decide(summaries), summaries=summaries, views=views)
        if audit:
            io.near(result, io.readgz(producer_path), 'conditional spelling')
        output = f'{OUT}/{phase}.json.gz'
        io.write(output, result, True)
        assert (ROOT/output).stat().st_size <= 32*1024**2
        receipt = dict(outcome=result['outcome'], summaries=summaries, files=len(consumed),
                       status='AUDIT_PASS' if audit else 'COMPLETE', output_sha256=io.sha(output),
                       seconds=time.monotonic()-start)
        io.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        io.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                 message=str(error), consumed=sorted(consumed), remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
