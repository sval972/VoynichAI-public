from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E779_html_reference import reference_entity
r=json.loads((R/'results/E779/v1/admission/entity_receipt.json').read_text());assert r['url']=='https://www.jstor.org/stable/4471313' and r['GETs']==1 and r['redirects_followed']==0
body=b''
if r['body_path']:
    p=(R/r['body_path']).resolve();assert p.is_relative_to(R/'data/raw/external_methods/E779');body=p.read_bytes();assert len(body)==r['bytes']<=8388608 and hashlib.sha256(body).hexdigest()==r['sha256']
    if r['stream']:
        s=r['stream'];assert s['retained_bytes']==len(body) and s['sha256']==r['sha256'] and not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
        assert hashlib.sha256((R/s['error_graph_path']).read_bytes()).hexdigest()==s['error_graph_sha256']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ENTITY_RECORD_INTEGRITY',HTML_entity_ready=reference_entity(r,body),HTTP_status=r.get('status'),retained_bytes=len(body),before_metadata_parse=True,producer_imports=False,conservative_title_challenge_detector_not_general_web_proof=True)
with (R/'results/E779/v1/admission/entity_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
