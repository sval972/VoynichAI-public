"""Bounded public-document preservation for E099; no access-control workarounds."""
import sys,json,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
name,url=sys.argv[1:3];out=ROOT/'data/raw/E099_sources';out.mkdir(exist_ok=True);meta=ROOT/'data/metadata/E099_acquisition.json';m=load(meta) if meta.exists() else dict(attempts=[],downloaded_bytes=0);assert len(m['attempts'])<12 and not (out/name).exists();r=dict(name=name,url=url,started_utc=datetime.now(timezone.utc).isoformat());data=b''
try:
 try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local scholarly research'}),timeout=30)
 except urllib.error.HTTPError as e:response=e
 with response:
  data=response.read(20_000_001-m['downloaded_bytes']);assert len(data)+m['downloaded_bytes']<=20_000_000;r.update(status=response.status,final_url=response.url,headers=dict(response.headers));p=out/name;p.write_bytes(data);r.update(path=p.relative_to(ROOT).as_posix(),bytes=len(data),sha256=sha(p),pdf=data.startswith(b'%PDF'));m['downloaded_bytes']+=len(data)
except Exception as e:r['error']=repr(e)
r['finished_utc']=datetime.now(timezone.utc).isoformat();m['attempts'].append(r);dump(meta,m);print({k:v for k,v in r.items() if k!='headers'})
