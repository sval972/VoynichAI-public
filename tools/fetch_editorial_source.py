from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
out=Path('results/E114/v1');out.mkdir(parents=True,exist_ok=True);raw=Path('data/raw/E114_sources');raw.mkdir(parents=True,exist_ok=True)
name,url=sys.argv[1:3];path=raw/name;assert not path.exists();log=out/'downloads.json';rows=load(log.as_posix()) if log.exists() else [];reg=load('data/metadata/E114_preregistration.json');assert len(rows)<reg['limits']['http_attempts']
r=dict(url=url,path=path.as_posix(),started_utc=datetime.now(timezone.utc).isoformat())
try:
 try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI research source audit'}),timeout=25)
 except urllib.error.HTTPError as e:response=e
 with response:
  b=response.read(reg['limits']['per_file_bytes']+1);assert len(b)<=reg['limits']['per_file_bytes'];assert sum(v.get('bytes',0) for v in rows)+len(b)<=reg['limits']['total_bytes'];path.write_bytes(b);r.update(status=response.status,final_url=response.url,headers={k:response.headers.get(k) for k in ['Date','Last-Modified','ETag','Content-Length','Content-Type']},bytes=len(b),sha256=sha(path))
except Exception as e:r['error']=str(e)
r['finished_utc']=datetime.now(timezone.utc).isoformat();rows.append(r);dump(log,rows);print({k:r.get(k) for k in ['url','status','bytes','error']})
