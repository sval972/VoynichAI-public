from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'data/metadata/E979_stage_manifest.json').exists()
oldguard='logs/storage_resume_2026_10_03/OP_E979_code_preparation_v1_guard.json';assert read(oldguard)['worker_returncode']==1
folder=R/'results/E979/prequalification';folder.mkdir(parents=True,exist_ok=False);changes=[]
for name in ['E979_runtime.py','freeze_E979.py','close_E979.py']:
 p=R/'tools'/name;b=p.read_bytes();old=sha(p);(folder/(name+'.initial-unrun')).open('xb').write(b);s=b.decode()
 if name=='E979_runtime.py':assert 'module.__name__in sys.builtin_module_names'in s;s=s.replace('module.__name__in sys.builtin_module_names','module.__name__ in sys.builtin_module_names')
 if name=='freeze_E979.py':
  needle="tags=['OP_E979_'+s+'_v1'for s in ['registration','code_preparation','stage_preparation','qualification','outer_qualification']]";assert needle in s;s=s.replace(needle,"tags=['OP_E979_'+s+('_v2'if s=='code_preparation'else'_v1')for s in ['registration','code_preparation','stage_preparation','qualification','outer_qualification']]")
 if name=='close_E979.py':
  needle="tag='OP_E979_'+suffix+'_v1';io.guard(tag)";assert needle in s;s=s.replace(needle,"tag='OP_E979_'+suffix+('_v2'if suffix=='code_preparation'else'_v1');io.guard(tag)")
  needle='extra=[]';assert needle in s;s=s.replace(needle,"extra=['logs/storage_resume_2026_10_03/OP_E979_code_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E979_code_preparation_v1_guard.json']")
 ast.parse(s);p.write_bytes(s.encode());changes.append(dict(path='tools/'+name,old_SHA256=old,new_SHA256=sha(p)))
for p in(R/'tools').glob('*E979*.py'):ast.parse(p.read_bytes().decode())
write('data/metadata/E979_code_preparation.json',dict(utc=now(),first_preparation_guard=oldguard,first_preparation_guard_SHA256=sha(oldguard),first_preparation_failed_before_manifest_qualification_freeze_or_source=True,changes=changes,initial_unrun_editions_preserved=True,syntax_typo_corrected=True,changed_preparation_guard_version_only=True,source_pin_and_scientific_criteria_unchanged=True,no_source_request=True))
print('E979 preparationv2 completes a retained prequalification syntax correction; no source or frozen criteria changed.')
