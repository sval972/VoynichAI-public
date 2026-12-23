from pathlib import Path
import sys,ast,json,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E974_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E970_io.py','E970_project_A.py','E970_project_B.py','E970_claims_A.py','E970_claims_B.py','E970_claim_entry.py','E970_ledger_assembly.py','E970_worker.py','E970_driver.py','E970_control_worker.py','E970_clock.py','E970_qualification_helpers.py','build_E970_OP.py','final_E970.py','qualify_E970.py','qualify_E970_outer.py','freeze_E970.py','issue_E970_launch_permit.py','authorize_E970_call.py','prepare_E970_reading.py','record_E970_reading.py','close_E970.py','prepare_E970_stage_manifest_OP.py']
mapping={'Cognitive':'Cipher','cognitive':'cipher','Optimization':'Instructions','optimization':'instructions'}
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E970','E974');s=re.sub(r'(?<![A-Za-z0-9_])(Cognitive|cognitive|Optimization|optimization)(?![A-Za-z0-9_])',lambda m:mapping[m.group()],s)
 if name=='close_E970.py':
  s=s.replace('E974_PUBLISHER_ENCODING_READINESS_REPORT.md','E974_KEY_INSTRUCTIONS_READINESS_REPORT.md')
  needle="assert '269 closed scopes'in state and '## Latest E969'in state;state=state.replace('269 closed scopes','270 closed scopes',1).replace('## Latest E969','## Prior E969',1);at=state.index('## Prior E969')";assert needle in s;s=s.replace(needle,"assert '273 closed scopes'in state and '## Latest E973'in state;state=state.replace('273 closed scopes','274 closed scopes',1).replace('## Latest E973','## Prior E973',1);at=state.index('## Prior E973')");s=s.replace('270closed/21originalpartials','274closed/21originalpartials').replace('publisher encoding source window','historical key-instructions source window')
 ast.parse(s);(R/'tools'/name.replace('E970','E974')).open('xb').write(s.encode())
s=(R/'data/metadata/E970_capture_code.js.txt').read_bytes().decode().replace('E970','E974');start=s.index('const args=');end=s.index(';',start);s=s[:start]+'const args='+json.dumps(read('data/metadata/E974_tool_plan.json')['calls'][0],separators=(',',':'))+s[end:];(R/'data/metadata/E974_capture_code.js.txt').open('xb').write(s.encode());write('data/metadata/E974_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},working_E970_postrevision_code_reused=True,whole_token_substitution_preserves_standard_identifiers=True,new_Cipher_Instructions_boundaries_and_length_based_cutoff=True,old_partials_and_all_absences_preserved=True,no_source_operation=True));print('E974 working two-phase implementation adapted before source, no query/open.')
