"""Seal qualified owned code, selected contexts and input contracts before release/actual flows."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_operations import *
guard('OP_E1103_qualification_v1');controller_gate()
q=read('data/metadata/E1103_qualification_v1.json');assert q['status']=='PASS_OWNED_PREFREEZE_ONLY'
paths={p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1103*.py')}
paths.update(['tools/E896_common.py','tools/E1010_process_tree_v2.py',SPEC,INDEX,
              'data/metadata/E1103_preregistration.json','experiments/E1103_OWNED_PDF_TO_TOOL_PROTOCOL.md',
              'data/metadata/E1103_owned_fixture_manifest_v1.json',
              'data/metadata/E1103_qualification_v1.json','.gitattributes'])
paths.update(entry['path'] for entry in read(INDEX)['readers'].values())
paths.add(read(INDEX)['controller']['path']);paths.update(INPUTS.values())
write('data/metadata/E1103_code_freeze_v1.json',dict(utc=now(),status='QUALIFIED_OWNED_CODE_FROZEN',
      bindings={p:sha(p) for p in sorted(paths)},actual_source_budget=0,
      output_tokens=20000,whole_payload_cap=16384,whole_display_cap=17408,
      qualification_guard='OP_E1103_qualification_v1',no_source_activation=True))
f=read('data/metadata/E1103_code_freeze_v1.json')
f['bindings']['data/metadata/E1103_code_freeze_v1.json']=sha('data/metadata/E1103_code_freeze_v1.json')
capsule=read(read(INDEX)['controller']['path'])
f['runtime_files']=[dict(path=p,sha256=h) for p,h in capsule['files'].items()]
f['compatibility_role']='CURRENT_CHECKPOINT_CONTROLLER_RUNTIME_ONLY_SEPARATE_READER_CAPSULES_RETAINED'
write('data/metadata/E1103_code_freeze.json',f)
print('E1103 qualified owned release frozen; actual flows not started.')
