"""Independent NumPy slice and command/hash audit; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import numpy as np,json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text())
b={}
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E778_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E778_preregistration.json');cf=read('data/metadata/E778_code_freeze.json');q=read('results/E778/v1/qualification.json');f=read('results/E778/v1/render_crop_freeze.json');r=read('results/E778/v1/renderer_receipt.json')
assert not (R/'results/E778/v1/views').exists() and q['status']=='PASS' and len(q['exact_array_fixtures'])==8 and q['invalid_rectangles']==8 and q['path_controls']==5
assert [x['row'] for x in reg['rows']]==list(range(59,66))
assert r['command']==[cf['renderer']['path'],'-f','127','-l','127','-r','288','-singlefile','-png',str(R/reg['source']),str(R/'results/E778/v1/pages/page-127')]
assert not r['timeout'] and r['returncode']==0 and r['child_ended']
assert hashlib.sha256(Path(cf['renderer']['path']).read_bytes()).hexdigest()==cf['renderer']['sha256']
assert read('logs/E778_renderer_start.json')['pid']==r['pid']
assert r['parent_pid']==read('logs/storage_resume_2026_10_03/E778_render_v1_guard.json')['worker_pid']
assert f['source_sha256']==sha(reg['source']) and f['before_views'] and f['views']==f['OCR_added']==f['network_requests']==0
assert set(f['files'])=={'results/E778/v1/pages/page-127.png'}|{f'results/E778/v1/crops/row-{i}.png' for i in range(59,66)}
for p,h in f['files'].items():assert sha(p)==h,p
full=np.asarray(Image.open(R/'results/E778/v1/pages/page-127.png'));assert [full.shape[1],full.shape[0]]==[2116,3580]
prior=next(x for x in read('results/E775/v1/render_audit.json')['geometry'] if x['PDF_page']==127)
assert prior['media_box']==[0.,0.,529.,895.] and prior['rotation']==0
channels=0
for row in reg['rows']:
    x,y,a,bx=row['crop'];crop=np.asarray(Image.open(R/f"results/E778/v1/crops/row-{row['row']}.png"));assert np.array_equal(crop,full[y:bx,x:a]);channels+=crop.size
for tag in ['registration','qualification','code_freeze','render']:
    g=read(f'logs/storage_resume_2026_10_03/E778_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_PIXELS_AND_SCOPE_ONLY',before_views=True,exact_crop_channel_values=channels,crops=7,producer_imports=False,checked_bindings=len(b),source_unchanged=True,shared_Pillow_decoding=True,source_roles_not_independent_human_certified=True,files=f['files'])
with (R/'results/E778/v1/pixel_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps({k:v[k] for k in ['status','exact_crop_channel_values','crops','checked_bindings']}))
