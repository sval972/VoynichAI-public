"""Lossless fixed crops only, no image statistics or component measurement."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import json,hashlib
root=Path(__file__).resolve().parents[1]
plan=json.loads((root/'results/E757/v1/crop_plan_v1.json').read_text())
for p,h in json.loads((root/'data/metadata/E757_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
source=root/plan['source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==plan['source_sha256']
out=root/'results/E757/v1/crops';out.mkdir(exist_ok=False)
files={}
with Image.open(source) as im:
    assert list(im.size)==plan['source_pixels']
    for row in plan['rows']:
        x0,y0,x1,y1=row['crop'];assert all(type(v) is int for v in row['crop'])
        assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
        p=out/f"row_{row['row']:02d}.png";im.crop(row['crop']).save(p)
        files[p.relative_to(root).as_posix()]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                                 source_box=row['crop'],pixels=[x1-x0,y1-y0],mode=im.mode)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_crop_views=True,source_sha256=plan['source_sha256'],
       plan_sha256=hashlib.sha256((root/'results/E757/v1/crop_plan_v1.json').read_bytes()).hexdigest(),files=files,
       source_unchanged=hashlib.sha256(source.read_bytes()).hexdigest()==plan['source_sha256'],
       resampling_enhancement_or_component_analysis=False)
with (root/'results/E757/v1/crop_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(crops=5,before_views=True,source_unchanged=r['source_unchanged'])))
