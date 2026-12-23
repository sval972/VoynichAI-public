"""Compare full and emission spelling profiles at fixed observed word lengths."""

from collections import defaultdict
import gzip
import hashlib
import json
from math import fsum, isfinite, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.emission_main_effect import TiltRows, sampler
from src.statistics.invariant_wordshape import forward
from src.statistics.persistent_profiles import mixtures
from tools import E1316 as prior, E1149_oracle as bias_oracle
from tools.E1142_profile_oracle import integrated
from tools.E1155_oracle import backward

io = prior.io
OUT = 'results/E1321'
REG = 'data/metadata/E1321_registration.json'
BUNDLE = 'results/E1151_preparation/TRAIN_models.json.gz'
SUMMARY = 'results/E1150/v1/summary.json'
MODELS = ('FULL_PROFILE', 'EMISSION_MAIN_EFFECT')


def select_pairs(manifests):
    result = {}
    for view, (count, _) in prior.EXPECTED.items():
        shapes = sorted(p for p in manifests['E1155'] if prior.PAIR.fullmatch(p) and f'/{view}/' in p)
        spells = {p for p in manifests['E1150'] if prior.PAIR.fullmatch(p) and f'/{view}/' in p}
        assert len(shapes) == count and {prior.SPELL+p[len(prior.SHAPE):] for p in shapes} == spells
        result[view] = [(prior.SPELL+p[len(prior.SHAPE):], p) for p in shapes]
    return result


def emission_engine(snapshot, biases, kernel, audit):
    engine = bias_oracle.engine(snapshot, biases).rows if audit else sampler(TiltRows(snapshot, biases))
    assert list(engine.gs) == kernel['glyphs'] and kernel['arrival_is_NOT_normalized'] is True
    return engine, kernel


def prepare_engines(folds, audit, budget):
    assert [f['fold'] for f in folds] == list(range(5))
    engines, priors = {}, {}
    for f in folds:
        assert f['newfit'] is False and f['prior_A'] == f['kernels']['prior_A']
        kernels = f['kernels']['models'][MODELS[1]]
        engines[f['fold']] = {c:emission_engine(f['global_snapshot'], f['bias_fits'][c], kernels[c], audit)
                              for c in prior.CLASSES}
        priors[str(f['fold'])] = f['prior_A']
        budget()
    return engines, priors


def mixture(logs, p, audit):
    integrate = integrated if audit else mixtures
    return integrate(logs, p)['GROUP_STYLE']


def group_gain(rows, p, audit):
    total = {}
    for model in MODELS:
        spell = mixture([r['spelling'][model] for r in rows], p, audit)
        length = mixture([r['lengths'][model] for r in rows], p, audit)
        assert spell <= length+1e-8
        total[model] = dict(spelling=spell, lengths=length, conditional=spell-length)
    gains = {k:(total[MODELS[0]][k]-total[MODELS[1]][k])/log(2)
             for k in ('spelling','lengths','conditional')}
    assert abs(gains['spelling']-gains['lengths']-gains['conditional']) < 1e-9
    return total, gains


def assemble(view, pairs, read, manifests, folds, fitting, split, audit, budget):
    engines, priors = prepare_engines(folds, audit, budget)
    groups, seen = defaultdict(list), set()
    estimate = backward if audit else forward
    for spell_path, shape_path in reversed(pairs) if audit else pairs:
        budget()
        spell, shape = read(spell_path), read(shape_path)
        _, full, shape_full = prior.check_pair(spell, shape, spell_path, manifests['E1150'][spell_path], split, fitting)
        fold = spell['fold']
        assert spell['source_index'] not in seen
        seen.add(spell['source_index'])
        emission = spell['component_log_probabilities'][MODELS[1]]
        assert set(emission) == set(prior.CLASSES)
        shape_emission = {}
        for c, (engine, kernel) in engines[fold].items():
            shape_emission[c] = estimate(engine, kernel, shape['lengths'], shape['K'])['conditional_shape_log_probability']
            assert isfinite(emission[c]) and emission[c] <= shape_emission[c]+1e-10
        groups[spell['group']].append(dict(fold=fold, source_index=spell['source_index'],
                                         glyphs=spell['observed_glyphs'],
                                         spelling={MODELS[0]:full, MODELS[1]:emission},
                                         lengths={MODELS[0]:shape_full, MODELS[1]:shape_emission}))
    assert (len(seen), len(groups)) == prior.EXPECTED[view]
    result = []
    for name, rows in sorted(groups.items()):
        rows.sort(key=lambda row:row['source_index'])
        fold = rows[0]['fold']
        assert {r['fold'] for r in rows} == {fold}
        logs, gains = group_gain(rows, priors[str(fold)], audit)
        result.append(dict(group=name, fold=fold, source_indices=[r['source_index'] for r in rows],
                           glyphs=sum(r['glyphs'] for r in rows), logs=logs, gains_bits=gains))
    return result


