"""Fixed nine-spread read preparation, supervised and frozen before viewing."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,shutil,sys,time
root=Path(__file__).resolve().parents[1]
def dump(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
def verify():
    for name in ['E756_preregistration.json','E756_code_freeze.json']:
        for p,h in json.loads((root/'data/metadata'/name).read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
def worker():
    verify();out=root/'results/E756/v1/pages';out.mkdir(parents=True,exist_ok=False)
    renderer=shutil.which('pdftoppm');assert renderer
    source=root/'data/raw/external_methods/E755/source_entity.bin'
    cmd=[renderer,'-f','3','-l','11','-r','144','-png',str(source),str(out/'page')]
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=90)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),command=cmd,returncode=p.returncode,timeout=False,stdout=p.stdout,stderr=p.stderr)
    except subprocess.TimeoutExpired as exc:r=dict(utc=datetime.now(timezone.utc).isoformat(),command=cmd,timeout=True,stdout=repr(exc.stdout),stderr=repr(exc.stderr),checkpoint='Renderer killed/waited; partial files retained, do not view')
    r.update(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),page_views=0,
             files={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in out.glob('*.png')})
    dump('results/E756/v1/render_freeze.json',r)
    assert not r['timeout'] and r['returncode']==0 and len(r['files'])==9
    print(json.dumps(dict(rendered=9,views=0)),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=120)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=False,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as exc:r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(exc.stdout),stderr=repr(exc.stderr),seconds=time.perf_counter()-start,checkpoint='Worker killed/waited; no page admission')
    dump('logs/E756_render_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
