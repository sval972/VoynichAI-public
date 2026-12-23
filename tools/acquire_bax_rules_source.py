from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib,subprocess,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
O=Path('results/E131/v1');O.mkdir(parents=True,exist_ok=False);R=Path('data/raw/E131_sources');R.mkdir(exist_ok=False)
urls=[('author','https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf'),('citeseer','https://citeseerx.ist.psu.edu/document?doi=2385c05d205f691cb766eb997840a563af56d61b&repid=rep1&type=pdf')]
for i,(name,url) in enumerate(urls):
 path=R/(name+'.pdf');command="Invoke-WebRequest -Uri '"+url+"' -OutFile '"+str(path.resolve())+"' -TimeoutSec 30 -ErrorAction Stop"
 p=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True);raw=path.read_bytes() if path.exists() else b'';ok=p.returncode==0 and raw.startswith(b'%PDF-');row=dict(created_utc=datetime.now(timezone.utc).isoformat(),url=url,provider=name,success=ok,returncode=p.returncode,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest() if raw else None,local_path=path.as_posix() if path.exists() else None,stdout=p.stdout,stderr=p.stderr,tls_verification_disabled=False)
 if path.exists() and not ok:
  bad=path.with_suffix('.response_bytes');path.rename(bad);row['local_path']=bad.as_posix()
 dump(O/f'download_{i+1:03d}.json',row);print(name,'success',ok,'bytes',len(raw),flush=True)
 if ok:break