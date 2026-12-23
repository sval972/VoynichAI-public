from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E968_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E967_io.py','E967_request.py','E967_packet.py','E967_location_A.py','E967_location_B.py','E967_worker.py','E967_driver.py','E967_actual_driver_entry.py','E967_fixture_source_worker.py','E967_qualification_helpers.py','authorize_E967_call.py','build_E967_OP.py','final_E967.py','freeze_E967.py','issue_E967_launch_permit.py','prepare_E967_reading.py','record_E967_reading.py','qualify_E967.py','qualify_E967_outer.py','close_E967.py','prepare_E967_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E967','E968')
 if name=='E967_io.py':
  s=s.replace('def verify():\n','def verify():\n a=read("data/metadata/E967_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])\n')
 if name=='freeze_E967.py':
  needle="seed=io.read('data/metadata/E968_source_seed.json');assert io.sha(seed['parent_path'])==seed['parent_SHA256'];commit=";assert needle in s;s=s.replace(needle,'commit=')
  s=s.replace("{io.REG,seed['parent_path'],",'{io.REG,')
  needle='for p in paths:\n';assert needle in s;s=s.replace(needle,"payload=b''.join(p.encode()+b'\\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout;assert 'data/raw/catalogue/E896/entity.bin'not in paths\na=io.read('data/metadata/E967_process_partial.json');assert a['actual_HEAD_calls_started']==0 and all(not io.local(p).exists()for p in a['original_missing_paths'])\n"+needle)
 if name=='close_E967.py':
  s=s.replace("assert '266 closed scopes'in state and '## Latest E966'in state;state=state.replace('266 closed scopes','267 closed scopes',1).replace('## Latest E966','## Prior E966',1);at=state.index('## Prior E966')", "assert '267 closed scopes'in state and '## Latest E967'in state;state=state.replace('267 closed scopes','268 closed scopes',1).replace('## Latest E967','## Prior E967',1);at=state.index('## Prior E967')")
  s=s.replace('267closed/19originalpartials','268closed/20originalpartials')
 ast.parse(s);(R/'tools'/name.replace('E967','E968')).open('xb').write(s.encode())
write('data/metadata/E968_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},packaging_prospective_only=True,old_E967_original_absences_protected=True,old_local_catalogue_parent_not_read_or_bound=True,no_source_operation=True))
print('E968 exact new entries prepared; historical-only parent excluded before freeze, no HEAD.')
