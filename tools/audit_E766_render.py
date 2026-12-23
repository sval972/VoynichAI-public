"""Independent PDF box/count and PNG audit before manual exposure; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
from PIL import Image
import hashlib,json,math
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
bindings={}
for name in ['E766_preregistration.json','E766_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;bindings[p]=h
reg=load('data/metadata/E766_preregistration.json');r=load('results/E766/v1/render_freeze.json')
g=load('logs/storage_resume_2026_10_03/E766_render_v1_guard.json')
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert r['complete'] and r['all_launched_children_ended'] and r['parent_pid']==g['worker_pid']
assert r['selected_PDF_pages']==[13,14,15,18,19] and r['dpi']==144
assert r['source']==reg['source'] and r['source_sha256']==sha(reg['source'])
assert len(r['runs'])==2 and all(x['child_ended'] and not x['timeout'] and x['returncode']==0 for x in r['runs'])
for i,(first,last) in enumerate([(13,15),(18,19)],1):
    cmd=r['runs'][i-1]['command'];assert cmd[1:8]==['-f',str(first),'-l',str(last),'-r','144','-png']
    start=load(f'logs/E766_renderer_{i}_start.json')
    assert start['pid']==r['runs'][i-1]['pid'] and start['parent_pid']==g['worker_pid']
expected={f'results/E766/v1/pages/page-{p:02d}.png' for p in [13,14,15,18,19]}
assert set(r['files'])==expected
reader=PdfReader(root/reg['source'],strict=True);assert not reader.is_encrypted and len(reader.pages)==19
geometry=[]
for page in [13,14,15,18,19]:
    obj=reader.pages[page-1];box=obj.mediabox
    width,height=float(box.width),float(box.height)
    rotate=int(obj.get('/Rotate',0))%360
    if rotate in [90,270]:width,height=height,width
    wanted=[math.ceil(width*2),math.ceil(height*2)]
    path=f'results/E766/v1/pages/page-{page:02d}.png'
    assert sha(path)==r['files'][path]['sha256'] and (root/path).stat().st_size==r['files'][path]['bytes']
    with Image.open(root/path) as im:actual=list(im.size)
    assert actual==wanted,(page,actual,wanted)
    geometry.append(dict(PDF_page=page,media_box=list(map(float,box)),rotation=rotate,expected= wanted,actual=actual,sha256=sha(path)))
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_views=True,producer_imports=False,
    checked_bindings=len(bindings),source_sha256=sha(reg['source']),pagecount=19,geometry=geometry,
    renderer_version=load('data/metadata/E766_code_freeze.json')['renderer']['version'],
    no_text_extraction_or_new_views=True,shared_assumptions='Installed PDF parsers/renderers/runtime, not historical reading certification')
with (root/'results/E766/v1/render_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',files=5,before_views=True)))
