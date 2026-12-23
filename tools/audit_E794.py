from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E794_reference import select,url,structure,inspect,accepted_http,reference_stop
from tools.E794_fixture_data import tree_cases
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E794_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/E794/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['source_cases']:assert select(f['query'],f['collections'],f['metadata'])==f['expected']
    for f in q['URI_cases']:
        try:u=url(f['token'],f['pointer'])
        except ValueError:u=None
        assert u==f['expected']
    generated=list(tree_cases());assert len(generated)==len(q['tree_cases'])
    for (name,v,ready),f in zip(generated,q['tree_cases']):assert name==f['name'] and ready==f['expected_ready'] and structure(v)==f['expected']
    expected_URL=url('plutei',607275)
    for f in q['HTTP_cases']:assert accepted_http(f['receipt'],expected_URL)==f['expected']
    for f in q['body_cases']:
        b=b' '*4194305 if f['oversize_spaces'] else bytes.fromhex(f['body_hex'])
        assert inspect(q['HTTP_fixture'],b,expected_URL)==f['expected']
    for f in q['driver_cases']:assert f['actual_calls']==f['expected_calls'] and not f['network'] and read(f['summary_path'])['stop_reason']==f['expected_stop']
    base='results/E794/v1/run';s=read(base+'/source_selection.json');start=read(base+'/start.json');summary=read(base+'/summary.json')
    expected=select(read('data/raw/external_methods/E791/00_entity.bin'),read('data/raw/external_methods/E789/00_entity.bin'),read('data/raw/external_methods/E792/00_entity.bin'))
    assert {k:v for k,v in s.items() if k!='utc'}==expected and expected['ready'] and expected['pointer']==607275 and expected['pointer_type']=='int' and expected['query_record_index']==0 and expected['collection_row_index']==9 and expected['parent_find']=='607276.cpd'
    assert stamp(q['utc'])<stamp(read('data/metadata/E794_code_freeze.json')['utc'])<stamp(s['utc'])<=stamp(start['utc'])
    plan=read(base+'/00_plan.json');assert plan==dict(index=0,kind='compound_structure_metadata',url=expected_URL)
    sup=read(base+'/00_supervisor.json');launch=read(base+'/00_child_launch.json');assert sup['child_ended'] and sup['child_pid']==launch['child_pid'] and sup['parent_pid']==launch['parent_pid']==start['parent_pid']
    assert summary['all_owned_children_ended'] and summary['seconds']<=180 and not summary['parent_deadline_exceeded'] and summary['max_GETs']==1 and summary['followup_requests']==summary['manuscript_body_OCR_vocabulary_or_image_requests']==0 and not summary['native_or_protected_body']
    starts=list((R/base).glob('*_network_start.json'));assert len(starts)<=1
    body=b'';r=None;analysis=None
    if sup['timeout'] or sup['returncode']!=0:assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT'
    else:
        assert len(starts)==1;n=read(base+'/00_network_start.json');r=read(base+'/00_receipt.json')
        assert n['pid']==sup['child_pid'] and n['parent_pid']==start['parent_pid'] and n['plan']==plan and r['index']==0 and r['url']==expected_URL and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and not r['credentials_or_cookies'] and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY'
        assert stamp(start['utc'])<=stamp(n['utc'])<=stamp(r['utc'])<=stamp(r['finished_utc'])<=stamp(sup['utc'])
        if r['body_path']:
            assert r['body_path']=='data/raw/external_methods/E794/00_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=4194304 and sha(r['body_path'])==r['sha256']
        st=r.get('stream')
        if st:assert st['retained_bytes']==len(body) and st['sha256']==r['sha256'] and sha(st['error_graph_path'])==st['error_graph_sha256'] and not st['automatic_retry'] and not st['unclassified_error_fragments_appended_to_entity'] and not st['strict_wire_framing_validation_claimed']
        analysis=inspect(r,body,expected_URL);assert analysis==read(base+'/00_analysis.json')==summary['analysis']
        assert summary['stop_reason']==(reference_stop(r,body) or 'ONE_STRUCTURE_REQUEST_COMPLETED_NO_FOLLOWUP')
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E794_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E794_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    assert read('data/metadata/E794_network_permission.json')['sandbox_permissions']=='require_escalated'
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_STRUCTURE_RECORDS',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),actual_network_starts=len(starts),entity_bytes=len(body),HTTP_status=r.get('status') if r else None,analysis=analysis,all_owned_children_ended=True,source_role='Compound structure catalogue DEVELOPMENT only',signature_was_explicit_hypothesis=True,manuscript_body_OCR_vocabulary_or_image_requests=0,witness_identity=False,old_to_modern_mapping='UNVERIFIED',complete_rules=False,producer_imports=False,external_peer_review=False)
    with (R/'results/E794/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes','HTTP_status']}))
if __name__=='__main__':main()
