from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E779_html_reference import reference_entity,reference_inspect
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
b={}
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E779_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E779_preregistration.json');q=read('results/E779/v1/qualification.json');assert q['status']=='PASS'
for f in q['entity_fixtures']:
    body=bytes.fromhex(f['body_hex']) if f['body_hex'] is not None else b'<html>'+b' '*(8388608)
    assert len(body)==f['body_bytes'] and reference_entity(f['record'],body)==f['expected']
for f in q['HTML_fixtures']:assert reference_inspect(bytes.fromhex(f['body_hex']),f['charset'])==f['independent']==f['producer']
source=read(reg['lead']['source'])['result'];a=reg['lead'];assert source[a['start']:a['end']]==reg['exact_HTML_URL']
g=read('logs/storage_resume_2026_10_03/E779_pipeline_v1_guard.json');stages=[json.loads(s) for s in (R/'results/E779/v1/admission/stages.jsonl').read_text().splitlines()]
assert stages[0]['stage']=='parent_started' and stages[-1]['stage']=='pipeline_finished' and stages[0]['pid']==g['worker_pid']
times=[stamp(g['started_utc'])]+[stamp(s['utc']) for s in stages]+[stamp(g['finished_utc'])];assert times==sorted(times)
assert stamp(q['utc'])<stamp(read('data/metadata/E779_code_freeze.json')['utc'])<stamp(stages[0]['utc'])
permission=read('data/metadata/E779_network_permission_receipt.json');assert permission['sandbox_permissions']=='require_escalated' and permission['operation']=='E779_pipeline_v1' and permission['trusted_tool_call_record_not_independent_cryptographic_or_human_proof']
sup=read('logs/E779_network_supervisor.json');summary=read('results/E779/v1/admission/summary.json');assert sup['child_ended'] and summary['all_children_ended']
ready=False;pointers=0;retained=0;status=None
if not sup['timeout'] and sup['returncode']==0:
    start=read('results/E779/v1/admission/network_start.json');r=read('results/E779/v1/admission/entity_receipt.json');entity=read('results/E779/v1/admission/entity_audit.json')
    assert start['parent_pid']==g['worker_pid'] and start['planned_GETs']==1 and start['default_verified_TLS'] and r['GETs']==1 and r['redirects_followed']==0
    assert r['url']==reg['exact_HTML_URL'] and r['request_headers']=={'User-Agent':'VoynichAI bounded source research','Accept':'text/html','Accept-Encoding':'identity'}
    assert stamp(start['utc'])<=stamp(r['finished_utc'])<stamp(sup['utc'])<stamp(entity['utc']);body=b'';status=r.get('status')
    if r['body_path']:
        body=(R/r['body_path']).read_bytes();retained=len(body);assert retained==r['bytes']<=8388608 and sha(r['body_path'])==r['sha256']
        if r['stream']:
            s=r['stream'];assert s['retained_bytes']==retained and s['sha256']==r['sha256'] and sha(s['error_graph_path'])==s['error_graph_sha256']
    ready=reference_entity(r,body);assert ready==entity['HTML_entity_ready']
    if ready:
        m=read('results/E779/v1/admission/metadata_inventory.json');expected=reference_inspect(body,r.get('charset') or 'utf-8')
        assert all(m[k]==v for k,v in expected.items()) and m['source_sha256']==r['sha256'] and m['inert_parse_only'] and m['URLs_followed']==m['scripts_executed']==0
        assert stamp(entity['utc'])<stamp(m['utc']);pointers=len(m['pointers'])
    else:assert not (R/'results/E779/v1/admission/metadata_inventory.json').exists()
else:
    p=R/'data/raw/external_methods/E779/entity.bin';retained=p.stat().st_size if p.exists() else 0
    assert not (R/'results/E779/v1/admission/metadata_inventory.json').exists()
assert (summary['P1']=='PASS_COMPLETE_HTML_ENTITY_ONLY')==ready and (summary['P2']=='PASS_SOURCE_BOUND_LITERAL_POINTER_ONLY')==bool(pointers) and summary['pointer_count']==pointers
assert summary['ordinary_GET_attempts']==1 and summary['redirects_retries']==summary['PDF_downloads']==summary['managed_actions']==summary['image_views']==0 and not summary['scripts_links_executed']
for tag in ['E779_registration_v1','E779_qualification_v3','E779_code_freeze_v1','E779_pipeline_v1','E779_prequalification_preserve_v1','E779_prequalification_preserve_v2']:
    guard=read(f'logs/storage_resume_2026_10_03/{tag}_guard.json');assert guard['worker_returncode']==0 and not guard['storage_events'] and not guard['stop_reason']
for version in [1,2]:
    failed=read(f'logs/storage_resume_2026_10_03/E779_qualification_v{version}_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
    preserved=read(f'results/E779/prequalification_v{version}/preservation.json');assert preserved['source_GETs']==0 and not preserved['original_qualification_completed']
    for p,h in preserved['bindings'].items():assert sha(p)==h,p
x=dict(utc=datetime.now(timezone.utc).isoformat(),documentary_development=True,ordinary_GET_attempts=1,HTTP_status=status,retained_bytes=retained,admitted_HTML=ready,metadata_parsed=ready,link_pointers=pointers,PDF_downloads=0,image_views=0,rule_argument_evaluation=0,new_native_images=0,protected_body_reads=0,scripts_links_executed=False,pristine_claim=False,no_retry_or_TLSpolicy_change=True)
with (R/'data/metadata/E779_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_CORRECTNESS_AND_PROVENANCE',P1=summary['P1'],P2=summary['P2'],checked_bindings=len(b),entity_fixture_cases=len(q['entity_fixtures']),HTML_fixture_cases=len(q['HTML_fixtures']),HTTP_status=status,retained_bytes=retained,pointer_count=pointers,source_URL_exact=True,producer_imports=False,external_peer_review=False,scope_closed=True,shared_assumptions='Qualified HTTP retention, stdlibHTMLParser and UTF8 decode, same-agent roles; not independent human reading/general web classification or original article certification')
with (R/'results/E779/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
