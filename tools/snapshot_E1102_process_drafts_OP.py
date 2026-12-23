"""Preserve checkpointed, unqualified process drafts before tightening them."""
from pathlib import Path
import sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read, write, sha, now

old = read('data/metadata/E1102_preparation_checkpoint.json')
assert old['full_worker_qualification_complete'] is False
root = R / 'results/E1102/prequalification/process_drafts_v1'
root.mkdir(parents=True, exist_ok=False)
retained = []
for name in ['E1102_io.py', 'E1102_worker.py', 'E1102_driver.py']:
    source = 'tools/' + name
    assert sha(source) == old['code_hashes'][source]
    target = (root / name).relative_to(R).as_posix()
    with (R / target).open('xb') as handle:
        handle.write((R / source).read_bytes())
    assert sha(target) == sha(source)
    retained.append(dict(original_path=source, retained_path=target, SHA256=sha(target)))
write('data/metadata/E1102_process_draft_retention_v1.json', dict(
    utc=now(), status='UNQUALIFIED_DRAFT_VERSIONS_RETAINED_BEFORE_EDIT',
    earlier_checkpoint='data/metadata/E1102_preparation_checkpoint.json',
    earlier_checkpoint_SHA256=sha('data/metadata/E1102_preparation_checkpoint.json'),
    retained=retained, actual_trace_value_accesses=0,
    qualified_core_implementations_unchanged=True))
print('E1102 three unqualified process drafts retained; no trace-value access.')
