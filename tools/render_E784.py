from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,subprocess,time,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_E784_pipeline import read,write,verify
verify();freeze=read('data/metadata/E784_code_freeze.json');renderer=freeze['renderer']['path'];assert hashlib.sha256(Path(renderer).read_bytes()).hexdigest()==freeze['renderer']['sha256']
summary=read('results/E784/v1/admission/summary.json');assert summary['P2']=='PASS_CONTAINER_AND_SELECTED_GEOMETRY_ONLY'
c=read('results/E784/v1/admission/pypdf_container.json');out=R/'results/E784/v1/pages';out.mkdir(exist_ok=False)
command=[renderer,'-f','1','-l','10','-r','144','-png',str(R/c['source']),str(out/'page')];start=time.monotonic();p=subprocess.Popen(command,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
write('logs/E784_renderer_start.json',dict(utc=datetime.now(timezone.utc).isoformat(),pid=p.pid,parent_pid=os.getpid(),command=command))
try:stdout,stderr=p.communicate(timeout=120);timeout=False
except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timeout=True
value=dict(utc=datetime.now(timezone.utc).isoformat(),pid=p.pid,parent_pid=os.getpid(),command=command,returncode=p.returncode,timeout=timeout,stdout=stdout,stderr=stderr,child_ended=p.poll() is not None,seconds=time.monotonic()-start,source=c['source'],source_sha256=c['source_sha256'],selected_PDF_pages=list(range(1,11)),image_views=0,files={f.relative_to(R).as_posix():dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(out.glob('*.png'))})
write('results/E784/v1/render_freeze.json',value)
assert not timeout and p.returncode==0 and value['child_ended'] and len(value['files'])==10,'Preserve partial render, no retry/view'
print(json.dumps(dict(rendered=10,views=0,seconds=value['seconds'])))
