"""Qualify the original checker's audit constructor and mutable comparison API."""
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
import os
import shutil
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2233_verify_recovery1 as repair

original, run = repair.original, repair.run


@contextmanager
def correct_api_contracts(counter=None):
    compare = run.compare
    def mutable_compare(first,second,path='root',maximum=None):
        if isinstance(maximum,tuple):
            assert len(maximum) == 2
            if counter is not None:
                counter['tuple_adaptations'] = counter.get('tuple_adaptations',0)+1
            maximum = list(maximum)
        return compare(first,second,path,maximum)
    with repair.repaired_constructor():
        run.compare = mutable_compare
        try:
            yield
        finally:
            run.compare = compare


def controls(directory):
    run.write(directory+'/started.json',dict(original_source_file_admissions=0,fixture_only=True))
    forecast = repair.controls(directory+'/forecast_contracts.json')
    counter = {}
    with correct_api_contracts(counter):
        delta = run.compare({'number':1.},{'number':1.+1e-13},'controlled_roundoff',(0.,'start'))
        assert isinstance(delta,list) and 0 < delta[0] < 1e-8
        try:
            run.compare({'number':1.},{'number':1.1},'must_reject',(0.,'start'))
        except AssertionError:
            pass
        else:
            raise AssertionError('Comparison tolerance weakened')
    # Exercise the complete actual output checker on an explicitly marked
    # subset of newly produced INVENTED output. Original input archives stay shut.
    source = run.OUT+'/owned/1795228896951681800'
    receipt = run.load(source+'/producer_complete.json')
    data = run.read_archive(source+'/producer.json.gz',receipt['outputs'][source+'/producer.json.gz'],run.MAIN_BYTES)
    fixture = directory+'/output_fixture'
    expected_groups = {}
    outputs = {}
    for vi,view in enumerate(run.study.VIEWS):
        group = sorted(data['views'][view]['book'])[0]
        row = deepcopy(data['views'][view]['book'][group])
        # A controlled sub-tolerance roundoff makes the top-level initial tuple
        # encounter a positive delta, reproducing the second original API defect.
        row['forecasts'][0]['words'][0]['common_body_log'] += 1e-13
        for mode in run.study.MODELS:
            for cohort in row['generation'][mode]:
                key = cohort['output']['key']+'.json.gz'
                src = ROOT/source/'generation/producer'/key
                dst = ROOT/fixture/'generation/producer'/key
                dst.parent.mkdir(parents=True,exist_ok=True)
                assert not dst.exists()
                shutil.copyfile(src,dst)
                outputs[dst.relative_to(ROOT).as_posix()] = run.files.digest(dst)
        data['views'][view]['book'] = {group:row}
        data['views'][view]['assessment'] = run.study.assess({group:row},vi,True)
        expected_groups[view] = group
    data.update(fixture_only=True,construction='NEW_INVENTED_OUTPUT_SUBSET_FOR_CONTRACT_TEST',
                outcome=run.study.verdict(data['views']))
    run.write(fixture+'/producer.json.gz',data,True)
    outputs[fixture+'/producer.json.gz'] = run.files.digest(ROOT/fixture/'producer.json.gz')
    model_src = ROOT/source/'producer_models.json.gz'
    model_dst = ROOT/fixture/'producer_models.json.gz'
    shutil.copyfile(model_src,model_dst)
    outputs[fixture+'/producer_models.json.gz'] = run.files.digest(model_dst)
    # Mock receipt STATES only in memory. No fabricated producer or AUDIT_PASS
    # receipt is saved: the fixture is a software contract, not a sampled study.
    p = dict(receipt,outputs=outputs,fixture_only=True)
    a = dict(status='AUDIT_PASS',fixture_only=True,receipt_state_is_mock=True)
    load = run.load
    def fixture_load(path):
        if path == fixture+'/producer_complete.json':return p
        if path == fixture+'/auditor_complete.json':return a
        return load(path)
    try:
        run.load = fixture_load
        with correct_api_contracts(counter):
            checked = original.verify(fixture)
    finally:
        run.load = load
    assert checked['status'] == 'PASS' and checked['models'] == 10
    assert counter['tuple_adaptations'] >= 3
    proof = dict(status='PASS',original_source_file_admissions=0,forecast_controls=forecast,
        entire_actual_verify_function_exercised=True,fixture_groups=expected_groups,
        fixture_verification=checked,fixture_receipt_states_mocked_only_in_memory=True,
        comparison_tolerance_unchanged_and_adverse_case_refused=True,**counter)
    run.write(directory+'/qualification.json',proof)
    return proof


def verify(directory):
    assert directory == run.OUT or directory.startswith(run.OUT+'/owned/')
    assert (ROOT/directory).resolve().is_relative_to(ROOT)
    producer = run.load(directory+'/producer_complete.json')
    auditor = run.load(directory+'/auditor_complete.json')
    assert auditor['status'] == 'AUDIT_PASS' and producer['freeze_commit'] == auditor['freeze_commit']
    if not producer['owned']:
        reg = run.load(run.REG)
        assert reg['sources'] == run.SOURCE
        assert all(run.files.digest(ROOT/p) == h for p,h in reg['bindings'].items())
        assert run.subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() == producer['freeze_commit']
    run.write(directory+'/verification_final_started.json',dict(pid=os.getpid(),started_unix=time.time(),
        original_source_file_admissions=0,source_checker='tools/E2233_verify.py',
        source_checker_sha256=run.files.digest(ROOT/'tools/E2233_verify.py'),
        final_adapter_sha256=run.files.digest(Path(__file__)),phase_seconds_limit=run.HARD_SECONDS,
        both_prior_owned_failures_preserved=True))
    counter = {}
    try:
        with correct_api_contracts(counter):
            result = original.verify(directory)
        run.write(directory+'/verification_final_finished.json',dict(status='PASS',pid=os.getpid(),
            original_source_file_admissions=0,original_result=result,**counter,
            final_adapter_sha256=run.files.digest(Path(__file__)),
            machine_longdouble_mantissa_bits=int(np.finfo(np.longdouble).nmant),
            equations_and_tolerance_changed=False))
        return result
    except BaseException as error:
        import traceback
        run.write(directory+'/verification_final_original_failure.json',dict(status='FAILED',
            error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            original_source_file_admissions=0))
        raise


if __name__ == '__main__':
    import json
    value = controls(sys.argv[2]) if sys.argv[1] == '--controls' else verify(sys.argv[1])
    print(json.dumps(value),flush=True)
