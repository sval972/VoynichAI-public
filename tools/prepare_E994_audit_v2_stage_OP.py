from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io_v2 as io
io.verify();paths=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,'tools/prepare_E994_audit_v2_stage_OP.py'}
for tag in ['OP_E994_audit_v2_preparation_v1','OP_E994_closer_archive_retention_v1','OP_E994_stage_v2_code_preparation_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
paths.update(p.relative_to(R).as_posix()for p in(R/'logs/operational_lint/E994_release_v1').iterdir()if p.is_file());paths.update(p.relative_to(R).as_posix()for p in(R/'logs/operational_lint/E994_registration_v2').iterdir()if p.is_file())
for tag in ['OP_E994_freeze_v1','OP_E994_launch_gate_v1','OP_E994_build_v1','OP_E994_qualification_v1']:
 folder=R/'logs/stage_dispatch'/tag
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
(R/'tmp/E994_audit_v2_release_pathspec.bin').open('xb').write(b''.join(p.encode()+b'\0'for p in sorted(paths)))
print('E994 exact separate-audit amendment stage prepared; both manifests and failed original qualification preserved.')
