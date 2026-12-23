"""Qualify the actual owned binary wrapper and full-return refusal predicate."""
from pathlib import Path
import sys
import copy
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1102_artifacts import exact_return

assert io.verify(io.OWNED)
root = io.BASE + '/qualification/binary_v1'
intent = io.read(root + '/intent.json')
raw = io.local(intent['path']).read_bytes()
original = io.read(root + '/original_tool_return.json')
assert io.read(root + '/return.json')['status'] == 'COMPLETE'
assert exact_return(original, raw)
checks = 1
for key, value in [('exit_code', True), ('exit_code', 1), ('session_id', 1),
                   ('session_id', 0), ('output', original['output'][:-1]),
                   ('output', original['output'].replace('\n', '\r\n')), ('output', True)]:
    changed = copy.deepcopy(original); changed[key] = value
    try: exact_return(changed, raw)
    except (AssertionError, UnicodeError): pass
    else: raise AssertionError('bad binary return accepted')
    checks += 1
paths = [io.OWNED, io.PROFILE, root + '/intent.json', root + '/common_ascii.txt',
    root + '/original_tool_return.json', root + '/return.json', root + '/emission_gate.json',
    'tools/show_E1102_binary_window_OP.py', 'tools/record_E1102_binary_return_OP.py',
    'tools/console_ascii_bytes_v1.py', 'tools/E1102_artifacts.py', 'tools/qualify_E1102_binary_OP.py']
io.write('data/metadata/E1102_binary_qualification_v1.json', dict(utc=io.now(),
    status='PASS_ACTUAL_OWNED_BINARY_WRAPPER', checks=checks,
    bindings={path: io.sha(path) for path in paths}, actual_trace_value_reads=0,
    same_prospective_wrapper_and_binary_primitive=True))
print('E1102 actual owned binary wrapper and8whole-return checks PASS.')
