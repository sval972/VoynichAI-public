from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E955_access import Access
from tools import E955_io as io
target=io.BASE+'/qualification/access_probe.json';assert not io.local(target).exists()
access=Access({'src/corpus/ivtff.py'});access.install();assert io.local('src/corpus/ivtff.py').read_bytes()
canary=R/'tmp/E955_owned_canary_must_not_open.txt'
try:canary.open('rb')
except PermissionError:pass
else:raise AssertionError('owned out-of-scope canary not denied')
assert len(access.denied)==1 and access.denied[0]['path']==str(canary.resolve())
try:subprocess.Popen([io.WORKER,'-I','-S','-B','-c','raise SystemExit(0)'])
except PermissionError:pass
else:raise AssertionError('owned subprocess action not denied')
assert len(access.denied)==2 and access.denied[-1]['event']=='subprocess.Popen'
io.write(target,dict(status='PASS',owned_nonexistent_canary_denied_before_IO=True,canary_existence_not_inspected=True,owned_Popen_attempt_denied_at_Python_audit_event=True,no_child_handle_returned=True,no_universal_OS_process_trace=True,no_actual_native_path_addressed=True,file_access=access.snapshot()))
print('E955 owned access canary denied; no native/protected file addressed.')
