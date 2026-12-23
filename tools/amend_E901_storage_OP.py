from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.research_checkpoint_helpers import INDICES
reg='data/metadata/E901_preregistration.json'
assert read(reg)['new_storage_cap']==2*2**20
assert not (R/'data/metadata/E901_code_freeze.json').exists() and not (R/'results/E901/v1/run').exists()
paths=set()
for parent,pattern in [('tools','*E901*'),('data/metadata','E901*'),('results/E901','*'),
 ('logs/project_state_archives','*_pre_E901_*'),('logs/storage_resume_2026_10_03','OP_E901*')]:
    paths.update(p for p in (R/parent).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
size=sum(p.stat().st_size for p in paths)
increment=sum((R/p).stat().st_size for p in INDICES)
assert size+increment>2*2**20 and size+increment<8*2**20
proto='experiments/E901_ARCHIVE_STORAGE_AMENDMENT_v2.md'
write('data/metadata/E901_storage_amendment_v2.json',dict(utc=now(),original_registration_SHA256=sha(reg),
    original_cap=2*2**20,revised_cap=8*2**20,amendment_path=proto,amendment_SHA256=sha(proto),
    scoped_snapshot_bytes=size,estimated_index_archive_increment=increment,
    before_code_freeze_and_real_extraction=True,no_scientific_criterion_or_input_change=True))
for p in ['EXPERIMENTS.md','HYPOTHESES.md']:
    with (R/p).open('ab') as f:f.write(b'\n\n## E901 prospective storage amendment v2\n\nBefore actual metadata extraction: original2MiB cap undercounts preserved index editions; revised8MiB scope cap. Original protocol/registration unchanged, no scientific criterion/input change. See experiments/E901_ARCHIVE_STORAGE_AMENDMENT_v2.md.\n')
print('Prospective E901 archive-storage cap corrected before real extraction; original preserved.')
