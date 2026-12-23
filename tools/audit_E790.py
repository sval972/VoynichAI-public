"""Independent source-token/URI/conditional scheduling/retained metadata audit."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E790_reference import reference_token,expected_url,accepted_http,reference_stop,reference_fields,reference_query,inspect
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s)
def fixture_body(f):
    if f.get('source')=='oversize_spaces':return b' '*2097153
    if f.get('source')=='exact_cap_empty_list':return b'[]'+b' '*(2097152-2)
    return bytes.fromhex(f['body_hex'])
def main():
    b={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E790_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    q=read('results/E790/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['token_cases']:assert reference_token(f['rows'])==f['producer']==f['independent']
    assert q['URLs']==[expected_url(i,'plutei') for i in range(3)]
    for f in q['field_cases']:assert reference_fields(f['value'])==f['producer']==f['independent']
    for f in q['query_cases']:assert reference_query(f['value'])==f['producer']==f['independent']
    for f in q['http_cases']:assert accepted_http(f['receipt'],f['expected_url'])==f['expected']
    for f in q['stop_cases']:assert reference_stop(f['receipt'],bytes.fromhex(f['body_hex']))==f['expected']
    for f in q['body_cases']:assert inspect(f['index'],f['receipt'],fixture_body(f),f['expected_url'])==f['producer']==f['independent']
    old=read('results/E789/v1/qualification.json');assert old['status']=='PASS' and len(old['supervisor_cases'])==3
    for f in old['supervisor_cases']:assert f['result']['child_ended'] and f['result']['timeout']==f['expected_timeout']
    for f in q['driver_cases']:
        assert f['synthetic_child_completions'] and f['actual_network']==False and f['call_indices']==f['expected_calls']==read(f['call_log'])
        assert read(f['summary_path'])['stop_reason']==f['expected_stop']
    base='results/E790/v1/run';start=read(base+'/start.json');summary=read(base+'/summary.json');sel=read(base+'/source_selection.json')
    expected=reference_token(read('data/raw/external_methods/E789/00_entity.bin'));assert {k:v for k,v in sel.items() if k!='utc'}==expected and expected['ready'] and expected['row_index']==9 and expected['token']=='plutei'
    assert stamp(q['utc'])<stamp(read('data/metadata/E790_code_freeze.json')['utc'])<stamp(sel['utc'])<=stamp(start['utc'])
    assert summary['all_owned_children_ended'] and not summary['parent_deadline_exceeded'] and summary['seconds']<=480 and summary['item_body_image_or_vocabulary_requests']==summary['followup_outside_fixed_plan']==0 and not summary['native_or_protected_body']
    plans=summary['plans'];assert 1<=len(plans)<=3 and plans[0]==dict(index=0,kind='fields',url=expected_url(0,'plutei'))
    checked=[];total=0;starts=list((R/base).glob('*_network_start.json'));assert len(starts)<=3
    for i,p in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==p and p['url']==expected_url(i,'plutei')
        if i:assert p==dict(index=i,kind='query',logical_title=['Plut.30.29','Plut. 30.29'][i-1],url=expected_url(i,'plutei'))
        s=read(base+f'/{i:02d}_supervisor.json');launch=read(base+f'/{i:02d}_child_launch.json');assert s['child_ended'] and s['child_pid']==launch['child_pid'] and s['parent_pid']==launch['parent_pid']==start['parent_pid']
        if s['timeout'] or s['returncode']!=0:assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT';break
        n=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json');assert n['pid']==s['child_pid'] and n['parent_pid']==start['parent_pid'] and n['plan']==p and r['url']==p['url'] and r['index']==i and r['GET_attempts']==1 and r['method']=='GET' and r['redirects_followed']==0 and not r['credentials_or_cookies'] and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY'
        assert stamp(start['utc'])<=stamp(n['utc'])<=stamp(r['utc'])<=stamp(r['finished_utc'])<=stamp(s['utc'])
        if i:
            gate=read(base+'/query_gate.json');assert gate['title_field_ready'] and read(base+'/00_analysis.json')['title_field_ready'] and stamp(gate['utc'])<stamp(n['utc'])
            assert stamp(read(base+f'/{i-1:02d}_supervisor.json')['utc'])<stamp(n['utc'])
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E790/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256'];total+=len(body)
        stream=r.get('stream')
        if stream:assert stream['retained_bytes']==len(body) and stream['sha256']==r['sha256'] and sha(stream['error_graph_path'])==stream['error_graph_sha256'] and not stream['automatic_retry'] and not stream['unclassified_error_fragments_appended_to_entity'] and not stream['strict_wire_framing_validation_claimed']
        a=inspect(i,r,body,p['url']);assert a==read(base+f'/{i:02d}_analysis.json')
        stop=reference_stop(r,body)
        if stop:assert summary['stop_reason']==stop and len(starts)==i+1
        if i==0 and not stop:
            if a.get('title_field_ready'):assert len(plans)==3
            else:assert summary['stop_reason']=='FIELD_GATE_NOT_READY' and len(starts)==1
        checked.append(dict(index=i,HTTP_status=r.get('status'),bytes=len(body),content_type=r.get('content_type'),analysis=a))
    assert total<=6291456 and summary['completed']==[dict(index=x['index'],P1=x['analysis']['P1'],P2=x['analysis']['P2']) for x in checked]
    if summary['stop_reason'] is None:assert len(checked)==len(starts)==len(plans)==3
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E790_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E790_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    perm=read('data/metadata/E790_network_permission.json');assert perm['sandbox_permissions']=='require_escalated' and perm['trusted_tool_call_not_independent_cryptographic_or_human_proof']
    raw=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())) for p in sorted((R/'data/raw/external_methods/E790').rglob('*')) if p.is_file()]
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_FIELD_QUERY_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(b),actual_network_starts=len(starts),entity_bytes=total,requests=checked,raw_inventory=raw,producer_imports=False,external_peer_review=False,public_success_scoped_to_attempts_only=True,witness_identity=False,old_to_modern_locator_mapping='UNVERIFIED',old_process_and_retention_qualification_reused_by_hash=True,limits='Source/URI/schema/conditional-order/byte/process checks; literal locator fit not historical witness/author/date/rules or decipherment')
    with (R/'results/E790/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes']}))
if __name__=='__main__':main()
