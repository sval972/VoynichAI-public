from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E796_reference import structure
from tools.E796_fixture_data import cases
from tools.E781_reference import decode
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
bindings={}
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E796_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
q=read('results/E796/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
fixtures=list(cases());assert len(fixtures)==len(q['cases'])
for (name,v,ready),f in zip(fixtures,q['cases']):assert name==f['name'] and ready==f['expected_ready'] and structure(v)==f['expected']
q2=read('results/E796/v1/reader_qualification_v2.json');assert q2['status']=='PASS' and q2['actual_reader_main_test'] and q2['source_free'] and q2['empty_object_preserved']
plan=read(q2['plan_path']);index=read(q2['index_path']);prefix=R/q2['prefix']
text=''.join((prefix/c['path']).read_text() for c in plan['chunks'])
assert json.loads(text)==[dict(kind='page',**p) for p in index['pages']]+[dict(kind='node',**n) for n in index['nodes']] and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256']
body=(R/'data/raw/external_methods/E794/00_entity.bin').read_bytes();summary=read('results/E796/v1/run/summary.json');a=read('results/E796/v1/run/00_analysis.json')
assert len(body)==summary['source_bytes']==15377 and sha('data/raw/external_methods/E794/00_entity.bin')==summary['source_sha256'] and a==dict(P1='RETAINED_COMPLETE_JSON_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**structure(decode(body)))
assert summary['seconds']<30 and summary['network_requests']==summary['original_page_or_image_reads']==0 and summary['post_response_informed'] and not summary['old_E794_rerun']
assert read('results/E794/v1/independent_audit.json')['analysis']['P2']=='TREE_NOT_READY' and not read('results/E794/v1/index_reading/plan.json')['ready']
for tag in ['registration_v1','qualification_v1','reader_qualification_v2','freeze_v1','pipeline_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E796_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert datetime.fromisoformat(read('data/metadata/E796_code_freeze.json')['utc'])<datetime.fromisoformat(summary['utc'])
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),source_bytes=len(body),P2=a['P2'],P3=a['P3'],page_count=a.get('page_count'),node_count=a.get('node_count'),empty_object_node_labels=sum(r['empty_object_label'] for r in a.get('nodes',[])),network_requests=0,old_E794_unchanged=True,old_failure_not_repaired=True,post_response_informed=True,producer_imports=False,external_peer_review=False,witness_identity=False,target_range_established=False,complete_rules=False)
with (R/'results/E796/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out))
