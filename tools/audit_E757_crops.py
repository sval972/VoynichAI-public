"""Compare every crop channel against independently indexed source arrays."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import numpy as np
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
plan=load('results/E757/v1/crop_plan_v1.json');r=load('results/E757/v1/crop_freeze.json')
source=np.asarray(Image.open(root/plan['source']))
assert hashlib.sha256((root/plan['source']).read_bytes()).hexdigest()==r['source_sha256']
values=0
for row in plan['rows']:
    path=f"results/E757/v1/crops/row_{row['row']:02d}.png"
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==r['files'][path]['sha256']
    x0,y0,x1,y1=row['crop'];expected=source[y0:y1,x0:x1];observed=np.asarray(Image.open(root/path))
    assert np.array_equal(expected,observed),row['row'];values+=observed.size
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_crop_views=True,
            exact_channel_values_checked=values,crops=5,producer_imports=False,
            interpretation_not_certified=True,component_analysis=False)
with (root/'results/E757/v1/crop_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
