"""Frozen independent source/entity/first-anchor checker; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.E768_independent_policy import inspect_independent
from tools.E768_independent_entity_policy import entity_ready
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
bindings={}
for name in ['E768_preregistration.json','E768_code_freeze.json']:
    for p,h in read('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;bindings[p]=h
reg=read('data/metadata/E768_preregistration.json')
assert read(reg['source'])['args']['open'][0]['ref_id']==reg['exact_metadata_URL']
out=root/'results/E768/v1/admission';trace=[json.loads(s) for s in (out/'stage_trace.jsonl').read_text().splitlines()]
g=read('logs/storage_resume_2026_10_03/E768_pipeline_v1_guard.json')
assert trace[0]['stage']=='guarded_parent_started' and trace[-1]['stage']=='pipeline_finished' and trace[0]['pid']==g['worker_pid']
times=[stamp(g['started_utc'])]+[stamp(s['utc']) for s in trace]+[stamp(g['finished_utc'])];assert times==sorted(times)
for tag in ['E768_registration_v1','E768_controls_prepare_v1','E768_controls_prepare_v2','E768_policy_qualification_v2','E768_transport_qualification_v1','E768_code_freeze_v1','E768_pipeline_v1']:
    guard=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert guard['worker_returncode']==0 and not guard['storage_events'] and not guard['stop_reason']
failed=read('logs/storage_resume_2026_10_03/E768_policy_qualification_v1_guard.json')
assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
assert "'int' object is not callable" in (root/'logs/storage_resume_2026_10_03/E768_policy_qualification_v1.log').read_text()
assert read('results/E768/v1/policy_qualification_v2.json')['source_free_cases']==25
assert read('results/E768/v1/transport_qualification.json')['source_free_cases']==15
assert stamp(read('results/E768/v1/policy_qualification_v2.json')['utc'])<stamp(read('data/metadata/E768_code_freeze.json')['utc'])<stamp(trace[0]['utc'])
start=read('results/E768/v1/admission/network_start.json');sup=read('logs/E768_network_supervisor.json')
assert start['parent_pid']==g['worker_pid'] and sup['child_ended'] and start['GETs_planned']==1
transport=identity=pointer=False;status=None;retained=0;selected=None
if not sup['timeout'] and sup['returncode']==0:
    r=read('results/E768/v1/admission/entity_receipt.json');a=read('results/E768/v1/admission/entity_audit.json')
    assert r['url']==reg['exact_metadata_URL'] and r['GETs']==1
    assert stamp(start['utc'])<=stamp(r['finished_utc'])<stamp(sup['utc'])<stamp(a['utc'])
    status=r.get('status')
    if r['body_path']:
        body=(root/r['body_path']).read_bytes();retained=len(body)
        assert retained==r['bytes']<=8388608 and sha(r['body_path'])==r['sha256']
        t=r['stream']
        if t:
            assert t['retained_bytes']==retained and t['sha256']==r['sha256'] and sha(t['error_graph_path'])==t['error_graph_sha256']
            assert not t['automatic_retry'] and not t['unclassified_error_fragments_appended_to_entity']
            if t['complete'] and t['expected_length'] is not None:assert retained==t['expected_length']
    transport=entity_ready(r);assert transport==a['HTML_transport_ready']
    if transport:
        m=read('results/E768/v1/admission/metadata_inventory.json');ind=inspect_independent(body,r['url'])
        assert stamp(a['utc'])<stamp(next(s['utc'] for s in trace if s['stage']=='strict_UTF8_static_parse_started'))<stamp(m['utc'])
        assert m['source_sha256']==r['sha256'] and ind['identity_ready']==m['identity_ready'] and ind['pointer_ready']==m['pointer_ready']
        identity=ind['identity_ready'];pointer=ind['pointer_ready'];selected=m['selected']
        if pointer:
            text=body.decode('utf-8');assert selected['href']==ind['href'] and selected['resolved_url']==ind['resolved']
            assert [selected['start'],selected['end']]==ind['span']
            assert text[slice(*selected['href_span'])]==selected['raw_href']
            assert body[selected['start_byte']:selected['end_byte']]==text[selected['start']:selected['end']].encode('utf-8')
            assert text[selected['start']:].startswith(selected['raw_start_tag'])
    else:assert not (out/'metadata_inventory.json').exists()
else:
    path=root/'data/raw/external_methods/E768/entity.bin';retained=path.stat().st_size if path.exists() else 0
    assert not (out/'metadata_inventory.json').exists()
summary=read('results/E768/v1/admission/summary.json')
assert (summary['P1']=='PASS_COMPLETE_IDENTITY_METADATA_ONLY')==bool(transport and identity)
assert (summary['P2']=='PASS_SOURCE_PROVIDED_DIGITIZATION_POINTER_ONLY')==pointer
assert summary['ordinary_GET_attempts']==1 and summary['target_pointer_requests']==summary['views']==summary['managed_actions']==0
assert summary['all_launched_children_ended'] and summary['target_kind_bytes_dimensions_coverage_unknown']
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_CORRECTNESS_AND_PROVENANCE',
    P1=summary['P1'],P2=summary['P2'],checked_bindings=len(bindings),HTTP_status=status,retained_bytes=retained,
    source_free_policy_cases=25,source_free_transport_cases=15,failed_pre_request_helper_version_preserved=True,
    ordinary_GET_attempts=1,target_pointer_requests=0,views=0,producer_imports=False,scope_closed=True,
    no_native_or_protected_body=True,limits='Shared HTMLParser/urlsplit/runtime assumptions; static link text not CSS-rendered truth; no target bytes or historical/physical reading certification')
with (root/'results/E768/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
