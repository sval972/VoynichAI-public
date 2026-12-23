from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E970_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E965_io.py','E965_project_A.py','E965_project_B.py','E965_claims_A.py','E965_claims_B.py','E965_claim_entry.py','E965_ledger_assembly.py','E965_worker.py','E965_driver.py','E965_control_worker.py','E965_clock.py','E965_qualification_helpers.py','build_E965_OP.py','final_E965.py','qualify_E965.py','qualify_E965_outer.py','freeze_E965.py','issue_E965_launch_permit.py','authorize_E965_call.py','prepare_E965_reading.py','record_E965_reading.py','close_E965.py','prepare_E965_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n')
 for old,new in [('E965','E970'),('GENERATOR_RULE','ENCODING_RULE'),('GENERATOR_INPUT','ENCODING_INPUT'),('Ars','Cognitive'),('ars','cognitive'),('Combinatoria','Optimization'),('combinatoria','optimization')]:s=s.replace(old,new)
 if name=='E965_io.py':
  needle='def verify():\n';assert needle in s;s=s.replace(needle,needle+' for oldscope in ["E967","E968"]:\n  a=read("data/metadata/"+oldscope+"_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])\n')
 if name=='freeze_E965.py':
  needle='for p in paths:\n';assert needle in s;s=s.replace(needle,"payload=b''.join(p.encode()+b'\\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout\n"+needle)
 if name=='close_E965.py':
  s=s.replace('E970_MATERIAL_GENERATOR_READINESS_REPORT.md','E970_PUBLISHER_ENCODING_READINESS_REPORT.md')
  needle="assert '264 closed scopes'in state and '## Latest E964'in state;state=state.replace('264 closed scopes','265 closed scopes',1).replace('## Latest E964','## Prior E964',1);at=state.index('## Prior E964')";assert needle in s;s=s.replace(needle,"assert '269 closed scopes'in state and '## Latest E969'in state;state=state.replace('269 closed scopes','270 closed scopes',1).replace('## Latest E969','## Prior E969',1);at=state.index('## Prior E969')")
  s=s.replace('265closed/19originalpartials','270closed/21originalpartials').replace('catalogue-grounded material-generator','publisher encoding').replace('generator+input','encoding+input').replace('generator-input','encoding-input').replace('generator_and_input_claim_presence','encoding_and_input_claim_presence')
 ast.parse(s);(R/'tools'/name.replace('E965','E970')).open('xb').write(s.encode())
s=(R/'data/metadata/E965_capture_code.js.txt').read_bytes().decode().replace('E965','E970');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E970_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E970_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E970_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},new_encoding_input_field_and_cognitive_optimization_literals=True,cutoff_expected_positions_recomputed_by_literal_length=True,old_partials_and_absences_checked=True,no_source_operation=True));print('E970 publisher window/encoding claims framework prepared; no article request.')
