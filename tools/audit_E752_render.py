"""Independent PDF-parser/page-dimension gate before any visual reading."""
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
from PIL import Image
import json,hashlib,math
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
reg=load('data/metadata/E752_preregistration.json');code=load('data/metadata/E752_code_freeze.json')
for mapping in [reg['bindings'],code['bindings']]:
    for p,h in mapping.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
acq=load('results/E752/v1/acquisition_receipt.json');r=load('results/E752/v1/render_freeze.json')
source=root/acq['body_path'];assert hashlib.sha256(source.read_bytes()).hexdigest()==acq['sha256']==r['source_sha256']
reader=PdfReader(source);assert len(reader.pages)==19
assert r['returncode']==0 and set(r['files'])=={'results/E752/v1/pages/page-16.png','results/E752/v1/pages/page-17.png'}
records=[]
for zero_based in reg['pages_zero_based']:
    name=f'results/E752/v1/pages/page-{zero_based+1}.png';p=root/name
    b=r['files'][name];assert p.stat().st_size==b['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']
    page=reader.pages[zero_based];assert page.get('/Rotate',0)==0
    media=[float(v) for v in page.mediabox];assert list(page.cropbox)==list(page.mediabox)
    expected=(math.ceil((media[2]-media[0])*2),math.ceil((media[3]-media[1])*2))
    with Image.open(p) as image:
        assert image.format=='PNG' and image.size==expected
        records.append(dict(page_zero_based=zero_based,mediabox=media,pixels=list(image.size),mode=image.mode))
for tag in ['E752_acquire_v1','E752_render_v1']:
    g=load(f'logs/storage_resume_2026_10_03/{tag}_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',
           parser='pypdf',independent_pagecount=19,selected_pages=records,
           visual_page_numbers_and_role_reading_still_pending=True,no_new_source_or_render=True,
           immutable_source_and_render_hashes_verified=True,producer_imports=False)
with (root/'results/E752/v1/render_audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
print(json.dumps(audit,indent=2))
