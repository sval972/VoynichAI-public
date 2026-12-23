"""Separate retained transport classifier, before parsing/following headers."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1];tag=globals()['TAG'];assert tag in ['r00','r01','r02','r03']
OUT='results/E764/v1/admission/'
def load(p):return json.loads((root/p).read_text())
r=load(OUT+tag+'_entity.json');plan=load(OUT+tag+'_request_plan.json');assert r['url']==plan['url'] and r['GETs']==1
complete=pdf=metadata=redirect=False
if r['body_path']:
    b=(root/r['body_path']).read_bytes();assert len(b)==r['bytes']<=r['byte_cap'] and hashlib.sha256(b).hexdigest()==r['sha256']
    if r['stream'] is not None:
        s=r['stream'];assert s['retained_bytes']==len(b) and s['sha256']==r['sha256']
        assert hashlib.sha256((root/s['error_graph_path']).read_bytes()).hexdigest()==s['error_graph_sha256']
        assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
        complete=(r['error'] is None and r.get('resolved_url')==plan['url'] and s['complete'] and s['eof_seen'] and s['termination']=='eof' and s['exception'] is None)
        metadata=complete and plan['phase']=='metadata' and r['status']==200 and r['content_type'] in ['text/html','application/xhtml+xml']
        pdf=complete and plan['phase']=='pdf' and r['status']==200 and r['content_type']=='application/pdf' and b.startswith(b'%PDF-')
        redirect=complete and plan['phase']=='pdf' and r['status'] in [301,302,303,307,308]
q=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_RECORD_INTEGRITY',tag=tag,complete_transport=bool(complete),metadata_entity=bool(metadata),PDF_entity=bool(pdf),redirect_entity=bool(redirect),
 producer_imports=False,before_parse_or_next_request=True,retained_bytes=r.get('bytes',0),HTTP_status=r.get('status'))
with (root/(OUT+tag+'_entity_audit.json')).open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
print(json.dumps(q),flush=True)
