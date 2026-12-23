from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E795_reference import diagnose
from tools.E795_fixture_data import cases
from tools.E781_reference import decode
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
bindings={}
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E795_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
q=read('results/E795/v1/qualification.json');assert q['status']=='PASS' and q['no_network']
fixtures=list(cases());assert len(fixtures)==len(q['cases'])
for (label,v),f in zip(fixtures,q['cases']):assert label==f['name'] and diagnose(v)==f['expected'] and 'SECRET_SCALAR_VALUE_SENTINEL' not in json.dumps(f['expected'])
body=(R/'data/raw/external_methods/E794/00_entity.bin').read_bytes();a=read('results/E795/v1/diagnostic.json');assert a['source_bytes']==len(body)==15377 and a['source_sha256']==sha('data/raw/external_methods/E794/00_entity.bin') and a['diagnostic']==diagnose(decode(body)) and a['network_requests']==0 and not a['manuscript_or_page_label_values'] and not a['old_E794_rerun']
assert read('results/E794/v1/independent_audit.json')['analysis']['P2']=='TREE_NOT_READY' and not read('results/E794/v1/index_reading/plan.json')['ready']
for tag in ['registration_v1','qualification_v1','freeze_v1','pipeline_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E795_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert datetime.fromisoformat(read('data/metadata/E795_code_freeze.json')['utc'])<datetime.fromisoformat(a['utc'])
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_POST_RESPONSE_SHAPE_DIAGNOSTIC',P0='PASS_SCOPED_PROVENANCE',checked_bindings=len(bindings),source_bytes=len(body),preview_rows=a['diagnostic']['preview_rows'],no_scalar_values=True,network_requests=0,old_E794_unchanged=True,old_failure_not_repaired=True,entire_hierarchy_claimed=False,producer_imports=False,external_peer_review=False)
with (R/'results/E795/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out))
