"""Final source/role, polynomial, opportunity and native-dispatch controls."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
from math import log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2233 as run
from tools import E2233_verify as verifier
from tools.qualify_count_extent_planner import exact
from tools.qualify_count_extent_study import roots
from fractions import Fraction


def polynomial():
    maximum, cases, decimals = 0., 0, 0
    for letters in range(1, 11):
        for count in range(1, letters+1):
            profile = [Fraction(1+(w*w)%7, 1+w%3) for w in range(1, letters+1)]
            logs = [log(float(x)) for x in profile]
            expected = exact(profile, count, letters)
            observed, fallback = verifier.reference_logs(logs, count, letters)
            maximum = max(maximum, float(np.max(abs(np.exp(observed)-expected))))
            assert maximum < 1e-12
            decimals += fallback
            cases += 1
    # Deliberately force the independent high-precision fallback, preserving
    # astronomically rare support without borrowing the log-recursion code.
    logs = [0., -20000., -3., -10000., -2.]
    a, fallback = verifier.reference_logs(logs, 2, 6)
    b = run.study.width_logs(logs, 2, 6, True)
    assert fallback and np.all(np.isfinite(a)) and np.max(abs(a-b)) < 1e-9
    return dict(rational_cases=cases, maximum_probability_error=maximum,
                normal_decimal_fallbacks=decimals, forced_decimal_fallback='PASS')


def barriers(directory):
    bodies = []
    with (ROOT/directory/'owned_source_journal.jsonl').open('xb') as journal:
        for path, digest in run.OWNED_SOURCE.items():
            journal.write(run.files.encode(dict(path=path, sha256=digest, role='OWNED_INVENTED_PREPARATION2')))
            journal.flush()
            bodies.append(run.read_archive(path, digest, run.MAIN_BYTES))
    split, folds = run.layout(True)
    changes = [
        lambda a,m,s,f:a.update(protected_access=True),
        lambda a,m,s,f:a.update(source_role='VAL'),
        lambda a,m,s,f:a.update(target_page_inventory_supplied=True),
        lambda a,m,s,f:a.update(original_MS_first_words_omitted=False),
        lambda a,m,s,f:m['original_models'].update(protected_data_in_model_definitions=True),
        lambda a,m,s,f:m.update(stock_changes=1),
        lambda a,m,s,f:s[a['views']['ZL_EVA']['frames'][0]['group']].update(split='val'),
        lambda a,m,s,f:a['views']['ZL_EVA']['frames'][0].update(source_word_indices=[0]),
        lambda a,m,s,f:a['views']['ZL_EVA']['frames'][0].update(fold=99),
        lambda a,m,s,f:f.update({a['views']['ZL_EVA']['frames'][0]['group']:99}),
        lambda a,m,s,f:m['original_models']['views']['ZL_EVA']['0'].update(stock=[]),
        lambda a,m,s,f:m['return_fits']['ZL_EVA']['0'].update(records_sha256='0'*64),
        lambda a,m,s,f:m['return_fits']['ZL_EVA']['0']['classes']['0'].update(status='FAILED')]
    for change in changes:
        a,m,s,f = deepcopy((bodies[0], bodies[1], split, folds))
        change(a,m,s,f)
        try:
            run.study.project(a,m,s,f,True,False)
        except AssertionError:
            continue
        raise AssertionError('Rejected-role/fold/model mutation accepted')
    return len(changes)


def opportunity():
    records = [dict(page='p', text='aa ab bb') for _ in range(10)]
    stock = frozenset(('aa','ab','bb'))
    actual = run.study.pairs.pair_counts([x['text'] for x in records], stock)
    moments = run.study.base.moments(records, [x['text'] for x in records], stock)
    row = dict(records=10, observed=moments, observed_pairs=actual, codepoints=80,
        score_sums=[-100.,-100.,-100.], generation={m:[dict(moments=list(moments),pairs=deepcopy(actual)) for _ in range(19)] for m in run.study.MODELS})
    book = {str(i):deepcopy(row) for i in range(20)}
    assessment = run.study.assess(book,0)
    assert all(x['conditional_joint'] for x in assessment['generation'].values())
    failures = []
    for position in (2,4,5,7):
        altered = deepcopy(book)
        for cell in altered.values():
            for cohorts in cell['generation'].values():
                for cohort in cohorts:
                    cohort['moments'][position] += 1
        checked = run.study.assess(altered,0)
        assert all(not x['raw_joint'] and not x['conditional_joint'] for x in checked['generation'].values())
        failures.append(position)
    missing = deepcopy(book)
    no_equal_width = run.study.pairs.pair_counts(['a bbb cc']*10,stock)
    assert no_equal_width['same_width_pairs'] == 0 and no_equal_width['all_pairs'] == actual['all_pairs']
    for cell in missing.values():
        for cohorts in cell['generation'].values():
            for cohort in cohorts:
                cohort['pairs'] = deepcopy(no_equal_width)
    inferred = run.study.opportunity_inference(missing,'UNIFORM',2233200)
    assert inferred['status'] == 'OPEN' and inferred['point']['unidentified_mass'] == 1.
    assert inferred['point']['residual'][0] < 0 < inferred['point']['residual'][1]
    return dict(perfect_match_joint='PASS', individual_failure_positions=failures,
                variable_width_missing_mass='PASS', missing_point=inferred['point'])


def dispatch():
    freeze, encoded = 'f'*40, b'{"mock_dispatch_only":true}\n'
    original = (run.load,run.run_once,run.files.digest,run.subprocess.check_output,run.layout,sys.argv)
    calls = []
    def command(args,**kwargs):
        if args == ['git','rev-parse','HEAD']:
            return freeze+'\n'
        assert args[:2] == ['git','show']
        path = args[2].split(':',1)[1]
        return encoded if path == run.REG else (ROOT/path).read_bytes()
    def digest(path):
        if Path(path).resolve() == (ROOT/run.REG).resolve():
            return sha256(encoded).hexdigest()
        assert Path(path).resolve() not in {(ROOT/p).resolve() for p in run.SOURCE}
        return original[2](path)
    def load(path):
        if path == run.REG:
            return dict(status='FROZEN_READY',sources=run.SOURCE,bindings={run.CODE:original[2](ROOT/run.CODE)},qualification='mock_qualified')
        assert path == 'mock_qualified'
        return dict(status='PASS')
    def phase(sources,split,folds,out,audit,received,owned=False):
        assert sources == run.SOURCE and out == run.OUT and received == freeze and not owned
        calls.append('auditor' if audit else 'producer')
        return dict(status='MOCK_DISPATCH_ONLY', actual_source_admissions=0)
    try:
        run.load,run.run_once,run.files.digest,run.subprocess.check_output,run.layout = load,phase,digest,command,lambda owned=False: ({},{})
        for name in ('preflight','producer','auditor'):
            sys.argv = [run.CODE,name,'--freeze-commit',freeze]
            with redirect_stdout(StringIO()):run.main()
    finally:
        run.load,run.run_once,run.files.digest,run.subprocess.check_output,run.layout,sys.argv = original
    assert calls == ['producer','auditor']
    return calls


def main():
    directory = run.OUT+'/preparation/final_controls'
    run.write(directory+'/started.json',dict(native_source_body_admissions=0))
    started = time.monotonic()
    proof = dict(status='PASS',polynomial=polynomial(),barriers=barriers(directory),
        opportunity=opportunity(),root_cases=roots(),native_entrypoint_branches=dispatch(),
        native_source_body_admissions=0)
    path = directory+'/exclusive_writer_probe.json.gz'
    run.write(path,dict(synthetic=True,values=[.1,.2,.3]),True)
    decoded = run.read_archive(path,run.files.digest(ROOT/path),1024**2)
    assert decoded['values'] == [.1,.2,.3]
    try:run.write(path,dict(overwrite=True),True)
    except FileExistsError:pass
    else:raise AssertionError('Overwrite allowed')
    proof.update(seconds=time.monotonic()-started,exclusive_writer_roundtrip=True)
    run.write(directory+'/qualification.json',proof)
    print(run.files.encode(proof).decode())


if __name__ == '__main__':
    main()
