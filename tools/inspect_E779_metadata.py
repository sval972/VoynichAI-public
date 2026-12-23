from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E779_html_policy import inspect_html
read=lambda p:json.loads((R/p).read_text())
assert read('results/E779/v1/admission/entity_audit.json')['HTML_entity_ready']
r=read('results/E779/v1/admission/entity_receipt.json');body=(R/r['body_path']).read_bytes();assert hashlib.sha256(body).hexdigest()==r['sha256']
v=inspect_html(body,r.get('charset') or 'utf-8');v.update(utc=datetime.now(timezone.utc).isoformat(),source=r['body_path'],source_sha256=r['sha256'],inert_parse_only=True,URLs_followed=0,scripts_executed=0,no_historical_argument_evaluation=True)
with (R/'results/E779/v1/admission/metadata_inventory.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status=v['status'],source_identity=v['identity'],entries=len(v['entries']),pointer_count=len(v['pointers']),no_link_execution=True)))
