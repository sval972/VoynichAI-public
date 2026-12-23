from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,copy
R=Path(__file__).resolve().parents[1];B='results/E799/v1/admission'
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def negative(receipt,decision,summary,network,checker):
    return receipt.get('stream') is None and receipt.get('body_path') is None and receipt.get('status') is None and isinstance(receipt.get('error'),str) and '10013' in receipt['error'] and decision.get('PDF_entity_ready') is False and decision.get('redirect_target') is None and summary.get('PDF_ready') is False and summary.get('container_ready') is False and summary.get('all_owned_children_ended') is True and summary.get('image_views')==0 and network.get('planned_requests')==1 and checker.get('returncode')==0 and checker.get('child_ended') is True
def main():
    r=read(B+'/00_receipt.json');d=read(B+'/00_decision.json');s=read(B+'/summary.json');n=read(B+'/network_summary.json');c=read(B+'/entity_checker_supervisor.json')
    assert negative(r,d,s,n,c)
    cases=['actual_stopped_branch']
    for idx,key,value in [(0,'status',200),(0,'body_path','unadmitted.bin'),(1,'PDF_entity_ready',True),(1,'redirect_target','https://example.org/'),(2,'container_ready',True),(2,'all_owned_children_ended',False),(2,'image_views',1),(3,'planned_requests',2),(4,'returncode',1),(4,'child_ended',False)]:
        values=copy.deepcopy([r,d,s,n,c]);values[idx][key]=value;assert not negative(*values);cases.append('reject_'+str(idx)+'_'+key)
    with (R/'results/E799/v1/negative_closure_controls_v2.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',post_result=True,no_new_network=True,cases=cases,does_not_repair_frozen_final=True),f,indent=2);f.write('\n')
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/E799_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    for x in read('data/metadata/E799_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    entity=read(B+'/entity_audit.json');assert entity['status']=='PASS_SCOPED_ENTITY_PROVENANCE' and entity['PDF_ready'] is False and entity['source_path'] is None
    for p,h in entity['bindings'].items():assert sha(p)==h;bindings[p]=h
    for stem,supname in [('00_network','00_network_supervisor'),('entity_checker','entity_checker_supervisor')]:
        launch=read(B+'/'+stem+'_launch.json');sup=read(B+'/'+supname+'.json');assert launch['child_pid']==sup['child_pid'] and launch['parent_pid']==sup['parent_pid'] and launch['command']==sup['command'] and sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and launch['utc']<=sup['utc']
        for label in ['stdout','stderr']:
            x=sup[label+'_raw'];assert sha(x['path'])==x['sha256'] and (R/x['path']).stat().st_size==x['bytes']
    start=read(B+'/00_network_start.json');assert start['pid']==read(B+'/00_network_supervisor.json')['child_pid'] and start['url']==read('data/metadata/E799_preregistration.json')['initial_URL_hypothesis']
    graph=read('data/raw/external_methods/E799/00_outer_error.json');assert all(x['partial_bytes'] is None for x in graph['nodes']) and any(x['type']=='PermissionError' and '10013' in x['message'] for x in graph['nodes'])
    assert sorted(p.name for p in (R/'data/raw/external_methods/E799').iterdir())==['00_outer_error.json']
    for p in ['01_network_start.json','container.json','container_child_launch.json','pdfinfo_child_launch.json']:assert not (R/B/p).exists()
    for p in ['results/E799/v1/render','results/E799/v1/pre_view_audit.json','results/E799/v1/observations','results/E799/v1/independent_audit.json','results/E799/v1/final_supervisor.json']:assert not (R/p).exists()
    for tag in ['qualification','freeze','acquisition']:
        g=read('logs/storage_resume_2026_10_03/E799_'+tag+'_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
    assert c['utc']<=s['utc']<=read('logs/storage_resume_2026_10_03/E799_acquisition_v1_guard.json')['finished_utc']
    for folder,pattern in [('results/E799/v1','*'),('data/raw/external_methods/E799','*'),('tools','*E799*.py'),('experiments','E799*'),('data/metadata','E799*'),('logs/storage_resume_2026_10_03','E799*')]:
        iterator=(R/folder).rglob(pattern) if folder=='results/E799/v1' else (R/folder).glob(pattern)
        for p in iterator:
            if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_FAILURE_PRESERVATION',P0='PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE',original_final_checker_unrun=True,post_result_audit_does_not_repair_qualification=True,P1='NOT_READY_NO_HTTP_RESPONSE_OR_PDF',P2='UNKNOWN_UNVIEWED',local_library_request_attempts=1,HTTP_responses=0,retained_entity_bytes=0,server_delivered_GET_count='UNKNOWN',parsers_or_renderers_or_views=0,all_owned_children_ended=True,seconds=s['seconds'],bindings=bindings,checked_bindings=len(bindings),source_availability_or_identity_not_tested=True,no_retry_or_bypass=True,separate_code_not_external_review=True)
    with (R/'results/E799/v1/independent_audit_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','P0','P1','P2','checked_bindings']}))
if __name__=='__main__':main()
