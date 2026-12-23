"""Test class sign weights stratified by a causal boundary role."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.emission_main_effect import fit, sampler, table
from src.statistics.eligible_line import FrozenRows
from src.statistics.productive_q_words import EOS, START
from tools import E1176_io as frames, E1322 as prior
from tools.E1124_line_oracle import LineOracle
from tools.E1128_count_oracle import CountOracle

base, archive = prior.base, prior.archive
spelling, oracle = prior.previous.spelling, prior.previous.spelling_oracle
REG = 'data/metadata/E1323_registration.json'
OUT = 'results/E1323'
FRAME = {v:f'results/E1165/v1/{v}/frame.json.gz' for v in base.VIEWS}
ROLES = ('LINE_FIRST', 'POST_SPACE', 'WORD_SECOND', 'WORD_INTERIOR')
MODELS = (*prior.MODELS, 'BOUNDARY_ROLE_WEIGHTS')
FULL, EMISSION, ROLE = MODELS
CONTRASTS = {'full_minus_role': (FULL, ROLE), 'role_minus_emission': (ROLE, EMISSION),
             'full_minus_emission': (FULL, EMISSION)}
EXPECTED = {'ZL_EVA': (682, 43, 25823), 'IT_EVA': (1575, 45, 63791)}


def role(context):
    left, last = context
    if last == START:
        assert left == START
        return ROLES[0]
    if last == ' ':
        return ROLES[1]
    if left in (START, ' '):
        return ROLES[2]
    return ROLES[3]


def role_fit(snapshot, profile, deadline):
    source = table(snapshot, profile)
    result = {}
    for name in ROLES:
        keep = [i for i,h in enumerate(source['contexts']) if role(h) == name]
        B, Y = source['base'][keep], source['events'][keep]
        assert len(keep) > 0
        active = B[0] > 0
        assert np.all((B > 0) == active) and np.all(Y[:, ~active] == 0)
        outcomes = [u for u,b in zip(source['outcomes'],active,strict=True) if b]
        record = dict(source, base=B[:,active], events=Y[:,active], outcomes=outcomes)
        fitted = fit(record, deadline)
        biases = dict.fromkeys(source['outcomes'], '1') | fitted['bias_exact']
        result[name] = dict(bias_exact=biases, active=outcomes, context_count=len(keep),
                            iterations=fitted['iterations'], residual=fitted['max_margin_residual'])
    return result


class RoleRows:
    def __init__(self, base_law, fitted):
        self.base = base_law
        self.glyphs = base_law.glyphs
        self.weights = {name:{u:Fraction(p) for u,p in record['bias_exact'].items()}
                        for name,record in fitted.items()}
        self.first = self.tilt(base_law.first, ROLES[0])
        self.cache = {}

    def tilt(self, row, name):
        weights = self.weights[name]
        raw = {u:p*weights[u] for u,p in row.items()}
        z = sum(raw.values())
        return {u:p/z for u,p in raw.items()}

    def row(self, context):
        if context == (START, START):
            return self.first
        if context not in self.cache:
            self.cache[context] = self.tilt(self.base.row(context), role(context))
        return self.cache[context]


def audit_fit(snapshot, profile, law, fitted):
    """Independent scalar score-gradient check for each supported weight."""
    glob = {tuple(r['context']):r['counts'] for r in snapshot['c2'] if r['role']=='LINE'}
    cls = {tuple(r['context']):r['counts'] for r in profile['c2'] if r['role']=='LINE'}
    total = sum(sum(counts.values()) for counts in glob.values())
    assert total == snapshot['total'] and set(cls) <= set(glob)
    targets, predictions, supported = {}, {}, {}
    counts = dict.fromkeys(ROLES, 0)
    for h,c in sorted(glob.items()):
        a,b = h
        name = ('LINE_FIRST' if b == START else 'POST_SPACE' if b == ' ' else
                'WORD_SECOND' if a in (' ',START) else 'WORD_INTERIOR')
        counts[name] += 1
        old = law.base.first if name == 'LINE_FIRST' else law.base.row(h)
        p = law.row(h)
        assert supported.setdefault(name, set(old)) == set(old) and set(p) == set(old)
        observed = cls.get(h,{})
        assert set(observed) <= set(old)
        pseudo = Fraction(20*sum(c.values()),total)
        for u,v in old.items():
            targets.setdefault((name,u), []).append(float(observed.get(u,0)+pseudo*v))
            predictions.setdefault((name,u), []).append(float((sum(observed.values())+pseudo)*p[u]))
    assert counts == {name:f['context_count'] for name,f in fitted.items()}
    for name,f in fitted.items():
        bias = law.weights[name]
        assert min(bias.values()) > 0 and set(bias) == set((*snapshot['alphabet'],EOS))
        assert f['active'] == [u for u in (*snapshot['alphabet'],EOS) if u in supported[name]]
        assert bias[f['active'][-1]] == 1 and all(bias[u] == 1 for u in bias.keys()-supported[name])
        assert 1 <= f['iterations'] <= 10000 and f['residual'] <= 1e-8
    assert max(abs(fsum(targets[k])-fsum(predictions[k])) for k in targets) <= 1.01e-8


def audit_engine(law, deadline):
    rows = CountOracle.__new__(CountOracle)
    rows.gs = law.glyphs
    rows.n = g = len(rows.gs)
    rows.first = np.array([float(law.first[u]) for u in rows.gs])
    full = [[[law.row((a,b))[u] for u in (*rows.gs,' ',EOS)]
             for b in rows.gs] for a in (START,' ',*rows.gs)]
    values = np.array(full, dtype=float)
    rows.glyph, rows.space, rows.end = values[:,:,:g], values[:,:,g], values[:,:,g+1]
    rows.post = np.array([[float(law.row((b,' '))[u]) for u in rows.gs] for b in rows.gs])
    rows.absorb(deadline)
    kernel = dict(glyphs=list(rows.gs), arrival_mass=rows.r0.tolist(), first_word_end_probability=rows.t0,
                  word_count_log_probabilities=rows.word_logs(64), arrival_is_NOT_normalized=True,
                  maximum_word_count=64)
    return rows, kernel


def engines_for_fold(fold, saved, audit, deadline):
    models = prior.prepare_fold(fold, audit)
    snapshot = fold['global_snapshot']
    models[ROLE] = {}
    fits = {}
    for c in prior.CLASSES:
        profile = fold['profiles'][c]
        fitted = saved[c] if audit else role_fit(snapshot, profile, deadline)
        law = RoleRows(LineOracle(snapshot) if audit else FrozenRows(snapshot), fitted)
        if audit:
            audit_fit(snapshot, profile, law, fitted)
            engine, kernel = audit_engine(law, deadline)
        else:
            engine = sampler(law)
            kernel = spelling.kernel(engine)
        fits[c] = fitted
        models[ROLE][c] = law, engine, kernel
    return models, fits


def score_groups(lines, engines, priors, audit, budget):
    groups = defaultdict(list)
    for record in lines:
        groups[record['group']].append(record)
    out = []
    for group, records in sorted(groups.items()):
        fold = records[0]['fold']
        assert all(r['fold'] == fold for r in records)
        totals, counts = defaultdict(list), 0
        for record in sorted(records,key=lambda r:r['source_index']):
            budget()
            projected = spelling.project(record['line'])
            assert projected['K'] == record['K']
            counts += projected['observed_glyphs']
            for model, laws in engines[fold].items():
                _, full, shape = prior.previous.score_line(projected, laws, audit)
                totals[model].append((full,shape))
        laws = {}
        for model,values in totals.items():
            full, shape = (prior.train.mixture([r[i] for r in values], priors[fold], audit) for i in (0,1))
            assert full <= shape + 1e-8
            laws[model] = dict(spelling=full, lengths=shape, conditional=full-shape)
        contrast = {k:{event:(laws[a][event]-laws[b][event])/log(2)
                       for event in ('spelling','lengths','conditional')}
                    for k,(a,b) in CONTRASTS.items()}
        out.append(dict(group=group, fold=fold, lines=len(records), glyphs=counts, logs=laws, contrasts=contrast))
    return out


def decide(summaries):
    full = [s['full_minus_role']['conditional'] for s in summaries.values()]
    role = [s['role_minus_emission']['conditional'] for s in summaries.values()]
    assert len(full) == len(role) == 2
    if all(x['mean'] > .005 and x['low'] > 0 for x in full):
        return 'FULL_ADVANTAGE_BEYOND_BOUNDARY_ROLES'
    if all(x['mean'] < -.005 and x['high'] < 0 for x in full):
        return 'BOUNDARY_ROLE_ADVANTAGE_OVER_FULL'
    if all(x['low'] >= -.005 and x['high'] <= .005 for x in full) and all(
            x['mean'] > .005 and x['low'] > 0 for x in role):
        return 'BOUNDARY_ROLE_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, saved, split, folds, fitting, reference, deadline, budget):
    bundle = read(prior.BUNDLE)
    assert bundle['parameter_only'] is True and bundle['protected_source_reads'] == 0
    views, summaries = {}, {}
    for i,view in enumerate(base.VIEWS):
        lines = read(FRAME[view])
        support = frames.validate_frame(lines, split, folds, base.ALPHABET)
        assert (support['lines'],support['groups']) == EXPECTED[view][:2]
        assert all(row['group'] not in fitting[view][str(row['fold'])] for row in lines)
        original = bundle['models'][view]
        assert [f['fold'] for f in original] == list(range(5))
        engines, fits = {}, {}
        for f in original:
            j = f['fold']
            training = fitting[view][str(j)]
            assert training and all(split[g]['split']=='train' and folds[g]!=j for g in training)
            inherited = saved['views'][view]['fits'][str(j)] if audit else None
            engines[j], fits[str(j)] = engines_for_fold(f, inherited, audit, deadline)
            budget()
        groups = score_groups(lines, engines, [f['prior_A'] for f in original], audit, budget)
        support['tail_glyphs'] = sum(g['glyphs'] for g in groups)
        assert support['tail_glyphs'] == EXPECTED[view][2]
        draws = {name:prior.train.summarize([dict(glyphs=g['glyphs'], gains_bits=g['contrasts'][name])
                                            for g in groups], 1323000+i, audit)
                 for name in CONTRASTS}
        summaries[view] = {k:v['summary'] for k,v in draws.items()}
        for event in ('spelling','conditional'):
            mean = summaries[view]['full_minus_emission'][event]['mean']
            assert abs(mean-reference[view][event]) < 1e-8
        views[view] = dict(fits=fits, groups=groups, draws=draws, support=support)
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    reg = base.load(REG)
    sources = reg['sources']
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert set(sources) == {prior.BUNDLE, *FRAME.values()}
    assert all(sources[p] == frames.SOURCES[p] for p in sources)
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'src/', 'tests/', 'experiments/'))
        assert base.sha(path) == digest, path
    phase = 'auditor' if audit else 'producer'
    if preflight:
        print(f'{phase}: exact derived TRAIN sources and model bindings verified')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    start = time.monotonic()
    deadline = start + 480
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic() < deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = 'TRAIN_models' if path == prior.BUNDLE else Path(path).parent.name
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path, digest=sources[path]))
        consumed.append(path)
        return json.loads(archive.read_once(path, sources[path]))

    try:
        saved = None
        if audit:
            producer = f'{OUT}/producer.json.gz'
            receipt = base.load(f'{OUT}/producer_complete.json')
            assert receipt['status'] == 'COMPLETE'
            saved = json.loads(archive.read_once(producer, receipt['outputs'][producer]))
        split = base.load(prior.scope.SPLIT)
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        fitting = base.load(prior.FIT)['fit_groups']
        result = run(audit, read, saved, split, folds, fitting, reg['reference_means'], deadline, budget)
        assert set(consumed) == set(sources)
        if audit:
            base.near(result, saved, 'boundary-role context')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output, result, True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size <= 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs=outputs, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
