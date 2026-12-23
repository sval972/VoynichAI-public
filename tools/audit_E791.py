"""Independent actual-source provenance/selection/URI/shelfmark audit."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E791_reference import select,url,records,inspect,reference_stop
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
stamp=lambda s:datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E791_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    q=read('results/E791/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
    for f in q['source_cases']:assert select(f['collections'],f['fields'])==f['expected']
    assert q['URLs']==[url(i,'plutei') for i in (0,1)]
    for i,t in q['invalid_URI_controls']:
        try:url(i,t)
        except ValueError:pass
        else:raise AssertionError('URI')
    for f in q['query_cases']:assert records(f['value'])==f['expected']
    for f in q['body_cases']:
        b=b' '*2097153 if f['oversize_spaces'] else bytes.fromhex(f['body_hex'])
        assert inspect(q['HTTP_fixture'],b,q['URLs'][0])==f['expected']
    for d in q['driver_cases']:
        assert d['network']==False and d['actual_calls']==d['expected_calls'] and read(d['summary_path'])['stop_reason']==d['expected_stop']
    base='results/E791/v1/run';start=read(base+'/start.json');summary=read(base+'/summary.json');s=read(base+'/source_selection.json')
    expected=select(read('data/raw/external_methods/E789/00_entity.bin'),read('data/raw/external_methods/E790/00_entity.bin'))
    assert {k:v for k,v in s.items() if k!='utc'}==expected and expected['ready'] and expected['token']=='plutei' and expected['collection_row_index']==9 and expected['field_row_index']==12
    assert stamp(q['utc'])<stamp(read('data/metadata/E791_code_freeze.json')['utc'])<stamp(s['utc'])<=stamp(start['utc'])
    plans=[dict(index=i,kind='query',logical_term=t,url=url(i,'plutei')) for i,t in enumerate(['Plut.30.29','Plut. 30.29'])];assert summary['plans']==plans
    assert summary['all_owned_children_ended'] and not summary['parent_deadline_exceeded'] and summary['seconds']<=300 and summary['item_body_image_or_vocabulary_requests']==summary['followup_outside_fixed_plan']==0 and not summary['native_or_protected_body']
    checked=[];total=0;starts=list((R/base).glob('*_network_start.json'))
    for i,p in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==p
        sup=read(base+f'/{i:02d}_supervisor.json');launch=read(base+f'/{i:02d}_child_launch.json');assert sup['child_ended'] and sup['child_pid']==launch['child_pid'] and sup['parent_pid']==launch['parent_pid']==start['parent_pid']
        if sup['timeout'] or sup['returncode']!=0:assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT';break
        n=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json')
        assert n['pid']==sup['child_pid'] and n['parent_pid']==start['parent_pid'] and n['plan']==p and r['index']==i and r['url']==p['url'] and r['GET_attempts']==1 and r['method']=='GET' and r['redirects_followed']==0 and not r['credentials_or_cookies'] and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY'
        assert stamp(start['utc'])<=stamp(n['utc'])<=stamp(r['utc'])<=stamp(r['finished_utc'])<=stamp(sup['utc'])
        if i:assert stamp(read(base+f'/{i-1:02d}_supervisor.json')['utc'])<stamp(n['utc'])
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E791/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=2097152 and sha(r['body_path'])==r['sha256'];total+=len(body)
        stream=r.get('stream')
        if stream:assert stream['retained_bytes']==len(body) and stream['sha256']==r['sha256'] and sha(stream['error_graph_path'])==stream['error_graph_sha256'] and not stream['automatic_retry'] and not stream['unclassified_error_fragments_appended_to_entity'] and not stream['strict_wire_framing_validation_claimed']
        a=inspect(r,body,p['url']);assert a==read(base+f'/{i:02d}_analysis.json');stop=reference_stop(r,body)
        if stop:assert summary['stop_reason']==stop and len(starts)==i+1
        checked.append(dict(index=i,status=r.get('status'),bytes=len(body),analysis=a))
    assert total<=4194304 and summary['completed']==[dict(index=d['index'],P1=d['analysis']['P1'],P2=d['analysis']['P2']) for d in checked]
    if summary['stop_reason'] is None:assert len(checked)==len(starts)==2
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E791_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E791_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    assert read('data/metadata/E791_network_permission.json')['sandbox_permissions']=='require_escalated'
    lead=any(r['locator_lead'] for d in checked for r in d['analysis'].get('records',[]))
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_FINAL_SHELFMARK_LOOKUP',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),actual_network_starts=len(starts),entity_bytes=total,requests=checked,qualified_lead=lead,fixed_locator_lookup_family_closed=not lead,closure_does_not_prove_absence=True,old_to_modern_mapping='UNVERIFIED',witness_identity=False,all_owned_children_ended=True,producer_imports=False,external_peer_review=False,source_role='Descriptive catalogue DEVELOPMENT only')
    with (R/'results/E791/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes','qualified_lead','fixed_locator_lookup_family_closed']}))
if __name__=='__main__':main()
