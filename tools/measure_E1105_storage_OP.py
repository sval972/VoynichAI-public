"""Scoped generated-artifact size check, no source body or unrelated tree enumeration."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
paths=set()
for folder,pattern in [('tools','*E1105*'),('data/metadata','E1105*'),('experiments','E1105*'),
    ('reports','E1105*'),('logs','E1105*'),('logs/storage_resume_2026_10_03','OP_E1105*'),
    ('logs/project_state_archives','*E1105*'),('tmp','E1105*')]:
    paths.update(p for p in (R/folder).glob(pattern) if p.is_file())
paths.update(p for p in local(BASE).rglob('*') if p.is_file())
measured=sum(p.stat().st_size for p in paths);spec=read(SPEC)
assert measured+spec['reserve']<spec['artifact_cap']
write('data/metadata/E1105_scoped_storage_v1.json',dict(utc=now(),measured_scoped_generated_bytes=measured,
      artifact_cap=spec['artifact_cap'],finish_reserve=spec['reserve'],within_cap_with_reserve=True,
      files=len(paths),measurement_before_own_note_and_remaining_closure_checkpoint_files=True,
      not_whole_project_or_unattributed_TEMP_measurement=True,no_new_package_environment_or_download=True))
print('E1105 scoped artifact bytes',measured,';64MiB cap with8MiB reserve satisfied.')
