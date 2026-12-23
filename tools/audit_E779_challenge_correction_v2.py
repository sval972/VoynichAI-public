from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
c=read('results/E779/v1/challenge_correction_freeze_v2.json')
for p,h in c['bindings'].items():assert sha(p)==h,p
body=(R/'data/raw/external_methods/E779/entity.bin').read_bytes();assert len(body)==3038
for a in c['anchors']:assert body[a['byte_start']:a['byte_end']]==a['literal'].encode('utf8')
assert b'<title>Client Challenge</title>' in body
r=read('results/E779/v1/admission/entity_receipt.json');s=r['stream'];assert r['status']==200 and r['bytes']==3038 and r['sha256']==sha(r['body_path']) and s['complete'] and s['eof_seen'] and s['termination']=='eof' and s['declared_length_matches']
m=read('results/E779/v1/admission/metadata_inventory.json');assert len(m['entries'])==4 and not m['identity'] and not m['pointers'] and m['URLs_followed']==m['scripts_executed']==0
assert read('results/E779/v1/independent_audit.json')['P0']=='PASS_SCOPED_CORRECTNESS_AND_PROVENANCE'
assert c['corrected_P0']=='PARTIAL_PROTOCOL_CHALLENGE_STOP_GATE_FALSE_NEGATIVE' and c['corrected_P1']=='NOT_READY_CLIENT_CHALLENGE' and c['additional_GETs']==0
g=read('logs/storage_resume_2026_10_03/E779_challenge_correction_freeze_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ADDITIVE_SOURCE_CORRECTION_PRESERVATION_ONLY',P0=c['corrected_P0'],P1=c['corrected_P1'],P2=c['corrected_P2'],checked_bindings=len(c['bindings']),original_mechanical_audit_preserved=True,full_protocol_execution_pass=False,additional_source_GETs=0,producer_imports=False,external_peer_review=False,scope_closed=True,limits='Post-result literal challenge observation and byte preservation, not pre-exposure qualification or complete web challenge detector')
with (R/'results/E779/v1/challenge_correction_audit_v2.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
