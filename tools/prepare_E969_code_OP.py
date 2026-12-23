from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E969_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E968_io.py','E968_request.py','E968_packet.py','E968_location_A.py','E968_location_B.py','E968_worker.py','E968_driver.py','E968_actual_driver_entry.py','E968_fixture_source_worker.py','E968_qualification_helpers.py','authorize_E968_call.py','build_E968_OP.py','final_E968.py','freeze_E968.py','issue_E968_launch_permit.py','prepare_E968_reading.py','record_E968_reading.py','qualify_E968.py','qualify_E968_outer.py','close_E968.py','prepare_E968_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E968','E969')
 if name=='E968_io.py':
  needle='def verify():\n';assert needle in s;s=s.replace(needle,needle+' a=read("data/metadata/E968_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])\n')
 if name=='close_E968.py':
  needle="assert '267 closed scopes'in state and '## Latest E967'in state;state=state.replace('267 closed scopes','268 closed scopes',1).replace('## Latest E967','## Prior E967',1);at=state.index('## Prior E967')";assert needle in s;s=s.replace(needle,"assert '268 closed scopes'in state and '## Latest E968'in state;state=state.replace('268 closed scopes','269 closed scopes',1).replace('## Latest E968','## Prior E968',1);at=state.index('## Prior E968')");s=s.replace('268closed/20originalpartials','269closed/21originalpartials')
 ast.parse(s);(R/'tools'/name.replace('E968','E969')).open('xb').write(s.encode())
write('data/metadata/E969_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},strict_sequential_terminal_execution_required=True,no_source_operation=True,old_partials_and_all_absences_preserved=True,source_or_predicate_unchanged=True));print('E969 new exact entries prepared before source; prior originals unchanged.')