def summarize(groups, seed, audit):
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0, len(groups), size=(2000, len(groups))).tolist()
    summaries, draws = {}, {}
    for key in ('conditional','spelling','lengths'):
        values = [g['gains_bits'][key]/g['glyphs'] for g in groups]
        ds = ([fsum(values[i] for i in row)/len(groups) for row in indices] if audit
              else np.array(values)[indices].mean(axis=1).tolist())
        q = prior.oracle.quantile if audit else np.quantile
        summaries[key] = dict(mean=fsum(values)/len(values), low=float(q(ds,.025)), high=float(q(ds,.975)),
                              pooled=fsum(g['gains_bits'][key] for g in groups)/sum(g['glyphs'] for g in groups))
        draws[key] = ds
    return dict(summary=summaries, indices=indices, draws=draws)


def decide(summaries):
    values = [s['conditional'] for s in summaries.values()]
    assert len(values) == 2
    if all(r['mean'] > .005 and r['low'] > 0 for r in values):
        return 'CONTEXT_ADVANTAGE_AT_EXACT_LENGTHS'
    if all(r['mean'] < -.005 and r['high'] < 0 for r in values):
        return 'EMISSION_ADVANTAGE_AT_EXACT_LENGTHS'
    if all(r['low'] >= -.005 and r['high'] <= .005 for r in values):
        return 'WITHIN_CONTEXT_MARGIN'
    return 'UNRESOLVED'


def preflight():
    reg = io.load(REG)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'src/', 'tests/', 'experiments/', 'logs/'))
        assert io.sha(path) == digest, path
    manifests = {}
    assert set(reg['manifest_sha256']) == {'E1150','E1155'}
    for study, digest in reg['manifest_sha256'].items():
        path = f'results/{study}/manifest.json'
        assert io.sha(path) == digest
        manifests[study] = io.load(path)['bindings']
    pairs = select_pairs(manifests)
    sources = {p:manifests[study][p] for pp in pairs.values() for a,b in pp
               for study,p in (('E1150',a),('E1155',b))}
    sources[SUMMARY] = manifests['E1150'][SUMMARY]
    assert set(reg['parameter_source']) == {BUNDLE}
    sources.update(reg['parameter_source'])
    assert len(sources) == reg['files_per_phase'] == 4516
    return reg, manifests, pairs, sources


def main(audit, preflight_only):
    phase = 'auditor' if audit else 'producer'
    reg, manifests, pairs, sources = preflight()
    if preflight_only:
        print(f'{phase}: {len(sources)} archived TRAIN paths and exact parameter bundle bound')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        old = io.load(f'{OUT}/producer_complete.json')
        assert old['status'] == 'COMPLETE' and old['output_sha256'] == io.sha(producer_path)
    io.write(f'{OUT}/{phase}_started.json', dict(manifests=reg['manifest_sha256'],
             parameter_source=reg['parameter_source'], files=len(sources)))
    start = time.monotonic()
    consumed = set()

    def budget():
        assert time.monotonic()-start < 300

    def read(path):
        budget()
        assert path in sources and path not in consumed
        consumed.add(path)
        blob = (ROOT/path).read_bytes()
        assert len(blob) <= 16*1024**2 and hashlib.sha256(blob).hexdigest() == sources[path]
        raw = gzip.decompress(blob) if path.endswith('.gz') else blob
        assert len(raw) <= 64*1024**2
        return json.loads(raw)

    try:
        split = io.load('data/metadata/folio_split.json')
        fitting = io.load('data/metadata/E1155_preregistration.json')['fit_groups']
        bundle = read(BUNDLE)
        assert bundle['parameter_only'] is True and bundle['protected_source_reads'] == 0
        original = read(SUMMARY)['configurations']
        views, summaries = {}, {}
        for i, view in enumerate(prior.VIEWS):
            groups = assemble(view, pairs[view], read, manifests, bundle['models'][view], fitting[view],
                              split, audit, budget)
            b = summarize(groups, 1321000+i, audit)
            summaries[view] = b['summary']
            assert abs(b['summary']['spelling']['mean']-original[i]['mean']) < 1e-9
            views[view] = dict(groups=groups, bootstrap=b)
        assert consumed == set(sources)
        result = dict(outcome=decide(summaries), views=views, summaries=summaries)
        if audit:
            io.near(result, io.readgz(producer_path), 'length-conditional context')
        output = f'{OUT}/{phase}.json.gz'
        io.write(output, result, True)
        budget()
        assert (ROOT/output).stat().st_size <= 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=summaries, files=len(consumed), output_sha256=io.sha(output),
                       seconds=time.monotonic()-start)
        io.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        io.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                 message=str(error), consumed=sorted(consumed), remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
