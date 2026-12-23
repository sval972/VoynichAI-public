"""Independent PNG/header/box/range checks before any manual reading."""
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
import sys,json,hashlib,struct,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_reference import dimensions,reference_window
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
bindings={}
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E786_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
reg=read('data/metadata/E786_preregistration.json');reference_window(reg['selected_PDF_pages']);r=read('results/E786/v1/render_freeze.json');g=read('logs/storage_resume_2026_10_03/E786_render_v1_guard.json')
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and r['parent_pid']==g['worker_pid'] and r['child_ended'] and not r['timeout'] and r['returncode']==0
assert r['command'][1:8]==['-f','317','-l','341','-r','216','-png'] and r['source']==reg['source'] and r['source_sha256']==sha(reg['source'])
assert read('logs/E786_renderer_start.json')['pid']==r['pid'] and r['selected_PDF_pages']==reg['selected_PDF_pages']
assert set(r['files'])=={f'results/E786/v1/pages/page-{n:03d}.png' for n in range(317,342)}
reader=PdfReader(R/reg['source'],strict=True);assert not reader.is_encrypted and len(reader.pages)==516
geometry=[]
for n in reg['selected_PDF_pages']:
    p=reader.pages[n-1];box=p.mediabox;rot=p.get('/Rotate',0);unit=p.get('/UserUnit',1);assert float(rot)==int(rot)
    expected=dimensions(float(box.width),float(box.height),int(rot),float(unit));path=f'results/E786/v1/pages/page-{n:03d}.png';body=(R/path).read_bytes()
    assert body[:8]==b'\x89PNG\r\n\x1a\n' and body[12:16]==b'IHDR';actual=list(struct.unpack('>II',body[16:24]));assert actual==expected,(n,actual,expected)
    assert sha(path)==r['files'][path]['sha256'] and len(body)==r['files'][path]['bytes']
    geometry.append(dict(PDF_page=n,path=path,sha256=sha(path),actual=actual,expected=expected,media_box=list(map(float,box)),rotation=int(rot),UserUnit=float(unit)))
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_BEFORE_VIEWS',checked_bindings=len(bindings),pagecount=516,geometry=geometry,source_sha256=sha(reg['source']),producer_imports=False,no_text_extraction=True,external_peer_review=False,limits='Box/range/hash/PNG header checks; no reading correctness or historical truth certification')
with (R/'results/E786/v1/render_audit.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status=v['status'],pages=25,before_views=True)))
