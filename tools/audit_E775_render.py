"""Separate pypdf box/count/rotation and PNG header/hash check, no producer import."""
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
import json,hashlib,struct,math
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
bindings={}
for name in ['E775_preregistration.json','E775_code_freeze.json']:
    for p,h in read('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;bindings[p]=h
r=read('results/E775/v1/render_freeze.json');g=read('logs/storage_resume_2026_10_03/E775_render_v1_guard.json')
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert r['parent_pid']==g['worker_pid'] and r['child_ended'] and not r['timeout'] and r['returncode']==0
assert r['command'][1:8]==['-f','120','-l','132','-r','144','-png']
assert read('logs/E775_renderer_start.json')['pid']==r['pid'] and r['source_sha256']==sha(r['source'])
assert set(r['files'])=={f'results/E775/v1/pages/page-{p:03d}.png' for p in list(range(120,133))}
reader=PdfReader(root/r['source'],strict=True);assert not reader.is_encrypted and len(reader.pages)==392
geometry=[]
for page in list(range(120,133)):
    p=reader.pages[page-1];box=p.mediabox;w,h=float(box.width),float(box.height);rot=int(p.get('/Rotate',0))%360
    if rot in [90,270]:w,h=h,w
    wanted=[math.ceil(w*2),math.ceil(h*2)];path=f'results/E775/v1/pages/page-{page:03d}.png';body=(root/path).read_bytes()
    assert body[:8]==b'\x89PNG\r\n\x1a\n' and body[12:16]==b'IHDR'
    actual=list(struct.unpack('>II',body[16:24]));assert actual==wanted,(page,actual,wanted)
    assert len(body)==r['files'][path]['bytes'] and sha(path)==r['files'][path]['sha256']
    geometry.append(dict(PDF_page=page,path=path,media_box=list(map(float,box)),rotation=rot,actual=actual,expected=wanted,sha256=sha(path)))
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_views=True,pagecount=392,geometry=geometry,
    checked_bindings=len(bindings),source_sha256=sha(r['source']),producer_imports=False,no_text_extraction_or_network=True,
    limits='Installed parser and PNG header geometry/hash, not historical reading certification')
with (root/'results/E775/v1/render_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',files=13,before_views=True)))
