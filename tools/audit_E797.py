from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E797_reference import select,url,metadata,url_item,inspect,payload,reference_stop
from tools.E796_reference import structure
from tools.E781_reference import decode
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E797_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/E797/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['source_cases']:assert select(f['index'],f['collections'])==f['expected']
    synthetic_selection=q['source_cases'][0]['expected']
    for f in q['URI_cases']:
        try:u=url(f['index'],f['token'],f['value'])
        except ValueError:u=None
        assert u==f['expected']
    for f in q['metadata_cases']:assert metadata(f['value'],synthetic_selection)==f['expected']
    for f in q['URL_cases']:assert url_item(f['value'])==f['expected']
    for f in q['body_cases']:
        b=b' '*2097153 if f['oversize_spaces'] else bytes.fromhex(f['body_hex'])
        assert inspect(f['index'],f['receipt'],b,f['URL'],synthetic_selection)==f['expected']
    for f in q['payload_cases']:assert list(payload(f['metadata_analysis'],f['metadata'],f['URL_analysis'],f['URL_record']))==f['expected']
    for f in q['driver_cases']:assert f['actual_calls']==f['expected_calls'] and not f['network'] and read(f['summary_path'])['stop_reason']==f['expected_stop'] and read(f['summary_path'])['URL_destinations_followed']==0
    driver=q['reader_driver'];plan=read(driver['plan_path']);text=''.join((R/driver['prefix']/c['path']).read_text() for c in plan['chunks']);assert text==driver['expected_payload'] and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256'] and driver['exclusive_directory']
    rebuilt=dict(P1='RETAINED_COMPLETE_JSON_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**structure(decode((R/'data/raw/external_methods/E794/00_entity.bin').read_bytes())))
    assert rebuilt==read('results/E796/v1/run/00_analysis.json') and read('results/E796/v1/independent_audit.json')['status']=='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX'
    oldplan=read('results/E796/v1/index_reading/plan.json');assert oldplan['ready'] and len(oldplan['chunks'])==7
    for i,c in enumerate(oldplan['chunks']):assert read(f'results/E796/v1/index_reading/view_{i:03d}.json')['chunk']==c
    assert read('results/E796/v1/manual_index_observations.json')['metadata_index_read_once_after_terminal_audit']
    expected=select(rebuilt,read('data/raw/external_methods/E789/00_entity.bin'));base='results/E797/v1/run';s=read(base+'/source_selection.json');start=read(base+'/start.json');summary=read(base+'/summary.json')
    assert {k:v for k,v in s.items() if k!='utc'}==expected and expected['ready'] and expected['entry_index']==205 and expected['collection_row_index']==9 and expected['pointer']=='607272' and expected['pointer_type']=='str' and expected['filename']=='607273.url'
    assert stamp(q['utc'])<stamp(read('data/metadata/E797_code_freeze.json')['utc'])<stamp(s['utc'])<=stamp(start['utc'])
    assert summary['all_owned_children_ended'] and summary['seconds']<=300 and not summary['parent_deadline_exceeded'] and summary['URL_destinations_followed']==summary['manuscript_body_OCR_image_or_vocabulary_requests']==summary['followup_outside_fixed_plan']==0 and not summary['native_or_protected_body']
    plans=summary['plans'];assert 1<=len(plans)<=2 and plans[0]==dict(index=0,kind='descriptive_metadata',pointer=expected['pointer'],url=url(0,'plutei',expected['pointer']))
    checked=[];total=0;starts=list((R/base).glob('*_network_start.json'));assert len(starts)<=2
    for i,p in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==p
        if i:
            prior=checked[0]['analysis'];assert prior['P1']=='COMPLETE_JSON_ENTITY_ONLY' and prior['P2']=='WORK_DESCRIPTIVE_METADATA_SCHEMA_ONLY' and prior['url_request_ready']
            assert p==dict(index=1,kind='URL_item_metadata',filename=expected['filename'],url=url(1,'plutei',expected['filename']))
            gate=read(base+'/url_gate.json');assert gate['filename']==expected['filename'] and gate['pointer']==expected['pointer'] and type(gate['pointer']) is str
        sup=read(base+f'/{i:02d}_supervisor.json');launch=read(base+f'/{i:02d}_child_launch.json');assert sup['child_ended'] and sup['child_pid']==launch['child_pid'] and sup['parent_pid']==launch['parent_pid']==start['parent_pid']
        if sup['timeout'] or sup['returncode']!=0:assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT';break
        n=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json')
        assert n['pid']==sup['child_pid'] and n['parent_pid']==start['parent_pid'] and n['plan']==p and r['index']==i and r['url']==p['url'] and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and not r['credentials_or_cookies'] and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY'
        assert stamp(start['utc'])<=stamp(n['utc'])<=stamp(r['utc'])<=stamp(r['finished_utc'])<=stamp(sup['utc'])
        if i:assert stamp(read(base+'/00_supervisor.json')['utc'])<stamp(gate['utc'])<stamp(n['utc'])
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E797/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256'];total+=len(body)
        st=r.get('stream')
        if st:assert st['retained_bytes']==len(body) and st['sha256']==r['sha256'] and sha(st['error_graph_path'])==st['error_graph_sha256'] and not st['automatic_retry'] and not st['unclassified_error_fragments_appended_to_entity'] and not st['strict_wire_framing_validation_claimed']
        a=inspect(i,r,body,p['url'],expected);assert a==read(base+f'/{i:02d}_analysis.json');stop=reference_stop(r,body)
        if stop:assert summary['stop_reason']==stop and len(starts)==i+1
        if i==0 and not stop:
            if a.get('url_request_ready'):assert len(plans)==2
            else:assert summary['stop_reason']=='METADATA_GATE_NOT_READY' and len(starts)==len(plans)==1
        checked.append(dict(index=i,HTTP_status=r.get('status'),bytes=len(body),analysis=a))
    assert total<=4194304 and summary['completed']==[dict(index=d['index'],P1=d['analysis']['P1'],P2=d['analysis']['P2']) for d in checked]
    if summary['stop_reason'] is None:assert len(checked)==len(starts)==len(plans)==2
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E797_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E797_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    assert read('data/metadata/E797_network_permission.json')['sandbox_permissions']=='require_escalated'
    raw=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())) for p in sorted((R/'data/raw/external_methods/E797').rglob('*')) if p.is_file()]
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_LITERAL_WORK_METADATA_URL_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),actual_network_starts=len(starts),entity_bytes=total,requests=checked,raw_inventory=raw,all_owned_children_ended=True,source_role='Work descriptive metadata and URL string DEVELOPMENT only',URL_destinations_followed=0,manuscript_body_OCR_vocabulary_or_image_requests=0,witness_identity=False,old_to_modern_mapping='UNVERIFIED',complete_rules=False,producer_imports=False,external_peer_review=False,URL_parser='Shared standard-library parser with separately implemented finite gates, not full RFC/DNS validation')
    with (R/'results/E797/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes']}))
if __name__=='__main__':main()
