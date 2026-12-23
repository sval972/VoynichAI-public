from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E784_reference import source_entity_ready,delivery_location,dimensions
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E784_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    add=read('data/metadata/E784_execution_addendum_v2.json')
    for p,h in add['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    early=read('logs/storage_resume_2026_10_03/E784_render_audit_v1_guard.json');assert early['worker_returncode']==1 and not early['storage_events'] and not early['stop_reason']
    assert add['before_views'] and add['scientific_gate_algorithm_unchanged'] and add['P0']=='PARTIAL_EARLY_RENDER_AUDIT_ORDERING'
    q=read('results/E784/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['no_source_PDF_read']
    for c in q['entity_cases']:assert source_entity_ready(c['receipt'],bytes.fromhex(c['body_hex']),c['entry'])==c['expected']
    for c in q['redirect_cases']:assert delivery_location(c['receipt'],'item','file.pdf')==c['expected']
    for c in q['geometry_cases']:
        args=[float(x) if isinstance(x,str) and x in ['inf','nan'] else x for x in c['arguments']]
        try:actual=dimensions(*args)
        except ValueError:actual=None
        assert actual==c['expected']
    base='results/E784/v1/admission';summary=read(base+'/summary.json');a=read(base+'/entity_audit.json');reg=read('data/metadata/E784_preregistration.json');freeze=read('data/metadata/E784_code_freeze.json');start=read(base+'/start.json')
    assert stamp(q['utc'])<stamp(freeze['utc'])<stamp(start['utc']) and summary['all_children_ended'] and a['before_container_parse']
    assert summary['P1']==('PASS_EXACT_METADATA_BOUND_PDF' if a['PDF_entity_ready'] else 'NOT_READY')
    url=reg['initial_URL_hypothesis'];receipts=[]
    for i in range(2):
        if not (R/base/f'{i:02d}_intent.json').exists():break
        intent=read(base+f'/{i:02d}_intent.json');assert intent['url']==url
        s=read(base+f'/{i:02d}_supervisor.json');assert s['child_ended'] and s['parent_pid']==start['parent_pid']
        if s['timeout'] or s.get('returncode')!=0:break
        ns=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json');assert ns['parent_pid']==start['parent_pid'] and ns['intent']==intent and stamp(intent['utc'])<=stamp(ns['utc']) and r['url']==url and r['GET_attempts']==1
        body=(R/r['body_path']).read_bytes() if r['body_path'] else b''
        if r['body_path']:assert len(body)==r['bytes']<=33554432 and sha(r['body_path'])==r['sha256']
        if r.get('stream'):assert sha(r['stream']['error_graph_path'])==r['stream']['error_graph_sha256']
        ready=source_entity_ready(r,body,reg['metadata_file_entry']);target=delivery_location(r,reg['identifier'],reg['literal_filename']) if i==0 else None
        d=read(base+f'/{i:02d}_decision.json');assert d['PDF_entity_ready']==ready and d['normal_delivery_redirect_target']==target
        receipts.append(dict(index=i,status=r.get('status'),bytes=len(body),ready=ready,delivery_target=target))
        if ready or target is None:break
        assert stamp(r['finished_utc'])<=stamp(read(base+'/01_intent.json')['utc']);url=target
    assert len(list((R/base).glob('*_network_start.json')))<=2 and len(list((R/base).glob('*_receipt.json')))==len(receipts)
    permission=read('data/metadata/E784_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof']
    views=[];pagecount=None
    if summary['P2']=='PASS_CONTAINER_AND_SELECTED_GEOMETRY_ONLY':
        c=read(base+'/pypdf_container.json');pop=read(base+'/Poppler_container.json');pagecount=c['pages'];assert not c['encrypted'] and pagecount>=10 and c['geometry_error'] is None
        assert int(re.search(r'^Pages:\s+(\d+)',pop['stdout'],re.M)[1])==pagecount and re.search(r'^Encrypted:\s+no\b',pop['stdout'],re.M)
        assert stamp(a['utc'])<stamp(c['utc']) and not c['bodytext_extracted'] and not c['images_rendered']
        for row in c['selected_geometry']:
            b=row['media_box'];assert dimensions(b[2]-b[0],b[3]-b[1],row['rotation'],row['UserUnit'])==row['pixels']
        assert sum(row['pixels'][0]*row['pixels'][1]*3 for row in c['selected_geometry'])<=96*1024*1024
        if (R/'results/E784/v1/render_audit.json').exists():
            render=read('results/E784/v1/render_audit.json');assert render['status']=='PASS_BEFORE_VIEWS' and render['pagecount']==pagecount
            freeze_obs=read('results/E784/v1/observation_freeze.json')
            for p,h in freeze_obs['bindings'].items():assert sha(p)==h,p;bindings[p]=h
            for n,row in enumerate(render['geometry'],1):
                intent=read(f'literature/notes/E784/view_{n:02d}_intent.json');ret=read(f'results/E784/v1/view_{n:02d}_return.json');o=read(f'literature/notes/E784/observation_{n:02d}.json')
                assert intent['PDF_page']==ret['PDF_page']==o['PDF_page']==n and intent['path']==ret['path']==o['path']==row['path'] and intent['sha256']==ret['sha256']==o['sha256']==sha(row['path'])
                assert stamp(render['utc'])<stamp(intent['utc'])<=stamp(ret['utc'])<=stamp(o['utc'])<stamp(freeze_obs['utc'])
                assert intent['detail_requested']==ret['detail_returned']=='original' and o['reading_status'] in ['READABLE','PARTIAL','UNREAD'] and o['native_or_protected_body'] is False
                assert all(type(x) is str for x in o['visible_literals']+o['visual_observations']+o['inferences']+o['unknowns'])
                if views:assert stamp(views[-1]['observation_utc'])<stamp(intent['utc'])
                views.append(dict(PDF_page=n,reading_status=o['reading_status'],printed_page_label=o['printed_page_label'],observation_utc=o['utc']))
            assert len(views)==10
    tags=['registration_v1','qualification_v1','freeze_v1','pipeline_v1']
    if views:tags+=['render_v1','render_audit_v2','observations_freeze_v1']
    for tag in tags:
        g=read(f'logs/storage_resume_2026_10_03/E784_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E784_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_SCOPED_MECHANICAL_RECORD',P0='PARTIAL_EARLY_RENDER_AUDIT_ORDERING',checked_bindings=len(bindings),requests=receipts,PDF_entity_ready=a['PDF_entity_ready'],container=summary['P2'],pagecount=pagecount,views=views,same_agent_separate_implementation=True,external_peer_review=False,source_reading_single_observer=True,strict_wire_validation_claimed=False,native_or_protected_body=False,limits='Byte/hash/redirect/chronology/geometry/exposure checks, not literal reading accuracy, adequate historical definitions or physical collation')
    with (R/'results/E784/v1/independent_audit_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(dict(status=out['status'],checked_bindings=len(bindings),requests=len(receipts),pagecount=pagecount,views=len(views))))
if __name__=='__main__':main()
