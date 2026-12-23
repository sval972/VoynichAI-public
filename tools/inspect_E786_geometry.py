"""Independent pre-pixel source box gate; no producer/renderer imports."""
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
import sys,json,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_reference import dimensions,reference_window
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
for name in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E786_{name}.json')['bindings'].items():assert sha(p)==h,p
reg=read('data/metadata/E786_preregistration.json');reference_window(reg['selected_PDF_pages']);assert reg['dpi']==216
reader=PdfReader(R/reg['source'],strict=True);assert not reader.is_encrypted and len(reader.pages)==reg['pagecount']==516
geometry=[]
for n in reg['selected_PDF_pages']:
    p=reader.pages[n-1];box=p.mediabox;rot=p.get('/Rotate',0);unit=p.get('/UserUnit',1);assert float(rot)==int(rot)
    expected=dimensions(float(box.width),float(box.height),int(rot),float(unit))
    geometry.append(dict(PDF_page=n,media_box=list(map(float,box)),rotation=int(rot),UserUnit=float(unit),expected=expected))
rgb=sum(x['expected'][0]*x['expected'][1]*3 for x in geometry);assert rgb<=180*1024*1024
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_BEFORE_PIXELS',pid=os.getpid(),parent_pid=os.getppid(),pagecount=516,source=reg['source'],source_sha256=sha(reg['source']),geometry=geometry,aggregate_predicted_RGB_bytes=rgb,bodytext_extracted=False,images_rendered=False,producer_imports=False,external_peer_review=False)
with (R/'results/E786/v1/pre_render_geometry.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status=v['status'],selected_pages=25,predicted_RGB_bytes=rgb)))
