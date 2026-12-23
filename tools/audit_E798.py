from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E798_reference import url_query,url_metadata,volume,title,catalogue,choose,metadata,inspect,payload,accepted_http,reference_stop
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E798_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/E798/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['URI_cases']:
        try:u=url_query(f['value']) if f['kind']=='query' else url_metadata(f['value'])
        except ValueError:u=None
        assert u==f['expected']
    for f in q['volume_cases']:assert volume(f['value'])==f['volume'] and title(f['value'])==f['title']
    for f in q['catalogue_cases']:assert catalogue(f['value'])==f['expected']
    for f in q['selection_cases']:assert choose(f['slots'])==f['expected']
    for f in q['metadata_cases']:assert metadata(f['value'],'a')==f['expected']
    for f in q['HTTP_cases']:assert accepted_http(f['receipt'],url_query(0))==f['expected']
    for f in q['body_cases']:
        b=b' '*2097153 if f['oversize_spaces'] else bytes.fromhex(f['body_hex'])
        assert inspect(f['index'],f['receipt'],b,f['URL'],'a')==f['expected']
    for f in q['driver_cases']:assert not f['network'] and f['actual_calls']==f['expected_calls'] and read(f['summary_path'])['stop_reason']==f['expected_stop']
    dr=q['reader_driver'];plan=read(dr['plan_path']);text=''.join((R/dr['prefix']/c['path']).read_text() for c in plan['chunks']);assert text==dr['expected_payload'] and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256'] and dr['exclusive_directory']
    op=read('results/OP005/v1/independent_audit_v2.json');assert op['all_complete'] and op['all_entity_prefixes_exact'] and op['all_statuses_and_grid_coverage_exact'] and not op['strict_wire_validation_claimed']
    old=read('results/E789/v1/qualification.json');assert old['status']=='PASS' and len(old['supervisor_cases'])==3 and all(f['result']['child_ended'] for f in old['supervisor_cases'])
    base='results/E798/v1/run';start=read(base+'/start.json');summary=read(base+'/summary.json');ledger=read(base+'/ledger.json')
    assert summary['all_owned_children_ended'] and summary['seconds']<=600 and not summary['parent_deadline_exceeded'] and summary['PDF_or_file_downloads']==summary['image_views']==0 and not summary['native_or_protected_body']
    assert stamp(q['utc'])<stamp(read('data/metadata/E798_code_freeze.json')['utc'])<stamp(start['utc'])
    plans=summary['plans'];assert 2<=len(plans)<=4 and plans[:2]==[dict(index=i,kind='catalogue',url=url_query(i)) for i in range(2)]
    starts=list((R/base).glob('*_network_start.json'));assert len(starts)<=4;checked=[];slots=[{},{}];total=0;selection=None
    for i,p in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==p
        if i>=2:
            assert selection is not None and selection['catalogue_pair_ready'];identity=selection['selected_identifiers'][i-2]
            assert p==dict(index=i,kind='metadata',identifier=identity,url=url_metadata(identity))
        sup=read(base+f'/{i:02d}_supervisor.json');launch=read(base+f'/{i:02d}_child_launch.json');assert sup['child_ended'] and sup['child_pid']==launch['child_pid'] and sup['parent_pid']==launch['parent_pid']==start['parent_pid']
        if sup['timeout'] or sup['returncode']!=0:assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT';break
        n=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json')
        assert n['pid']==sup['child_pid'] and n['parent_pid']==start['parent_pid'] and n['plan']==p and r['index']==i and r['url']==p['url'] and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and not r['credentials_or_cookies'] and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY'
        assert stamp(start['utc'])<=stamp(n['utc'])<=stamp(r['utc'])<=stamp(r['finished_utc'])<=stamp(sup['utc'])
        if i:assert stamp(read(base+f'/{i-1:02d}_supervisor.json')['utc'])<stamp(n['utc'])
        if i>=2:assert stamp(read(base+'/01_supervisor.json')['utc'])<stamp(read(base+'/selection.json')['utc'])<stamp(n['utc'])
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E798/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256'];total+=len(body)
        st=r.get('stream')
        if st:assert st['retained_bytes']==len(body) and st['sha256']==r['sha256'] and sha(st['error_graph_path'])==st['error_graph_sha256'] and not st['automatic_retry'] and not st['unclassified_error_fragments_appended_to_entity'] and not st['strict_wire_framing_validation_claimed']
        a=inspect(i,r,body,p['url'],p.get('identifier'));assert a==read(base+f'/{i:02d}_analysis.json');stop=reference_stop(r,body)
        if stop:assert summary['stop_reason']==stop and len(starts)==i+1
        if i<2:slots[i]=a
        if i==1 and not stop:
            selection=choose(slots);saved=read(base+'/selection.json');assert {k:v for k,v in saved.items() if k!='utc'}==selection
            if not selection['catalogue_pair_ready']:assert summary['stop_reason']=='CATALOGUE_PAIR_NOT_READY' and len(starts)==2
            elif not selection['selected_identifiers']:assert summary['stop_reason']=='NO_QUALIFIED_HOLDING_IDS' and len(starts)==2
            else:assert len(plans)==2+len(selection['selected_identifiers'])
        checked.append(dict(index=i,kind=p['kind'],identifier=p.get('identifier'),HTTP_status=r.get('status'),bytes=len(body),analysis=a))
    assert total<=8388608 and summary['completed']==[dict(index=d['index'],P1=d['analysis']['P1'],P2=d['analysis']['P2']) for d in checked]
    assert ledger==dict(analyses=[{k:v for k,v in d.items() if k in ['index','kind','identifier','analysis']} for d in checked],selection=selection,source_role='Catalogue and holding metadata DEVELOPMENT only',file_downloads=0)
    lead=any(d['analysis']['P3']=='VOLUME2_PDF_METADATA_LEAD_ONLY' for d in checked);assert summary['qualified_volume2_metadata_lead']==lead and summary['fixed_direct_Bandini_lookup_closed']==(not lead)
    if summary['stop_reason'] is None:assert len(checked)==len(starts)==len(plans)
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E798_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E798_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    assert read('data/metadata/E798_network_permission.json')['sandbox_permissions']=='require_escalated'
    raw=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())) for p in sorted((R/'data/raw/external_methods/E798').rglob('*')) if p.is_file()]
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_BANDINI_DIGITIZER_METADATA',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),actual_network_starts=len(starts),entity_bytes=total,requests=checked,raw_inventory=raw,selection=selection,qualified_volume2_metadata_lead=lead,fixed_direct_Bandini_lookup_closed=not lead,all_owned_children_ended=True,PDF_or_file_downloads=0,source_role='Catalogue/holding metadata DEVELOPMENT only',witness_identity=False,physical_folio_or_rule_verified=False,producer_imports=False,external_peer_review=False,old_process_retention_controls_reused_by_hash=True,strict_wire_validation_claimed=False)
    with (R/'results/E798/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes','qualified_volume2_metadata_lead','fixed_direct_Bandini_lookup_closed']}))
if __name__=='__main__':main()
