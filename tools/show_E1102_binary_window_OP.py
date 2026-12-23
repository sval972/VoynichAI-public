"""Single fixed owned or actual authored-summary binary emission."""
from pathlib import Path
import sys
import os
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1096_runtime import gate
from tools.console_ascii_bytes_v1 import emit

assert len(sys.argv) == 2 and sys.argv[1] in ('OWNED', 'ACTUAL')
owned = sys.argv[1] == 'OWNED'
root = io.BASE + ('/qualification/binary_v1' if owned else '/reading')
assert io.verify(io.OWNED if owned else io.FREEZE)
intent = io.read(root + '/intent.json')
assert intent['path'] == root + '/common_ascii.txt'
assert type(intent['bytes']) is int and 0 < intent['bytes'] <= 8192
assert intent['owned'] is owned
if not owned:
    io.guard(io.FINAL_TAG); io.guard('OP_E1102_reading_prepare_v1')
    audit = io.read(io.BASE + '/independent_audit.json')
    assert intent['audit_SHA256'] == io.sha(io.BASE + '/independent_audit.json')
    assert intent['SHA256'] == audit['summary_SHA256']
assert io.sha(intent['path']) == intent['SHA256']
assert io.local(intent['path']).stat().st_size == intent['bytes']
io.write(root + '/attempt.json', dict(utc=io.now(), owned=owned, pid=os.getpid(),
    parent_pid=os.getppid(), intent_SHA256=io.sha(root + '/intent.json'), once=True))
result = gate(io.read(io.PROFILE)['profile'], 'ORDINARY_HTML', 'use_default',
    lambda: emit(intent['path'], intent['SHA256'], 8192, sys.stdout.buffer.write))
assert result['gate_pass'] is True and result['callback_entries'] == 1
io.write(root + '/emission_gate.json', result)
