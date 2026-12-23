from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old=read('data/metadata/E1008_code_freeze.json');bindings={}
for name in ['issue_E1008_launch_permit.py','check_E1008_release_lint_OP.py','check_E1008_completion_lint_OP.py','freeze_E1008_OP.py']:
 p='tools/'+name;assert sha(p)==old['bindings'][p];bindings[p]=sha(p);t=(R/p).read_text().replace('E1008','E1009')
 if name=='freeze_E1008_OP.py':
  t=t.replace("['pairing','frames','process','gates_report']","['selection','frames','process','gates_report','selection_receipt']").replace("data/metadata/E1007_code_freeze.json","data/metadata/E1008_code_freeze.json").replace('OP_E1009_pairing_qualification_v1','OP_E1009_selection_qualification_v2')
  t=t.replace("'OP_E1009_framework_preparation_v1',","'OP_E1009_framework_preparation_v1','OP_E1009_selection_qualifier_v2_preparation','OP_E1009_selection_receipt_qualification_v1','OP_E1009_release_code_preparation_v1',")
  start=t.index("a=io.read('results/E1007/");end=t.index('paths=set(',start)
  t=t[:start]+"a=io.read('results/E1008/v1/independent_audit.json');assert a['prediction_pass']is True\nprofile=dict(record_counts=io.read(io.SPEC)['expected_record_counts'],source_counts=io.read(io.SPEC)['expected_source_counts']);assert profile['record_counts']==a['projection']['output_row_counts']and profile['source_counts']==a['projection']['input_rows_by_slot']\nio.write(io.BASE+'/actual_config.json',dict(inputs=io.read(io.SPEC)['inputs'],profile=profile))\n"+t[end:]
  t=t.replace('32*2**20','8*2**20').replace('128*2**20','32*2**20').replace('actual_expected_counts_from_frozen_E1007_aggregate=counts','actual_profile_from_frozen_E1008_aggregate=profile').replace('no_member_or_role_or_native_admission=True','payload_closed_and_no_native_role_admission=True')
  t=t.replace('for tag in tags:paths.update(',"for tag in tags+['OP_E1009_selection_qualification_v1']:paths.update(")
 ast.parse(t);target='tools/'+name.replace('E1008','E1009');(R/target).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1009_release_code_preparation.json',dict(utc=now(),old_frozen_component_bindings=bindings,changes=['namespace and new role-selection context','five qualifiers including independent declared-digest coherence','selection v2 and original failed v1 evidence','actual profile from frozen corresponding E1008 aggregate','32MiB scope/8MiBreserve'],before_actual_candidate_decoding=True))
print('E1009 release controls prepared; originals unchanged.')
