from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E829_io as io
from tools.E829_reference import observation,identity
from tools.E829_preservation_v2 import validate_failure,PARTIAL
for name in ['E829_preservation_registration_v2','E829_preservation_freeze_v2']:
 for p,h in io.read('data/metadata/'+name+'.json')['bindings'].items():assert io.sha(p)==h,p
io.verify();reg=io.read('data/metadata/E829_preregistration.json');assert io.sha(reg['source_path'])==reg['source_sha256']
pre=io.read(io.BASE+'/pre_view_audit.json');assert pre['ready']
for p,h in pre['bindings'].items():assert io.sha(p)==h,p
tags=['E829_qualification_v1','E829_freeze_v1','E829_geometry_v1','OP_E829_geometry_audit_v1','E829_render_v1','OP_E829_pre_view_v1','E829_preservation_registration_v2','E829_preservation_qualification_v2','E829_preservation_freeze_v2']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
prior=io.read('logs/storage_resume_2026_10_03/OP_E829_pre_view_v1_guard.json')['finished_utc'];obs=[]
assert [r['PDF_page'] for r in pre['pages']]==list(range(37,45))
for row in pre['pages']:
 page=row['PDF_page'];stem=io.BASE+f'/observations/{page:02}'
 intent=io.read(stem+'_view_intent.json');o=io.read(stem+'_observation.json')
 assert observation(o,row) and o['view_status']=='COMPLETE' and all(intent[k]==row[k] for k in ['PDF_page','path','sha256','pixels'])
 assert prior<=intent['utc']<=o['utc'];prior=o['utc'];obs.append(o)
assert len(list(io.local(io.BASE+'/observations').glob('*_view_intent.json')))==len(list(io.local(io.BASE+'/observations').glob('*_observation.json')))==8
assert not io.local(io.BASE+'/observations/stop.json').exists()
d=io.read(io.BASE+'/observations/instruction_decision.json');assert prior<=d['utc'];p1,anchors=identity(obs,d);assert d['P1']==p1=='FOUR_INSTRUCTION_RECORDS_LOCATED' and d['P2']=='FIXED_WINDOW_READING_ONLY'
assert all(not (x['PDF_page']==43 and x['literal_index']==1) for x in anchors)
launch=io.read(io.BASE+'/final_child_launch.json');result=io.read(io.BASE+'/final_supervisor.json');guard=io.read('logs/storage_resume_2026_10_03/OP_E829_final_v1_guard.json')
raw={k:io.local(result[k+'_raw']['path']).read_bytes() for k in ['stdout','stderr']}
assert b'FileNotFoundError' in raw['stderr'] and b'E829_registration_v1_guard.json' in raw['stderr']
status=validate_failure(launch,result,guard,raw,io.local('logs/storage_resume_2026_10_03/E829_registration_v1_guard.json').exists(),io.local(io.BASE+'/independent_audit.json').exists());assert status==PARTIAL and d['utc']<=launch['utc']
paths=set(io.read('data/metadata/E829_preregistration.json')['bindings'])|set(io.read('data/metadata/E829_code_freeze.json')['bindings'])|set(pre['bindings'])
paths|={p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()}
paths|={'data/metadata/E829_preregistration.json','data/metadata/E829_code_freeze.json','data/metadata/E829_preservation_registration_v2.json','data/metadata/E829_preservation_freeze_v2.json','results/E829/preservation_qualification_v2.json'}
paths|=set(io.read('data/metadata/E829_preservation_freeze_v2.json')['bindings'])
paths|={'logs/storage_resume_2026_10_03/'+tag+suffix for tag in tags+['OP_E829_final_v1'] for suffix in ['.log','_guard.json']}
bindings={p:io.sha(p) for p in sorted(paths)}
io.write('results/E829/preservation_audit_v2.json',dict(utc=io.now(),status=status,P0=status,original_final_returncode=1,original_final_audit_absent=True,original_registration_guard_absent=True,original_final_not_rerun=True,no_original_status_repair=True,record_gate_using_already_frozen_reference=p1,documentary_anchors=anchors,P2='FIXED_WINDOW_READING_ONLY',P3='FULL_ENCODER_NOT_READY_FOR_IMPLEMENTATION',pages_viewed=list(range(37,45)),new_source_views_or_decode_or_parse=0,checked_bindings=len(bindings),bindings=bindings,selected_original_runtime_files_checked=len(io.read('data/metadata/E829_code_freeze.json')['runtime_files']),all_actual_children_ended=True,no_native_or_protected_exposure=True,semantic_observer_count=1,external_review=False))
print(json.dumps(dict(status=status,record_gate=p1,pages=8,bindings=len(bindings))))
