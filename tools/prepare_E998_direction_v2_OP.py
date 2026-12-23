from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for tag in ['OP_E998_math_preparation_v1','OP_E998_math_qualification_v1']:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']!=0 and not g['storage_events']and not g['stop_reason']
assert(R/'tools/E998_direction_A.py').exists()and not(R/'tools/E998_direction_B.py').exists()and not(R/'results/E998/v1/math_qualification.json').exists()
r=read('data/metadata/E998_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
for role in ['A','B']:
 s=(R/('tools/E997_language_'+role+'.py')).read_text();tree=ast.parse(s);f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='decide');body='\n'.join(s.splitlines()[f.lineno-1:f.end_lineno])+'\n';body=body.replace('def decide(','def reference_only(').replace('distinguishable','reference_only')
 if role=='A':
  changes={'bool(start[0]&1)!=bool(start[1]&1)':'bool(start[0]&1) and not bool(start[1]&1)','bool(pair[0]&1)!=bool(pair[1]&1)':'bool(pair[0]&1) and not bool(pair[1]&1)'};imports='from collections import deque\nfrom tools.E997_language_A import closure,move\n'
 else:changes={'(0 in x)!=(0 in y)':'(0 in x and 0 not in y)'};imports='from collections import deque\nfrom tools.E997_language_B import epsilon,step\n'
 for a,b in changes.items():assert a in body;body=body.replace(a,b)
 text=imports+'\n# Directional implication only; opposite mismatches do not stop traversal.\n'+body;ast.parse(text);p=R/('tools/E998_direction_'+role+'.py')
 if role=='A':assert p.read_bytes()==text.encode()
 else:p.open('xb').write(text.encode())
write('data/metadata/E998_direction_preparation.json',dict(utc=now(),producer_edition=2,reason='Original B textual extraction omitted separator after if; AST refused before Bfile creation, subsequent qualification import failed before cases',original_A_preserved_byte_identical=True,original_B_was_never_created=True,original_failed_guards_and_preparer_preserved=True,new_bindings={p:sha(p)for p in ['tools/E998_direction_A.py','tools/E998_direction_B.py','tools/prepare_E998_direction_v2_OP.py']},no_actual_old_macro_cache_control_or_native_input_decoded=True))
print('E998 prospective preparation v2 parenthesizes Bpredicate; original A unchanged, both failed development attempts retained.')
