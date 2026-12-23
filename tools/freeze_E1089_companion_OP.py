from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as old
from tools.E1089_companion_v1 import actual,PHASES,FREEZE,DEFINITION
q=old.read('data/metadata/E1089_companion_qualification_v1.json');assert q['status']=='PASS'and old.verify_map(q['bindings']);old.guard('OP_E1089_companion_qualification_v1');assert actual(False)
q=old.read('data/metadata/E1089_capture_authorization_qualification_v1.json');assert q['status']=='PASS'and old.verify_map(q['bindings']);old.guard('OP_E1089_capture_authorization_qualification_v1')
paths={DEFINITION,'data/metadata/E1089_companion_qualification_v1.json','experiments/E1089_PROSPECTIVE_FONT_GRAPH_GATE_AMENDMENT_v1.md','tools/E1089_companion_v1.py','tools/E1089_companion_delivery_auth_v1.py','tools/prepare_E1089_companion_definition_OP.py','tools/qualify_E1089_companion_OP.py','tools/prepare_E1089_companion_entrypoints_OP.py','tools/freeze_E1089_companion_OP.py','tools/close_E1089_v3_OP.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/E1011_git_batches.py'}|{'tools/run_E1089_companion_'+phase+'_OP.py'for phase in PHASES}
for folder,pattern in [('data/metadata','E1089_companion*'),('results/E1089_companion','*'),('logs/storage_resume_2026_10_03','OP_E1089_companion*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file())
paths-={'logs/storage_resume_2026_10_03/OP_E1089_companion_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1089_companion_freeze_v1_guard.json'}
paths.update({'tools/qualify_E1089_capture_authorization_OP.py','data/metadata/E1089_capture_authorization_qualification_v1.json','logs/storage_resume_2026_10_03/OP_E1089_capture_authorization_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E1089_capture_authorization_qualification_v1_guard.json'})
for p in paths:
    if p.endswith('.py'):ast.parse(old.local(p).read_text())
old.write(FREEZE,dict(utc=old.now(),bindings={p:old.sha(p)for p in sorted(paths)},runtime_files=old.read(old.FREEZE)['runtime_files'],original_E1089_frozen_files_not_modified=True,old_source_callbacks_before_release=0));print('E1089 companion code/general proof predicate/phase wrappers frozen; original source/image criteria unchanged.')
