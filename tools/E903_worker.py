from pathlib import Path
import sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read, write, sha, local
role, source, output = sys.argv[1:]
assert role in ['producer', 'reference']
assert local(source) == R/'results/E903/v1/raw/0.json' or local(source).is_relative_to(R/'results/E903/v1/qualification')
assert local(output).is_relative_to(R/'results/E903/v1')
if role == 'producer':
    from tools.E903_contract import project
else:
    from tools.E903_reference import project
envelope = read(source)
plan = read('data/metadata/E903_tool_plan.json')
value = project(envelope, plan['calls'][0])
write(output, dict(role=role, raw_path=source, raw_SHA256=sha(source), projection=value))
