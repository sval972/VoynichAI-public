from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,shutil
root=Path(__file__).resolve().parents[1]
audit=json.loads((root/'results/E755/v1/acquisition_audit.json').read_text());assert audit['qualified']
guard=json.loads((root/'logs/storage_resume_2026_10_03/E755_audit_v1_guard.json').read_text());assert guard['worker_returncode']==0 and not guard['stop_reason'] and not guard['storage_events']
source=root/audit['source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==audit['source_sha256']
out=root/'results/E755/v1/pages';out.mkdir(exist_ok=False)
renderer=shutil.which('pdftoppm');assert renderer
command=[renderer,'-f','1','-l','2','-r','144','-png',str(source),str(out/'page')]
p=subprocess.run(command,capture_output=True,text=True,timeout=60)
r=dict(utc=datetime.now(timezone.utc).isoformat(),command=command,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,
       source_sha256=audit['source_sha256'],page_views=0,files={x.relative_to(root).as_posix():dict(bytes=x.stat().st_size,sha256=hashlib.sha256(x.read_bytes()).hexdigest()) for x in out.glob('*.png')})
with (root/'results/E755/v1/render_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
assert p.returncode==0 and len(r['files'])==2
print(json.dumps(r,indent=2))
