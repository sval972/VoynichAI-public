from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E796_contract import tree
from tools.E781_contract import strict_json
read=lambda p:json.loads((R/p).read_text())
start=time.monotonic()
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E796_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
body=(R/'data/raw/external_methods/E794/00_entity.bin').read_bytes();assert len(body)==15377
assert read('results/E794/v1/independent_audit.json')['analysis']['P2']=='TREE_NOT_READY'
(R/'results/E796/v1/run').mkdir(exist_ok=False)
a=dict(P1='RETAINED_COMPLETE_JSON_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**tree(strict_json(body)))
with (R/'results/E796/v1/run/00_analysis.json').open('x',encoding='utf8') as f:json.dump(a,f,indent=2);f.write('\n')
out=dict(utc=datetime.now(timezone.utc).isoformat(),source_sha256=hashlib.sha256(body).hexdigest(),source_bytes=len(body),seconds=time.monotonic()-start,network_requests=0,original_page_or_image_reads=0,post_response_informed=True,old_E794_rerun=False,P1=a['P1'],P2=a['P2'],P3=a['P3'])
assert out['seconds']<30
with (R/'results/E796/v1/run/summary.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out))
