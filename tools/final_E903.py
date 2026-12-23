from pathlib import Path
import sys
import subprocess
from datetime import datetime
R = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E903_io import read,write,sha,now,permit,guard,FREEZE,REG,BASE,local
permit()
g = guard('OP_E903_authorize_call_v1')
f = read(FREEZE)
intent = read(BASE+'/tool_intent.json')
plan = read('data/metadata/E903_tool_plan.json')
assert intent['exact_args'] == plan['calls'][0] and intent['tool_plan_SHA256'] == sha('data/metadata/E903_tool_plan.json')
raw = BASE+'/raw/0.json'
assert local(raw).is_file() and sorted(p.name for p in local(BASE+'/raw').iterdir()) == ['0.json']
e = read(raw)
assert datetime.fromisoformat(e['started_utc'].replace('Z','+00:00')) > datetime.fromisoformat(g['finished_utc'])
assert e['call_args'] == intent['exact_args']
local(BASE+'/run').mkdir(exist_ok=False)
processes = []
for role in ['producer','reference']:
    dest = BASE+'/run/'+role+'.json'
    timed_out = False
    with local(BASE+'/run/'+role+'.stdout').open('xb') as stdout, local(BASE+'/run/'+role+'.stderr').open('xb') as stderr:
        p = subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(R/'tools/E903_worker.py'),role,raw,dest],cwd=R,stdout=stdout,stderr=stderr)
        try:
            rc = p.wait(timeout=read(REG)['worker_timeout'])
        except subprocess.TimeoutExpired:
            timed_out = True
            p.kill(); rc = p.wait(timeout=10)
    process = dict(role=role,pid=p.pid,returncode=rc,timed_out=timed_out,reaped=p.poll() is not None,
        receipt_exists=local(dest).is_file())
    write(BASE+'/run/'+role+'_process.json',process)
    processes.append(process)
    if timed_out or rc or not process['receipt_exists']:
        break
bindings = dict(f['bindings'])
for path in [FREEZE,BASE+'/launch_permit.json',BASE+'/tool_intent.json',raw]:
    bindings[path] = sha(path)
for path in local(BASE+'/run').iterdir():
    if path.is_file():
        bindings[path.relative_to(R).as_posix()] = sha(path.relative_to(R))
ended = all(x['reaped'] for x in processes)
if len(processes) != 2 or not all(x['returncode']==0 and not x['timed_out'] and x['receipt_exists'] for x in processes):
    result = dict(utc=now(),P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',prediction_pass=None,
        projection=None,processes=processes,all_owned_children_ended=ended,bindings=bindings)
else:
    p,q = [read(BASE+'/run/'+role+'.json') for role in ['producer','reference']]
    assert p['role']=='producer' and q['role']=='reference'
    assert p['raw_SHA256']==q['raw_SHA256']==sha(raw) and p['projection']==q['projection']
    projection = p['projection']
    stage = ('SOURCE_TOOL_EXCEPTION' if projection['tool_raised'] else
        'CANDIDATE_LITERAL_URL_ONLY' if projection['selected_URL'] else 'NO_CANDIDATE_IN_REGISTERED_WINDOW')
    result = dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=stage,
        prediction_pass=projection['prediction_pass'],projection=projection,
        processes=processes,all_owned_children_ended=ended,source_tool_returned_and_wrapper_retained=True,
        serialized_wrapper_not_HTTP_entity_or_independent_witness=True,
        no_page_book_image_model_or_native_admission=True,bindings=bindings)
write(BASE+'/independent_audit.json',result)
print('E903 exact wrapper, independent window/span/order and terminal local actors retained; no source text displayed.')
