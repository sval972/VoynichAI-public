from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E781_reference import admitted_http
from tools.E787_reference import inspect_catalogue,inspect_metadata
from tools.E787_reference import expected_query,select_records,identity_evidence
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
def main():
    b={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E787_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    freeze=read('data/metadata/E787_code_freeze.json');q=read('results/E787/v1/qualification.json')
    assert q['status']=='PASS' and q['no_network'] and len(q['target_cases'])>=25 and len(q['selection_cases'])>=5
    for c in q['target_cases']:assert identity_evidence(c['record'])[0]==c['expected'] and identity_evidence(c['record'])==tuple(c['producer'])
    for c in q['selection_cases']:assert select_records(c['slots'])==c['producer']==c['independent'] and c['producer']['selected']==c['expected']
    from tools.E787_reference import lead
    for value,expected in q['title_cases']:assert lead(value)==expected
    for c in q['json_cases']:assert inspect_metadata(bytes.fromhex(c['body_hex']),'a')==c['producer']==c['independent']
    assert q['query_urls']==[expected_query(i) for i in range(3)]
    sq=read('results/E787/v1/supervisor_qualification.json');assert sq['status']=='PASS' and sq['no_network'] and len(sq['cases'])==5
    from tools.E781_reference import inspect_catalogue as old_catalogue,inspect_metadata as old_metadata
    old=read('results/E781/v1/qualification.json');assert old['status']=='PASS' and len(old['fixtures'])==36 and len(old['http_fixtures'])==9
    for f in old['fixtures']:
        body=bytes.fromhex(f['body_hex']);r=old_catalogue(body) if f['kind']=='catalogue' else old_metadata(body,f['identifier']);assert r==f['producer']==f['independent']
    for f in old['http_fixtures']:assert admitted_http(f['receipt'])==f['expected']
    base='results/E787/v1/run';summary=read(base+'/summary.json');start=read(base+'/start.json')
    assert stamp(q['utc'])<stamp(freeze['utc'])<stamp(start['utc']) and summary['all_children_ended'] and summary['PDF_downloads']==summary['image_views']==0 and not summary['native_or_protected_body']
    plans=summary['planned'];assert 3<=len(plans)<=6 and plans[:3]==[dict(index=i,kind='catalogue',url=expected_query(i)) for i in range(3)]
    slots=[dict(admitted=False,reason='NOT_EXECUTED') for _ in range(3)];checked=[];total=0;selected=[]
    starts=sorted((R/base).glob('*_network_start.json'));assert len(starts)<=6
    for i,plan in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==plan and plan['index']==i
        if i>=3:
            assert plan==dict(index=i,kind='metadata',identifier=selected[i-3],url='https://archive.org/metadata/'+selected[i-3])
        sup=read(base+f'/{i:02d}_supervisor.json');assert sup['child_ended'] and sup['parent_pid']==start['parent_pid']
        if sup['timeout'] or sup.get('returncode')!=0:
            assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT';checked.append(dict(index=i,admitted=False,reason='CHILD_FAILED_OR_TIMEOUT'));break
        ns=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json')
        assert ns['plan']==plan and ns['parent_pid']==start['parent_pid'] and stamp(freeze['utc'])<stamp(ns['utc'])
        if i>=3:assert stamp(read(base+'/selection.json')['utc'])<stamp(ns['utc'])
        assert r['url']==plan['url'] and r['index']==i and r['GET_attempts']==1
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E787/{i:02d}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes']<=4194304 and sha(r['body_path'])==r['sha256'];total+=len(body)
        s=r.get('stream')
        if s:assert s['retained_bytes']==len(body) and s['sha256']==r['sha256'] and sha(s['error_graph_path'])==s['error_graph_sha256'] and not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity'] and not s['strict_wire_framing_validation_claimed']
        expected=(inspect_catalogue(body) if i<3 else inspect_metadata(body,selected[i-3])) if admitted_http(r) else dict(admitted=False,reason='HTTP_OR_TRANSFER_NOT_READY')
        assert expected==read(base+f'/{i:02d}_analysis.json')
        if i<3:slots[i]=expected
        prefix=body.lstrip().lower()
        shared=r.get('status') in [401,403,429] or r.get('content_type') in ('text/html','application/xhtml+xml') or prefix.startswith(b'<html') or prefix.startswith(b'<!doctype html')
        if shared:assert summary['stop_reason']=='SHARED_ACCESS_OR_NONJSON_HTML_STOP' and len(starts)==i+1
        if i==2 and not shared:
            selection=read(base+'/selection.json');selection_without_stamp={k:v for k,v in selection.items() if k!='utc'};assert select_records(slots)==selection_without_stamp
            selected=selection['selected'];assert len(plans)==3+len(selected)
        checked.append(dict(index=i,kind=plan['kind'],identifier=plan.get('identifier'),status=r.get('status'),bytes=len(body),admitted=expected['admitted'],reason=expected['reason'],numFound=expected.get('numFound'),container_checks=expected.get('checks')))
    assert total<=25165824
    assert len(starts)==len(checked)
    actual=[dict(index=x['index'],admitted=x['admitted'],reason=x['reason']) for x in checked]
    assert actual==summary['completed']
    for earlier,later in zip(checked,checked[1:]):
        assert stamp(read(base+f"/{earlier['index']:02d}_supervisor.json")['utc'])<=stamp(read(base+f"/{later['index']:02d}_network_start.json")['utc'])
    if summary['stop_reason'] is None:assert len(checked)==len(plans)
    for tag in ['registration_v1','qualification_v1','supervisor_qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E787_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E787_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    permission=read('data/metadata/E787_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof']
    raw=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())) for p in sorted((R/'data/raw/external_methods/E787').rglob('*')) if p.is_file()]
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_RECORD_AND_FROZEN_GATES',checked_bindings=len(b),actual_network_starts=len(starts),entity_bytes=total,selected=selected,requests=checked,raw_inventory=raw,same_agent_separate_implementation=True,producer_imports=False,external_peer_review=False,strict_wire_validation_claimed=False,limits='Byte/order/selection/gate checks, not full historical source certification or adequate definitions')
    with (R/'results/E787/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','actual_network_starts','entity_bytes','selected']}))
if __name__=='__main__':main()
