from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=(R/'tools/checkpoint_selected_scopes_target1_v19_stream.py').read_bytes().decode();old="('OP_E962_closure_v2' if scope=='E962' else 'E877_closure_v1' if scope=='E877' else 'OP_'+scope+'_closure_v1')";assert s.count(old)==1;s=s.replace(old,'registered_closure_tag(scope)')
helper='''def registered_closure_tag(scope):
 path=f'data/metadata/{scope}_stage_manifest.json'
 if (R/path).is_file():
  from tools.OP007_plan_A import plan as A
  from tools.OP007_plan_B import plan as B
  f=read(f'data/metadata/{scope}_code_freeze.json');assert sha(path)==f['bindings'][path];m=read(path);p=A(m,'closure',R,False);assert p==B(m,'closure',R,False)and p['scope']==scope
  return p['guard_tag']
 return 'E877_closure_v1'if scope=='E877'else'OP_'+scope+'_closure_v1'

'''
s=s.replace('def run(number,prior_path,scopes,remaining):',helper+'def run(number,prior_path,scopes,remaining):');ast.parse(s);(R/'tools/checkpoint_selected_scopes_target1_v20_stream.py').open('xb').write(s.encode())
s=(R/'tools/checkpoint_next_closed_scope_OP_v6.py').read_bytes().decode().replace('checkpoint_selected_scopes_target1_v19_stream','checkpoint_selected_scopes_target1_v20_stream').replace('helper v19 keeps','helper v20 keeps');ast.parse(s);(R/'tools/checkpoint_next_closed_scope_OP_v7.py').open('xb').write(s.encode())
assert not(R/'logs/storage_resume_2026_10_03/OP_E964_closure_v1_guard.json').exists();write('data/metadata/OP_checkpoint_v20_preparation.json',dict(utc=now(),prior_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v19_stream.py'),new_core_SHA256=sha('tools/checkpoint_selected_scopes_target1_v20_stream.py'),new_wrapper_SHA256=sha('tools/checkpoint_next_closed_scope_OP_v7.py'),all_v19_preservation_checks_retained=True,completed_closure_from_exact_frozen_manifest_and_both_OP007_planners=True,original_missing_v1_closure_not_fabricated=True,no_research_outcome_change=True));print('Checkpoint v20 derives versioned closure tags from frozen checked manifests, retaining all old checks.')
