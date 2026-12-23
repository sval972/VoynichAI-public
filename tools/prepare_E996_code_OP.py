from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E996_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['io','runtime','driver','ledger_io','actual_driver_entry','worker','view','report','qualification_helpers']
files=['E995_'+n+'.py'for n in names]+['final_E995.py','build_E995_OP.py','qualify_E995_outer.py','prepare_E995_owned_presentation_OP.py','prepare_E995_reading.py','record_E995_reading.py','prepare_E995_stage_manifest_OP.py']
bindings={}
for name in files:
 source='tools/'+name;target=source.replace('E995','E996');s=(R/source).read_text().replace('E995','E996')
 if name=='E995_worker.py':s=s.replace('tools.E996_control_','tools.E995_control_')
 if name=='E995_qualification_helpers.py':s=s.replace("version='E996_LAST_ELIGIBLE_NATIVE_V1'","version='E995_LAST_ELIGIBLE_NATIVE_V1'")
 if name=='E995_io.py':
  needle='def verify():\n';s=s.replace(needle,needle+" old=read('data/metadata/E995_process_partial.json');assert old['actual_native_or_resource_cache_decodes']==old['actual_scientific_actors_started']==0 and old['original_final_not_backfilled_or_rerun']and all(not local(p).exists()for p in old['original_missing_paths'])\n")
 if name=='E995_report.py':s=s.replace('All26original partials','All27original partials')
 if name=='prepare_E995_reading.py':s=s.replace('only_aggregate_editorial_calibration=True','only_aggregate_last_eligible_shape_metadata=True')
 ast.parse(s);(R/target).open('xb').write(s.encode());bindings[target]=sha(target)
write('data/metadata/E996_code_preparation.json',dict(utc=now(),new_bindings=bindings,unchanged_qualified_scientific_bindings=r['unchanged_qualified_scientific_bindings'],source_spec_byte_identical_to_E995=True,new_scope_orchestration_only=True,before_first_actual_native_cache_decoding=True))
print('E996 orchestration prepared, unchanged E995scientific modules/spec, old missing paths protected.')
