from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E780_form_reference_v2 import reference_analyze
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
b={}
for name in ['E780_preregistration.json','E780_phaseA_amendment_v2.json','E780_form_code_freeze_v2.json']:
    for p,h in read('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;b[p]=h
q=read('results/E780/v1/form_qualification_v2.json');assert q['status']=='PASS' and len(q['fixtures'])==13
for f in q['fixtures']:assert reference_analyze(bytes.fromhex(f['body_hex']))==f['producer']==f['independent']
sup=read('logs/E780_form_network_supervisor_v2.json');summary=read('results/E780/v1/form_source_v2/summary.json');assert sup['child_ended'] and summary['all_children_ended']
ready=False;retained=0;http=None;forms=[]
if not sup['timeout'] and sup['returncode']==0:
    r=read('results/E780/v1/form_source_v2/entity_receipt.json');start=read('results/E780/v1/form_source_v2/network_start.json');g=read('logs/storage_resume_2026_10_03/E780_form_pipeline_v2_guard.json')
    assert start['parent_pid']==g['worker_pid']==sup['parent_pid'] and r['GET_attempts']==1 and r['actual_API_queries']==0 and r['url']=='https://archive.org/advancedsearch.php'
    body=b'';http=r.get('status')
    if r['body_path']:
        body=(R/r['body_path']).read_bytes();retained=len(body);assert retained==r['bytes']<=4194304 and sha(r['body_path'])==r['sha256']
        if r['stream']:
            v=r['stream'];assert v['retained_bytes']==retained and v['sha256']==r['sha256'] and sha(v['error_graph_path'])==v['error_graph_sha256'] and not v['automatic_retry'] and not v['unclassified_error_fragments_appended_to_entity']
    v=r.get('stream') or {};complete=bool(http==200 and r.get('resolved_url')==r['url'] and r.get('content_type')=='text/html' and r.get('content_encoding','identity').lower() in ('','identity') and r['error'] is None and v.get('complete') and v.get('eof_seen') and v.get('termination')=='eof' and v.get('exception') is None and v.get('declared_length_matches') is not False)
    if complete:
        expected=reference_analyze(body);actual=read('results/E780/v1/form_source_v2/inventory.json');assert all(actual[k]==value for k,value in expected.items()) and actual['source_sha256']==r['sha256'] and actual['inert_only'] and actual['scripts_assets_links_executed']==0
        ready=bool(expected['ready_form_indices']);forms=expected.get('form_decisions',[])
    else:assert not (R/'results/E780/v1/form_source_v2/inventory.json').exists()
assert summary['phaseA_form_ready']==ready and summary['actual_API_queries']==0 and not summary['phaseB_executed']
permission=read('data/metadata/E780_form_network_permission_v2.json');assert permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof']
for tag in ['E780_phaseA_amendment_register_v2','E780_form_qualification_v2','E780_form_freeze_v2','E780_form_pipeline_v2']:
    g=read(f'logs/storage_resume_2026_10_03/{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_DOC_SOURCE_FORM_RECORD_ONLY',phaseA_form_ready=ready,phaseB_executed=False,checked_bindings=len(b),retained_bytes=retained,HTTP_status=http,form_decisions=forms,preparation_GETs=1,actual_API_queries=0,producer_imports=False,external_peer_review=False,limits='Byte/HTTP/form-control/source-offset/registered-parameter checks using sharedstdlibHTMLParser, not live catalogue behavior or historical source identity')
with (R/'results/E780/v1/form_source_audit_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps({k:out[k] for k in ['status','phaseA_form_ready','checked_bindings','retained_bytes','HTTP_status','actual_API_queries']}))
