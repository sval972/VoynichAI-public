"""Retain original controller return BEFORE checking the once-only exact receipt."""
from pathlib import Path
import sys
import base64
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1102_artifacts import exact_return

assert len(sys.argv) == 3 and sys.argv[1] in ('OWNED', 'ACTUAL')
owned = sys.argv[1] == 'OWNED'
root = io.BASE + ('/qualification/binary_v1' if owned else '/reading')
raw = base64.b64decode(sys.argv[2], validate=True)
assert len(raw) <= 32768
with io.local(root + '/original_tool_return.json').open('xb') as handle:
    handle.write(raw)
result = io.strict(raw)
assert io.verify(io.OWNED if owned else io.FREEZE)
intent = io.read(root + '/intent.json')
assert intent['owned'] is owned and intent['path'] == root + '/common_ascii.txt'
assert io.read(root + '/emission_gate.json')['gate_pass'] is True
assert io.sha(intent['path']) == intent['SHA256']
assert exact_return(result, io.local(intent['path']).read_bytes())
io.write(root + '/return.json', dict(utc=io.now(), status='COMPLETE', owned=owned,
    whole_exact_bytes_received=True, original_return_SHA256=io.sha(root + '/original_tool_return.json'),
    summary_SHA256=intent['SHA256'], source_views=0, authored_summary_views=1,
    no_native_or_holdout_admission=True))
print('E1102 exact authored-summary return retained and paired COMPLETE.')
