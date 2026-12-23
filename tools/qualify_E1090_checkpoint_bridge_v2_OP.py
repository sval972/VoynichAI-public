from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1090_checkpoint_final_adapter import validate_final
from tools.E1089_qualification_helpers import reject
prior=read('data/metadata/E1090_checkpoint_bridge_qualification.json');assert prior['status']=='PASS'
for p,h in prior['bindings'].items():assert sha(p)==h
g=read('logs/storage_resume_2026_10_03/OP_E1090_run_v1_guard.json');a=read('results/E1090/v1/independent_audit.json');assert validate_final(g,a);checks=1
for key,value in [('script','tools/other.py'),('worker_returncode',True),('worker_returncode',1),('storage_events',['bad']),('stop_reason','bad'),('worker_pid',True),('started_utc','9999'),('finished_utc','0000')]:
    z=copy.deepcopy(g);z[key]=value;assert reject(lambda:validate_final(z,a));checks+=1
for key,value in [('utc','0000'),('P0','NOT_READY'),('all_owned_children_ended',1),('actors',[])]:
    z=copy.deepcopy(a);z[key]=value;assert reject(lambda:validate_final(g,z));checks+=1
for i in range(3):
    for key,value in [('parent_pid',True),('child_ended',False),('returncode',True),('timeout',True)]:
        z=copy.deepcopy(a);z['actors'][i]['terminal'][key]=value;assert reject(lambda:validate_final(g,z));checks+=1
addition="  if scope=='E1090':\n   from tools.E1090_checkpoint_final_adapter import validate_final\n   assert validate_final(read('logs/storage_resume_2026_10_03/OP_E1090_run_v1_guard.json'),a)\n";old=(R/'tools/checkpoint_selected_scopes_target1_v46_stream.py').read_text();new=(R/'tools/checkpoint_selected_scopes_target1_v48_stream.py').read_text();assert new.count(addition)==1 and new.replace(addition,'').replace("'OP_E1090_run_v1' if scope=='E1090' else ",'')==old;checks+=1
old=(R/'tools/checkpoint_selected_scopes_target1_v47_stream.py').read_text();new=(R/'tools/checkpoint_selected_scopes_target1_v49_stream.py').read_text();assert new.replace('checkpoint_selected_scopes_target1_v48_stream','checkpoint_selected_scopes_target1_v46_stream')==old;checks+=1
paths=list(prior['bindings'])+['tools/E1090_checkpoint_final_adapter.py','tools/prepare_E1090_checkpoint_bridge_v2_OP.py','tools/qualify_E1090_checkpoint_bridge_v2_OP.py','tools/checkpoint_selected_scopes_target1_v48_stream.py','tools/checkpoint_selected_scopes_target1_v49_stream.py','tools/checkpoint_next_closed_scope_OP_v30.py','tools/checkpoint_E1090_v3_OP.py','data/metadata/E1090_checkpoint_bridge_qualification.json','data/metadata/E1090_checkpoint_schema_incident_v2.json','logs/storage_resume_2026_10_03/OP_E1090_run_v1_guard.json','results/E1090/v1/independent_audit.json']
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text())
write('data/metadata/E1090_checkpoint_bridge_qualification_v2.json',dict(utc=now(),status='PASS',checks=checks+prior['checks'],new_stage_link_checks=checks,no_fake_default_final_guard=True,source_or_body_views=0,bindings={p:sha(p)for p in sorted(set(paths))}));print('E1090 pinned-runtime plus actual-controller guard/PID/time/typed refusal adapters PASS; all old guards preserved.')
