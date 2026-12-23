from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E998_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
new={}
for role in ['A','B']:
 source='tools/E997_language_'+role+'.py';s=(R/source).read_text();tree=ast.parse(s);f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='decide');body='\n'.join(s.splitlines()[f.lineno-1:f.end_lineno])+'\n';body=body.replace('def decide(','def reference_only(').replace('distinguishable','reference_only')
 if role=='A':
  changes={'bool(start[0]&1)!=bool(start[1]&1)':'bool(start[0]&1) and not bool(start[1]&1)','bool(pair[0]&1)!=bool(pair[1]&1)':'bool(pair[0]&1) and not bool(pair[1]&1)'};imports='from collections import deque\nfrom tools.E997_language_A import closure,move\n'
 else:changes={'(0 in x)!=(0 in y)':'0 in x and 0 not in y'};imports='from collections import deque\nfrom tools.E997_language_B import epsilon,step\n'
 for a,b in changes.items():assert a in body;body=body.replace(a,b)
 text=imports+'\n# Directional implication only; opposite mismatches do not stop traversal.\n'+body;ast.parse(text);target='tools/E998_direction_'+role+'.py';(R/target).open('xb').write(text.encode());new[target]=sha(target)
write('data/metadata/E998_direction_preparation.json',dict(utc=now(),new_bindings=new,reused_original_algorithm_bindings=r['reused_algorithm_bindings'],predicate_reference_accepts_and_alternative_rejects=True,opposite_mismatch_not_a_stopping_condition=True,no_actual_old_macro_cache_or_control_decoded=True))
print('E998 distinct directional predicate prepared; original E997code/search traces unchanged.')
