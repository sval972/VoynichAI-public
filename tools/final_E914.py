from pathlib import Path
import sys,subprocess
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E914_io as io
io.permit();g=io.guard('OP_E914_authorize_call_v1');f=io.read(io.FREEZE)
intent=io.read(io.BASE+'/tool_intent.json');plan=io.read('data/metadata/E914_tool_plan.json')
assert intent['exact_args']==plan['calls'][0]and intent['tool_plan_SHA256']==io.sha('data/metadata/E914_tool_plan.json')
raw=io.BASE+'/raw/0.json';assert io.local(raw).is_file()and sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json']
envelope=io.read(raw);assert datetime.fromisoformat(envelope['started_utc'].replace('Z','+00:00'))>datetime.fromisoformat(g['finished_utc'])and envelope['call_args']==intent['exact_args']
io.local(io.BASE+'/run').mkdir(exist_ok=False);processes=[]
for role in ['producer','reference']:
 dest=io.BASE+'/run/'+role+'.json';timed=False
 with io.local(io.BASE+'/run/'+role+'.stdout').open('xb')as stdout,io.local(io.BASE+'/run/'+role+'.stderr').open('xb')as stderr:
  p=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(R/'tools/E914_worker.py'),role,raw,dest],cwd=R,stdout=stdout,stderr=stderr)
  try:rc=p.wait(timeout=io.read(io.REG)['worker_timeout'])
  except subprocess.TimeoutExpired:timed=True;p.kill();rc=p.wait(timeout=10)
 row=dict(role=role,pid=p.pid,returncode=rc,timed_out=timed,reaped=p.poll()is not None,receipt_exists=io.local(dest).is_file())
 io.write(io.BASE+'/run/'+role+'_process.json',row);processes.append(row)
 if timed or rc or not row['receipt_exists']:break
bindings=dict(f['bindings'])
for path in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json',raw]:bindings[path]=io.sha(path)
for path in io.local(io.BASE+'/run').iterdir():
 if path.is_file():bindings[path.relative_to(R).as_posix()]=io.sha(path.relative_to(R))
ended=all(x['reaped']for x in processes);common=dict(utc=io.now(),processes=processes,all_owned_children_ended=ended,bindings=bindings,
 serialized_wrapper_not_HTTP_entity_or_independent_witness=True,no_page_dataset_image_native_or_model_admission=True)
if len(processes)!=2 or not all(x['returncode']==0 and not x['timed_out']and x['receipt_exists']for x in processes):
 a=dict(**common,P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',prediction_pass=None,projection=None)
else:
 p,q=[io.read(io.BASE+'/run/'+role+'.json')for role in ['producer','reference']]
 assert p['role']=='producer'and q['role']=='reference'and p['raw_SHA256']==q['raw_SHA256']==io.sha(raw)
 assert p['status']==q['status']and p['projection']==q['projection'];proj=p['projection']
 stage='NOT_READY_CONTRACT'if proj is None else'SOURCE_TOOL_EXCEPTION'if proj['tool_raised']else'CANDIDATE_LITERAL_URL_ONLY'if proj['selected_URL']else'NO_NEW_CANDIDATE_IN_REGISTERED_WINDOW'
 a=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1=stage,prediction_pass=proj['prediction_pass']if proj is not None else None,
  projection=proj,complete_source_contract_refusal=proj is None,source_tool_returned_and_wrapper_retained=True)
io.write(io.BASE+'/independent_audit.json',a)
print('E914 original independent wrapper/window/URI final retained; no source text displayed.')
