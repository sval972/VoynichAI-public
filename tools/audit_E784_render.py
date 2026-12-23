from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,struct,re
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E784_reference import dimensions
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
bindings={}
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E784_{name}.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
r=read('results/E784/v1/render_freeze.json');g=read('logs/storage_resume_2026_10_03/E784_render_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert r['parent_pid']==g['worker_pid'] and r['child_ended'] and not r['timeout'] and r['returncode']==0 and r['command'][1:8]==['-f','1','-l','10','-r','144','-png']
assert read('logs/E784_renderer_start.json')['pid']==r['pid'] and sha(r['source'])==r['source_sha256']
reader=PdfReader(R/r['source'],strict=True);c=read('results/E784/v1/admission/pypdf_container.json');assert not reader.is_encrypted and len(reader.pages)==c['pages']>=10
mapping={}
for path,record in r['files'].items():
    assert str(Path(path).parent).replace('\\','/')=='results/E784/v1/pages';match=re.fullmatch(r'page-(\d+)\.png',Path(path).name);assert match
    n=int(match[1]);assert n not in mapping;mapping[n]=(path,record)
assert set(mapping)==set(range(1,11))
geometry=[]
for n in range(1,11):
    p=reader.pages[n-1];box=p.mediabox;rot=p.get('/Rotate',0);unit=p.get('/UserUnit',1);assert float(rot)==int(rot)
    expected=dimensions(float(box.width),float(box.height),int(rot),float(unit));path,record=mapping[n];body=(R/path).read_bytes()
    assert body[:8]==b'\x89PNG\r\n\x1a\n' and body[12:16]==b'IHDR';actual=list(struct.unpack('>II',body[16:24]));assert actual==expected,(n,actual,expected)
    assert len(body)==record['bytes'] and sha(path)==record['sha256']
    geometry.append(dict(PDF_page=n,path=path,media_box=list(map(float,box)),rotation=int(rot),UserUnit=float(unit),actual=actual,expected=expected,sha256=sha(path)))
value=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_BEFORE_VIEWS',pagecount=len(reader.pages),geometry=geometry,checked_bindings=len(bindings),source_sha256=sha(r['source']),producer_imports=False,bodytext_extracted=False,external_peer_review=False,limits='Independent box/hash/range/PNG header geometry, not printed source reading')
with (R/'results/E784/v1/render_audit.json').open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
print(json.dumps(dict(status=value['status'],pages=10,before_views=True)))
