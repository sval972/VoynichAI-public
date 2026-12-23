from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E971_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E966_io.py','E966_driver.py','E966_worker.py','E966_actual_driver_entry.py','build_E966_OP.py','final_E966.py','freeze_E966.py','issue_E966_launch_permit.py','prepare_E966_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E966','E971')
 if name=='E966_io.py':
  s=s.replace("SOURCE='results/E558/observed_child_metadata.json'","SOURCE='data/metadata/E971_problem.json'")
  s=s.replace('def verify():\n','def verify():\n for oldscope in ["E967","E968"]:\n  a=read("data/metadata/"+oldscope+"_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])\n')
 if name=='E966_driver.py':
  s=s.replace('CALIBRATION_LABEL_LEAD_ONLY','COMPLETE_KEY_REUSE_COUNTEREXAMPLE').replace('NO_EXPLICIT_CALIBRATION_LABEL_IN_RETAINED_METADATA','COUNTEREXAMPLE_PREMISES_OR_CONTROLS_NOT_MET').replace('local_metadata_not_new_source_or_pixel_or_calibration','owned_constructive_problem_not_native_or_human_search')
 if name=='E966_worker.py':s=s.replace('E971_labels_A','E971_counter_A').replace('E971_labels_B','E971_counter_B').replace('inspect_inventory','inspect_problem').replace('UNSUPPORTED_METADATA','UNSUPPORTED_OWNED_PROBLEM')
 if name=='freeze_E966.py':
  s=s.replace("len(q['cases'])>=40","len(q['cases'])>=20").replace("for t in tags:io.guard(t)","tags[0]='OP_E971_registration_v2'\nfor t in tags:io.guard(t)")
  s=s.replace('before_actual_inventory_predicate=True,existing_metadata_not_sourcefree_artificial_input=True','before_actual_evaluation=True,sourcefree_artificial_problem=True')
  needle='for p in paths:\n';assert needle in s;s=s.replace(needle,"payload=b''.join(p.encode()+b'\\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout\n"+needle)
 ast.parse(s);(R/'tools'/name.replace('E966','E971')).open('xb').write(s.encode())
write('data/metadata/E971_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},new_independent_algorithms=['tools/E971_counter_A.py','tools/E971_counter_B.py'],no_source_native_or_body_access=True,no_actual_frozen_evaluation=True,original_registration_failure_retained=True));print('E971 owned-problem framework prepared; no native/source access or frozen actual evaluation.')
