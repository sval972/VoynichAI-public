from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import sys,os,json,hashlib,subprocess,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E778_crop_policy import rectangle,destination
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text())
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E778_{n}.json')['bindings'].items():assert sha(p)==h,p
reg=read('data/metadata/E778_preregistration.json');cf=read('data/metadata/E778_code_freeze.json')
renderer=Path(cf['renderer']['path']);assert hashlib.sha256(renderer.read_bytes()).hexdigest()==cf['renderer']['sha256']
out=R/'results/E778/v1';(out/'pages').mkdir(exist_ok=False)
cmd=[str(renderer),'-f','127','-l','127','-r','288','-singlefile','-png',str(R/reg['source']),str(out/'pages/page-127')]
p=subprocess.Popen(cmd,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE);start=time.perf_counter()
write('logs/E778_renderer_start.json',dict(utc=datetime.now(timezone.utc).isoformat(),pid=p.pid,parent_pid=os.getpid(),command=cmd))
try:stdout,stderr=p.communicate(timeout=60);timeout=False
except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timeout=True
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),command=cmd,pid=p.pid,parent_pid=os.getpid(),returncode=p.returncode,timeout=timeout,child_ended=p.poll() is not None,seconds=time.perf_counter()-start,stdout=stdout.decode('utf-8',errors='replace'),stderr=stderr.decode('utf-8',errors='replace'))
write('results/E778/v1/renderer_receipt.json',receipt)
assert p.returncode==0 and not timeout and receipt['child_ended'],'No retry; retain partial files'
assert sorted(f.name for f in (out/'pages').iterdir())==['page-127.png']
source='results/E778/v1/pages/page-127.png';files={source:sha(source)}
with Image.open(R/source) as im:
    assert list(im.size)==reg['expected_dimensions'];(out/'crops').mkdir(exist_ok=False)
    for row in reg['rows']:
        box=rectangle(row['crop'],im.size);name=f"crops/row-{row['row']}.png";path=destination(R,name);im.crop(box).save(path);relative=path.relative_to(R).as_posix();files[relative]=sha(relative)
write('results/E778/v1/render_crop_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_views=True,files=files,source_sha256=sha(reg['source']),expected_dimensions=reg['expected_dimensions'],resampled_scan_not_new_original_detail=True,views=0,OCR_added=0,network_requests=0))
print(json.dumps(dict(rendered_pages=1,fixed_crops=7,views=0,child_ended=True)))
