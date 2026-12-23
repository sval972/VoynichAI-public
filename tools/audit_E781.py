"""Pre-data frozen checker: no producer, runner or report-writer imports."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E781_reference import inspect_catalogue,inspect_metadata,admitted_http,expected_query
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E781_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    freeze=read('data/metadata/E781_code_freeze.json');q=read('results/E781/v1/qualification.json')
    assert q['status']=='PASS' and q['no_network'] and len(q['fixtures'])==36 and len(q['http_fixtures'])==9 and q['url_exact']==expected_query()
    for fixture in q['fixtures']:
        raw=bytes.fromhex(fixture['body_hex']);actual=inspect_catalogue(raw) if fixture['kind']=='catalogue' else inspect_metadata(raw,fixture['identifier'])
        assert actual==fixture['producer']==fixture['independent']
        assert all(actual[k]==v for k,v in fixture['expected'].items())
    for fixture in q['http_fixtures']:assert admitted_http(fixture['receipt'])==fixture['expected']
    base='results/E781/v1/run';summary=read(base+'/summary.json');start=read(base+'/start.json')
    assert stamp(q['utc'])<stamp(freeze['utc'])<stamp(start['utc']) and summary['all_children_ended']
    assert summary['PDF_downloads']==summary['image_views']==0 and not summary['native_or_protected_body']
    plans=summary['planned'];assert 1<=len(plans)<=4 and plans[0]==dict(index=0,kind='catalogue',url=expected_query())
    checked=[];selected=[];byte_total=0;starts=sorted((R/base).glob('*_network_start.json'));assert len(starts)<=4
    for i,plan in enumerate(plans):
        if not (R/base/f'{i:02d}_plan.json').exists():break
        assert read(base+f'/{i:02d}_plan.json')==plan and plan['index']==i
        if i:
            assert plan==dict(index=i,kind='metadata',identifier=selected[i-1],url='https://archive.org/metadata/'+selected[i-1])
            assert stamp(read(base+'/selection.json')['utc'])<stamp(read(base+f'/{i:02d}_network_start.json')['utc'])
        sup=read(base+f'/{i:02d}_supervisor.json');assert sup['child_ended'] and sup['parent_pid']==start['parent_pid']
        receipt_path=R/base/f'{i:02d}_receipt.json'
        if sup['timeout'] or sup.get('returncode')!=0:
            assert summary['stop_reason']=='CHILD_FAILED_OR_TIMEOUT' and i==summary['request_stages_attempted']-1
            checked.append(dict(index=i,admitted=False,reason='CHILD_FAILED_OR_TIMEOUT'));break
        ns=read(base+f'/{i:02d}_network_start.json');r=read(base+f'/{i:02d}_receipt.json')
        assert ns['plan']==plan and ns['parent_pid']==start['parent_pid'] and stamp(freeze['utc'])<stamp(ns['utc'])
        assert r['url']==plan['url'] and r['index']==i and r['GET_attempts']==1
        body=b''
        if r['body_path']:
            assert r['body_path']==f'data/raw/external_methods/E781/{i:02d}_entity.bin'
            body=(R/r['body_path']).read_bytes();assert sha(r['body_path'])==r['sha256'] and len(body)==r['bytes']<=4194304
            byte_total+=len(body)
        s=r.get('stream')
        if s:
            assert s['retained_bytes']==len(body) and s['sha256']==r['sha256'] and sha(s['error_graph_path'])==s['error_graph_sha256']
            assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity'] and not s['strict_wire_framing_validation_claimed']
        expected=(inspect_catalogue(body) if i==0 else inspect_metadata(body,selected[i-1])) if admitted_http(r) else dict(admitted=False,reason='HTTP_OR_TRANSFER_NOT_READY')
        assert expected==read(base+f'/{i:02d}_analysis.json')
        if i==0 and expected['admitted']:
            selected=expected['selected'];selection=read(base+'/selection.json');assert selection['selected']==selected and selection['frozen_before_item_GETs'] and selection['plans']==plans[1:]
        if r.get('status') in [401,403,429] or r.get('content_type')=='text/html':assert summary['stop_reason']=='SHARED_ACCESS_OR_NONJSON_HTML_STOP' and len(starts)==i+1
        checked.append(dict(index=i,identifier=plan.get('identifier'),HTTP_status=r.get('status'),bytes=len(body),admitted=expected['admitted'],reason=expected['reason']))
    assert byte_total<=16777216
    raw_inventory=[]
    for p in sorted((R/'data/raw/external_methods/E781').rglob('*')):
        if p.is_file():raw_inventory.append(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())))
    for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E781_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E781_pipeline_v1_guard.json')['worker_pid']==start['parent_pid']
    perm=read('data/metadata/E781_network_permission.json');assert perm['sandbox_permissions']=='require_escalated' and perm['trusted_tool_call_not_independent_cryptographic_or_human_proof']
    result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_RECORD_AND_FROZEN_GATES',checked_bindings=len(bindings),json_fixtures=36,http_fixtures=9,actual_network_starts=len(starts),retained_entity_bytes=byte_total,selected=selected,checked_requests=checked,raw_inventory=raw_inventory,source_role='Separate development catalogue/item metadata only',producer_imports=False,external_peer_review=False,strict_wire_validation_claimed=False,limits='Actual frozen gate reconstruction, source bytes, order and budgets; not adequate definitions, physical collation or independent historical scholarship')
    with (R/'results/E781/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ['status','checked_bindings','actual_network_starts','retained_entity_bytes','selected']}))
if __name__=='__main__':main()
