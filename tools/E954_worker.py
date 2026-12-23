from pathlib import Path
import sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E954_io import read, write, sha, local
role, source, output = sys.argv[1:]
assert role in ['producer', 'reference']
assert local(source) == R/'results/E954/v1/raw/0.json' or local(source).is_relative_to(R/'results/E954/v1/qualification')
assert local(output).is_relative_to(R/'results/E954/v1')
if role == 'producer':
    from tools.E954_contract import project
else:
    from tools.E954_reference import project
envelope = read(source)
plan = read('data/metadata/E954_tool_plan.json')
try:
    value=project(envelope,plan['calls'][0]);status='COMPLETE';error=None
except (ValueError,TypeError,KeyError,UnicodeError,OverflowError)as e:
    value=None;status='NOT_READY_CONTRACT';error=type(e).__name__
write(output, dict(role=role, raw_path=source, raw_SHA256=sha(source), projection=value,status=status,error_type=error))
