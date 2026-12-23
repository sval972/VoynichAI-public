from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E945_preregistration.json');skipped=[]
for p in r['template_paths']:
 assert sha(p)==r['bindings'][p]
 if p.endswith(('E944_window_A.py','E944_window_B.py','qualify_E944.py')):skipped.append(p);continue
 dest=p.replace('E944','E945')
 if p.endswith(('E944_claims_A.py','E944_claims_B.py')):
  (R/dest).open('xb').write((R/p).read_bytes());assert sha(dest)==sha(p);continue
 text=(R/p).read_text('utf8').replace('E944','E945')
 if p.endswith('freeze_E944.py'):text=text.replace('OP_E945_section_history_v1','OP_E945_intro_history_v1').replace("'OP_E945_registration_v1','OP_E945_qualification_v1'","'OP_E945_registration_v1','OP_E945_build_v1','OP_E945_qualification_v1'")
 ast.parse(text);(R/dest).open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E945_implementation_lineage.json',dict(utc=now(),templates=r['template_paths'],source_hashes={p:sha(p)for p in r['template_paths']},new_constructors_and_qualifier_paths_not_copied=skipped,claim_checker_A_B_bytes_exact_unchanged=True,new_scope_and_withinpage_intro_bounds_not_criteria_repair=True,no_actual_source_read=True))
print('E945 generic qualified flow copied to fresh scope; claim checker bytes unchanged; no actualsource.')
