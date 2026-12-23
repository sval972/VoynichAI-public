from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E992_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E991_io.py','E991_worker.py','E991_driver.py','E991_runtime.py','E991_ledger_io.py','E991_contract.py','E991_input_A.py','E991_input_B.py','E991_qualification_helpers.py','E991_owned_oracle.py','E991_actual_driver_entry.py','final_E991.py','build_E991_OP.py','qualify_E991.py','qualify_E991_outer.py','freeze_E991.py','issue_E991_launch_permit.py','prepare_E991_reading.py','record_E991_reading.py','close_E991.py','prepare_E991_owned_presentation_OP.py','prepare_E991_stage_manifest_OP.py']
bindings={}
for name in names+['E991_control_A.py','E991_control_B.py']:
 text=(R/'tools'/name).read_bytes().decode();text=text.replace('E991','E992').replace('E992_EDITORIAL_ALIGNMENT_CONTROL_V1','E991_EDITORIAL_ALIGNMENT_CONTROL_V1');dest=name.replace('E991','E992')
 if name in ['E991_control_A.py','E991_control_B.py']:dest=dest.replace('control','records')
 if name=='qualify_E991.py':
  text=text.replace('from tools.E992_report import qualify as report','from tools.E992_report import qualify as report\nfrom tools.E992_vertex_qualification import qualify as vertices');text=text.replace("status='PASS',exhaustive_binary_distance_pairs=math_count","status='PASS',vertex_qualification=vertices(),exhaustive_binary_distance_pairs=math_count")
 if name=='freeze_E991.py':text=text.replace("assert old['classification_source_SHA256']", "assert q['vertex_qualification']['status']=='PASS'and q['vertex_qualification']['exhaustive_owned_pairs']==961 and q['vertex_qualification']['compatible_but_optional_endpoint']\nassert old['classification_source_SHA256']")
 if name=='E991_runtime.py':text=text.replace("Q();assert array.array('H').itemsize==2", "Q();assert array.array('H').itemsize==2 and array.array('I').itemsize==4")
 if name=='close_E991.py':
  text=text.replace("'291 closed scopes'","'292 closed scopes'") if False else text
  text=text.replace("assert '290 closed scopes'in s;s=s.replace('290 closed scopes','291 closed scopes',1)","assert '291 closed scopes'in s;s=s.replace('291 closed scopes','292 closed scopes',1)")
  text=text.replace("at=s.index('## Latest E990')","at=s.index('## Latest E991')")
  text=text.replace("literal edit certainty versus explicit editorial boundaries","all-optimal editorial span endpoint necessity")
  text=text.replace("'changed_cost','outside_by_class','prediction_pass','P1'","'changed_cost','outside_by_class','boundary_by_class','cost_compatibility_prediction','prediction_pass','P1'")
  text=text.replace('E992_EDITORIAL_ALIGNMENT_CALIBRATION_REPORT.md','E992_UNIVERSAL_EDITORIAL_BOUNDARY_REPORT.md')
  text=text.replace('No next experiment registered. E992 closes fixed-edit versus editorial-boundary\ncalibration;', 'No next experiment registered. E992 closes fixed editorial-endpoint necessity\ncalibration;')
  text=text.replace('291closed/26originalpartials.','292closed/26originalpartials.')
  text=text.replace("f'E992 CLOSED fixed-edit/editorial-boundary calibration:","f'E992 CLOSED all-optimal editorial span endpoint necessity:")
  text=text.replace('Complete existing E013paired editorial control calibration only','Complete existing E013paired editorial endpoint-necessity calibration only')
 ast.parse(text);path='tools/'+dest;(R/path).open('xb').write(text.encode());bindings[path]=sha(path)
write('data/metadata/E992_code_preparation.json',dict(utc=now(),template_bindings={'tools/'+n:sha('tools/'+n)for n in names+['E991_control_A.py','E991_control_B.py']},new_template_bindings=bindings,inherited_E991_source_format_ID_retained=True,no_actual_source_decoding=True,scientific_endpoint_algorithms_separate=True))
print('E992 independently computed endpoint framework prepared; source schema ID preserved, no actual cache decoded.')
