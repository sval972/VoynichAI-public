from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E795_contract import preview
from tools.E781_contract import strict_json
read=lambda p:json.loads((R/p).read_text())
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E795_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
body=(R/'data/raw/external_methods/E794/00_entity.bin').read_bytes();assert len(body)==15377<=4194304
a=read('results/E794/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_STRUCTURE_RECORDS' and a['analysis']['P2']=='TREE_NOT_READY'
out=dict(utc=datetime.now(timezone.utc).isoformat(),source_sha256=hashlib.sha256(body).hexdigest(),source_bytes=len(body),diagnostic=preview(strict_json(body)),network_requests=0,manuscript_or_page_label_values=False,old_E794_rerun=False)
with (R/'results/E795/v1/diagnostic.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(P2=out['diagnostic']['P2'],rows=out['diagnostic']['preview_rows'],network=0)))
