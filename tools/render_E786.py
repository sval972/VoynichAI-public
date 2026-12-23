from pathlib import Path
import sys,subprocess,time,os,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_io import verify,read,write,now,sha,RENDERER
verify();freeze=read('data/metadata/E786_code_freeze.json');assert hashlib.sha256(Path(RENDERER).read_bytes()).hexdigest()==freeze['renderer']['sha256']
g=read('logs/storage_resume_2026_10_03/E786_geometry_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
a=read('results/E786/v1/pre_render_geometry.json');assert a['status']=='PASS_BEFORE_PIXELS' and [r['PDF_page'] for r in a['geometry']]==list(range(317,342))
reg=read('data/metadata/E786_preregistration.json');out=R/'results/E786/v1/pages';out.mkdir(exist_ok=False)
command=[RENDERER,'-f','317','-l','341','-r','216','-png',str(R/reg['source']),str(out/'page')];start=time.monotonic();p=subprocess.Popen(command,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
write('logs/E786_renderer_start.json',dict(utc=now(),pid=p.pid,parent_pid=os.getpid(),command=command))
try:stdout,stderr=p.communicate(timeout=300);timeout=False
except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timeout=True
v=dict(utc=now(),pid=p.pid,parent_pid=os.getpid(),command=command,returncode=p.returncode,timeout=timeout,stdout=stdout,stderr=stderr,child_ended=p.poll() is not None,seconds=time.monotonic()-start,source=reg['source'],source_sha256=sha(reg['source']),selected_PDF_pages=reg['selected_PDF_pages'],image_views=0,files={f.relative_to(R).as_posix():dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(out.glob('*.png'))})
write('results/E786/v1/render_freeze.json',v);assert not timeout and p.returncode==0 and v['child_ended'] and len(v['files'])==25,'Preserve partial result, no rerender/view'
print(json.dumps(dict(rendered=25,views=0,seconds=v['seconds'])))
