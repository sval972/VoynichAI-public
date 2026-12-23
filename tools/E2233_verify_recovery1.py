"""One output-only API adapter; preserve the original E2233 checker unchanged."""
from contextlib import contextmanager
from math import exp, fsum, log
from pathlib import Path
import os
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2233_verify as original
from tools.qualify_count_extent_study import fit, sequences

run = original.run
OriginalCounterForwardRows = original.CounterForwardRows


class AuditConstructorAdapter(OriginalCounterForwardRows):
    def __init__(self, prior, audit=True):
        assert audit is True
        super().__init__(prior)
        assert self.audit is True


@contextmanager
def repaired_constructor():
    previous = original.CounterForwardRows
    assert previous is OriginalCounterForwardRows
    original.CounterForwardRows = AuditConstructorAdapter
    try:
        yield
    finally:
        original.CounterForwardRows = previous


def controls(output):
    started, maximum, count = time.monotonic(), 0., 0
    fitted = fit(True)
    normalized = []
    with repaired_constructor():
        for letters, words in ((4,2),(5,3)):
            totals = [[],[],[]]
            for text in sequences(letters,words):
                records = [dict(page='invented',locus='invented.0',text='ab b'),
                           dict(page='invented',locus='invented.1',text=text)]
                expected = run.study.forecast(records,fitted,True)
                observed, _, _ = original.forecasts(records,fitted,lambda:None)
                delta = run.compare(expected,observed)
                assert delta[0] < 1e-9
                maximum = max(maximum,delta[0])
                for i,value in enumerate(observed[1]['sums']):
                    totals[i].append(exp(value*log(2)))
                count += 1
            masses = list(map(fsum,totals))
            assert max(abs(x-1) for x in masses) < 1e-10
            normalized.append(dict(letters=letters,words=words,masses=masses))
        records = [dict(page='extreme',locus='extreme.0',text='a'*512)]
        expected = run.study.forecast(records,fitted,True)
        observed, _, _ = original.forecasts(records,fitted,lambda:None)
        delta = run.compare(expected,observed)
        assert delta[0] < 1e-8 and all(np.isfinite(x) for x in observed[0]['sums'])
        maximum = max(maximum,delta[0])
    try:
        AuditConstructorAdapter(fitted['prior'],False)
    except AssertionError:
        pass
    else:
        raise AssertionError('Adapter accepted nonaudit mode')
    proof = dict(status='PASS',complete_sequences=count,normalizers=normalized,
        actual_repaired_forecast_path_exercised=True,maximum_delta=maximum,
        extreme_width=512,False_audit_mode_refused=True,original_source_file_admissions=0,
        repair='Only remove the redundant constructor audit argument; same audit class and equations',
        seconds=time.monotonic()-started)
    run.write(output,proof)
    return proof


def verify(directory):
    allowed = directory == run.OUT or directory.startswith(run.OUT+'/owned/')
    assert allowed and (ROOT/directory).resolve().is_relative_to(ROOT)
    receipt = run.load(directory+'/producer_complete.json')
    auditor = run.load(directory+'/auditor_complete.json')
    assert auditor['status'] == 'AUDIT_PASS' and receipt['freeze_commit'] == auditor['freeze_commit']
    if not receipt['owned']:
        registration = run.load(run.REG)
        assert registration['sources'] == run.SOURCE
        assert all(run.files.digest(ROOT/p) == h for p,h in registration['bindings'].items())
        assert run.subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() == receipt['freeze_commit']
    run.write(directory+'/verification_recovery1_started.json',dict(pid=os.getpid(),started_unix=time.time(),
        original_source_file_admissions=0,original_checker='tools/E2233_verify.py',
        original_checker_sha256=run.files.digest(ROOT/'tools/E2233_verify.py'),
        adapter_sha256=run.files.digest(Path(__file__)),original_failure_preserved=True))
    try:
        with repaired_constructor():
            result = original.verify(directory)
        run.write(directory+'/verification_recovery1_finished.json',dict(status='PASS',pid=os.getpid(),
            original_source_file_admissions=0,original_failed_checker_replaced=False,
            original_result=result,adapter_sha256=run.files.digest(Path(__file__)),
            machine_longdouble_mantissa_bits=int(np.finfo(np.longdouble).nmant),
            requested_longdouble_does_not_imply_extra_platform_precision=True))
        return result
    except BaseException as error:
        import traceback
        run.write(directory+'/verification_recovery1_original_failure.json',dict(
            status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            original_source_file_admissions=0))
        raise


if __name__ == '__main__':
    import json
    if sys.argv[1] == '--controls':
        value = controls(sys.argv[2])
    else:
        value = verify(sys.argv[1])
    print(json.dumps(value),flush=True)
