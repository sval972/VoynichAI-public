from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E995_preregistration.json')['bindings'].items():assert sha(p)==h,p
for p,h in read('results/E995/v1/math_qualification.json')['algorithm_bindings'].items():assert sha(p)==h,p
names=['E993_io.py','E993_driver.py','E993_runtime.py','E993_ledger_io.py','E993_actual_driver_entry.py','final_E993.py','build_E993_OP.py','qualify_E993_outer.py','issue_E993_launch_permit.py','prepare_E993_reading.py','record_E993_reading.py','prepare_E993_owned_presentation_OP.py','prepare_E993_stage_manifest_OP.py'];bindings={}
for name in names:
 text=(R/'tools'/name).read_text().replace('E993','E995')
 if name=='E993_driver.py':text=text.replace("('no_source_text_coordinates_human_output_native_or_holdout',True)","('no_native_word_or_operator_human_output_no_protected_input',True),('fresh_reused_native_TRAIN_body_and_shape_analysis',True)")
 ast.parse(text);path='tools/'+name.replace('E993','E995');(R/path).open('xb').write(text.encode());bindings[path]=sha(path)
write('data/metadata/E995_code_preparation.json',dict(utc=now(),source_templates={'tools/'+n:sha('tools/'+n)for n in names},new_template_bindings=bindings,native_TRAIN_analysis_disclosure_not_old_source_free_flag=True,no_actual_native_or_resource_body_decoded=True))
print('E995 checked-execution framework prepared with explicit reused-native TRAINanalysis disclosure; actual caches not decoded.')
