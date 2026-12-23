"""Render only the two preselected PDF pages after acquisition audit."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,shutil
root=Path(__file__).resolve().parents[1]
audit=json.loads((root/'results/E752/v1/acquisition_audit.json').read_text())
assert audit['qualified']
info=shutil.which('pdfinfo');renderer=shutil.which('pdftoppm')
assert info and renderer
source=root/audit['source_file']
q=subprocess.run([info,str(source)],capture_output=True,text=True,check=True,timeout=20)
assert any(line.strip()=='Pages:           19' for line in q.stdout.splitlines()),q.stdout
out=root/'results/E752/v1/pages';out.mkdir(exist_ok=False)
cmd=[renderer,'-f','16','-l','17','-r','144','-png',str(source),str(out/'page')]
p=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
receipt=dict(utc=datetime.now(timezone.utc).isoformat(),renderer=renderer,pdfinfo=info,
             pdfinfo_stdout=q.stdout,command=cmd,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,
             viewed=False,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
             files={f.relative_to(root).as_posix():dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in out.glob('*.png')})
with (root/'results/E752/v1/render_freeze.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
assert p.returncode==0 and len(receipt['files'])==2
print(json.dumps(receipt,indent=2))
