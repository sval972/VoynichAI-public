"""E085 bounded public acquisition via verified Windows curl; no fetched code executes."""
import sys,json,subprocess
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
candidate,name,url=sys.argv[1:4];kind=sys.argv[4] if len(sys.argv)>4 else 'document'
assert candidate in ['HE','AR','LA','EN'] and Path(name).name==name and kind in ['document','sample']
raw=ROOT/'data/raw/E085_sources';raw.mkdir(exist_ok=True);target=raw/name;headers=raw/(name+'.headers');assert not target.exists() and not headers.exists()
mp=ROOT/'data/metadata/E085_acquisition.json';m=load(mp) if mp.exists() else dict(attempts=[],body_bytes=0)
assert len(m['attempts'])<48 and m['body_bytes']<100000000
if kind=='sample':assert sum(r['candidate']==candidate and r['kind']=='sample' for r in m['attempts'])<2
cap=min(20000000,100000000-m['body_bytes'])
r=dict(candidate=candidate,name=name,url=url,kind=kind,started_utc=datetime.now(timezone.utc).isoformat(),byte_cap=cap,fetcher_sha256=sha('tools/fetch_text_family_readiness.py'));m['attempts'].append(r);dump(mp,m)
try:
 p=subprocess.run(['curl.exe','--location','--max-time','45','--connect-timeout','15','--max-filesize',str(cap),'--silent','--show-error','--dump-header',str(headers),'--output',str(target),'--write-out','%{http_code} %{url_effective}',url],cwd=ROOT,capture_output=True,text=True,timeout=55)
 r.update(exit_code=p.returncode,response=p.stdout,error=p.stderr)
except Exception as e:r['error']=repr(e)
for label,path in [('body',target),('headers',headers)]:
 if path.exists():r[label]=dict(path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=sha(path))
r['finished_utc']=datetime.now(timezone.utc).isoformat();m['body_bytes']+=r.get('body',{}).get('bytes',0);dump(mp,m)
assert r.get('body',{}).get('bytes',0)<=cap and m['body_bytes']<=100000000
print(r,flush=True)
