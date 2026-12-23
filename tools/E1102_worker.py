"""One fresh reduced-model actor. Owned faults cannot be requested for actual data."""
from pathlib import Path
import sys
import os
import time
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1096_runtime import gate

assert len(sys.argv) == 3 and sys.argv[1] in ('A', 'B')
mode, request_path = sys.argv[1:]
request = io.read(request_path)
io.validate_request(request, mode)
manifest = io.OWNED if request['owned'] else io.FREEZE
io.verify_map(io.read(manifest)['bindings'])
io.preserved()
if not request['owned']:
    permit = io.read(io.BASE + '/launch_permit.json')
    io.guard('OP_E1102_launch_v1')
    assert permit['freeze_SHA256'] == io.sha(io.FREEZE)
implementation = __import__('tools.E1102_' + mode, fromlist=['analyze'])


def callback():
    if request['owned']:
        io.write(request['output'] + '.callback.json', dict(utc=io.now(), pid=os.getpid(), owned=True))
        if request['action'] == 'raise': raise RuntimeError('OWNED failure')
        if request['action'] == 'sleep': time.sleep(20)
    return io.compute(implementation, request)


outcome = gate(io.read(io.PROFILE)['profile'], 'ORDINARY_HTML', 'use_default', callback)
assert outcome['gate_pass'] is True
value = outcome.pop('value')
if request['owned'] and request['action'] == 'missing':
    sys.exit(0)
io.write(request['output'], dict(utc=io.now(), status='COMPLETE', mode=mode,
    owned=request['owned'], pid=os.getpid(), parent_pid=os.getppid(),
    request=request_path, request_SHA256=io.sha(request_path),
    gate=outcome, value=value, Java_executions=0, native_or_holdout_reads=0))
print('E1102 actor completed; result retained; individual trace states not displayed.')
