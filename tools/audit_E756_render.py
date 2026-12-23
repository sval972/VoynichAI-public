from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
for name in ['E756_preregistration.json','E756_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
r=load('results/E756/v1/render_freeze.json');s=load('logs/E756_render_supervisor.json')
g=load('logs/storage_resume_2026_10_03/E756_render_v1_guard.json')
assert not s['timeout'] and not r['timeout'] and s['returncode']==r['returncode']==g['worker_returncode']==0
assert not g['storage_events'] and g['stop_reason'] is None
assert r['command'][1:8]==['-f','3','-l','11','-r','144','-png']
assert sorted(r['files'])==[f'results/E756/v1/pages/page-{i:02d}.png' for i in range(3,12)]
files={}
for path,binding in r['files'].items():
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==binding['sha256']
    assert (root/path).stat().st_size==binding['bytes']
    with Image.open(root/path) as im:files[path]=list(im.size);assert im.size==(1682,1189)
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_views=True,
            files=files,source_sha256=r['source_sha256'],producer_imports=False,
            no_text_extraction_or_network=True)
with (root/'results/E756/v1/render_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(rendered_files_checked=9,before_views=True,status='PASS')))
