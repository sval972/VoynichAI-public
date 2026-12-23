"""Transport frozen boundary-role weights to the exact reused validation scope."""

from collections import defaultdict
import io
import json
from math import log
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1322 as original, E1323 as role

base, scope, archive = original.base, original.scope, original.archive
OUT = 'results/E1324'
REG = 'data/metadata/E1324_registration.json'
AUTH = 'data/metadata/E1324_standing_authority_application.json'
CLOSURE = 'data/metadata/E1323_exposure_and_closure.json'
BUNDLE = original.BUNDLE


def role_path(phase):
    return f'{role.OUT}/{phase}.json.gz'


def frozen_inputs(phase):
    reg, grant, auth = base.load(REG), base.load(scope.transport.GRANT), base.load(AUTH)
    scope.check_scope(reg, grant, auth)
    assert auth['registration_sha256'] == base.sha(REG)
    assert auth['standing_grant_sha256'] == base.sha(scope.transport.GRANT)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    assert reg['train_bundle'] == base.load(original.REG)['train_bundle']
    closure = base.load(CLOSURE)
    assert closure['status'] == 'COMPLETE_AUDITED_EXACT_SCOPE_CLOSED'
    assert closure['protected_source_passes'] == 0
    source = role_path(phase)
    assert reg['role_archives'][phase] == closure[phase]['outputs']
    assert set(reg['role_archives'][phase]) == {source}
    return reg, grant, grant['sources'] | {BUNDLE:reg['train_bundle']['sha256'],
                                           source:reg['role_archives'][phase][source]}


def prepare_fold(fold, saved, audit, deadline):
    if audit:
        return role.engines_for_fold(fold, saved, True, deadline)[0]
    models = original.prepare_fold(fold, False)
    snapshot = fold['global_snapshot']
    classes = {}
    for c in original.CLASSES:
        law = role.RoleRows(role.FrozenRows(snapshot), saved[c])
        engine = role.sampler(law)
        classes[c] = law, engine, role.spelling.kernel(engine)
    models[role.ROLE] = classes
    return models


def evaluate_group(spellings, lengths, folds, evaluate):
    """Recover all three mixture densities with the original two-law evaluator."""
    def replace_emission(rows):
        return [dict(K=r['K'], component_log_probabilities={
            key:{role.FULL:laws[role.FULL], role.EMISSION:laws[role.ROLE]}
            for key,laws in r['component_log_probabilities'].items()}) for r in rows]

    totals, _ = original.group_score(spellings, lengths, folds, evaluate)
    alternate, _ = original.group_score(replace_emission(spellings), replace_emission(lengths), folds, evaluate)
    assert totals[role.FULL] == alternate[role.FULL]
    totals[role.ROLE] = alternate[role.EMISSION]
    gains = {name:{event:(totals[a][f'logp_{event}']-totals[b][f'logp_{event}'])/log(2)
                   for event in ('spelling','lengths','conditional')}
             for name,(a,b) in role.CONTRASTS.items()}
    return totals, gains


def assemble(rows, engines, folds, audit, budget):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    evaluate = (scope.transport.oracle if audit else scope.transport.production).evaluate
    groups = []
    for name, records in sorted(by_group.items()):
        records.sort(key=lambda row:row['source_index'])
        scored = []
        for row in records:
            budget()
            scored.append(original.score_row(row, engines, audit))
        spellings, lengths = zip(*scored, strict=True)
        totals, gains = evaluate_group(spellings, lengths, folds, evaluate)
        groups.append(dict(group=name, lines=len(records), glyphs=sum(r['observed_glyphs'] for r in records),
                           source_indices=[r['source_index'] for r in records], logs=totals, contrasts=gains))
    return groups


def run(audit, read, grant, split, fitting, reference, deadline, budget):
    phase = 'auditor' if audit else 'producer'
    bundle = json.loads(read(BUNDLE))
    saved = json.loads(read(role_path(phase)))
    assert bundle['parameter_only'] is True and bundle['protected_source_reads'] == 0
    assert saved['outcome'] == 'UNRESOLVED'
    transport = scope.transport.oracle if audit else scope.transport.production
    views, summaries = {}, {}
    for i,view in enumerate(base.VIEWS):
        folds = bundle['models'][view]
        assert [f['fold'] for f in folds] == list(range(5))
        alphabet = folds[0]['global_snapshot']['alphabet']
        fits = saved['views'][view]['fits']
        assert set(fits) == set(map(str, range(5)))
        engines = []
        for f in folds:
            j = str(f['fold'])
            groups = set(fitting[view][j])
            assert groups and not groups.intersection(grant['groups'])
            assert all(split[g]['split']=='train' for g in groups)
            assert alphabet == f['global_snapshot']['alphabet'] and f['mu'] == f['kernels']['mu']
            engines.append(prepare_fold(f, fits[j], audit, deadline))
            budget()
        rows = transport.project(io.BytesIO(read(scope.val_path(view))), grant, split, alphabet)
        n, glyphs, _ = original.EXPECTED[view]
        assert len(rows) == n and sum(r['observed_glyphs'] for r in rows) == glyphs
        support = defaultdict(int)
        for row in rows:
            support[row['group']] += 1
        assert n >= 100 and set(support) == set(grant['groups']) and min(support.values()) >= 2
        groups = assemble(rows, engines, folds, audit, budget)
        draws = {name:original.train.summarize([dict(glyphs=g['glyphs'], gains_bits=g['contrasts'][name])
                                                for g in groups], 1324000+i, audit)
                 for name in role.CONTRASTS}
        summaries[view] = {k:v['summary'] for k,v in draws.items()}
        for event in ('spelling','conditional'):
            mean = summaries[view]['full_minus_emission'][event]['mean']
            assert abs(mean-reference[view][event]) < 1e-8
        views[view] = dict(groups=groups, draws=draws,
                           support=dict(lines=n, glyphs=glyphs, groups=len(groups), minimum_lines=min(support.values())))
    return dict(outcome=role.decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg, grant, allowed = frozen_inputs(phase)
    split = base.load(scope.SPLIT)
    assert all(split[g]['split'] == 'validation' for g in grant['groups'])
    assert set(grant['pages']) == {p for g in grant['groups'] for p in split[g]['pages']}
    if preflight:
        print(f'{phase}: exact standing ledgers and two TRAIN numeric inputs bound')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        assert old['status'] == 'COMPLETE' and old['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    deadline = start+480
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic() < deadline

    def read(path):
        budget()
        assert path in allowed and path not in consumed
        name = ('TRAIN_models' if path == BUNDLE else 'TRAIN_role_weights' if path == role_path(phase)
                else Path(path).parent.name)
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return archive.read_once(path, allowed[path])

    try:
        fitting = base.load(original.FIT)['fit_groups']
        result = run(audit, read, grant, split, fitting, reg['reference_means'], deadline, budget)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'boundary role VAL transport')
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
                   outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise SystemExit(f'{phase}: original failure preserved ({type(error).__name__})') from None


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
