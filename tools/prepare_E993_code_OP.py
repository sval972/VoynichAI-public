from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E993_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E991_io.py','E991_worker.py','E991_driver.py','E991_runtime.py','E991_ledger_io.py','E991_actual_driver_entry.py','final_E991.py','build_E991_OP.py','qualify_E991_outer.py','issue_E991_launch_permit.py','prepare_E991_reading.py','record_E991_reading.py','prepare_E991_owned_presentation_OP.py','prepare_E991_stage_manifest_OP.py'];bindings={}
for name in names:
 text=(R/'tools'/name).read_bytes().decode().replace('E991','E993');dest='tools/'+name.replace('E991','E993');ast.parse(text);(R/dest).open('xb').write(text.encode());bindings[dest]=sha(dest)
write('data/metadata/E993_code_preparation.json',dict(utc=now(),template_bindings={'tools/'+n:sha('tools/'+n)for n in names},new_template_bindings=bindings,scientific_bound_and_reference_record_logic_separate=True,no_actual_cache_or_edit_DP=True))
print('E993 bounded framework prepared without actual source decoding or distance search.')
