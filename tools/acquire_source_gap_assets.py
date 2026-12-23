"""E069 bounded public HTTP acquisition; never execute retrieved material."""
import sys,json,urllib.request,urllib.error,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
OUT=ROOT/'data/raw/E069_sources';OUT.mkdir(exist_ok=True);MANIFEST=ROOT/'data/metadata/E069_source_manifest.json'
def fetch(url,name):
 assert Path(name).name==name;dest=OUT/name;assert not dest.exists();m=load(MANIFEST) if MANIFEST.exists() else dict(created_utc=datetime.now(timezone.utc).isoformat(),attempts=[],total_bytes=0)
 assert len(m['attempts'])<16 and m['total_bytes']<80000000;record=dict(url=url,name=name,started_utc=datetime.now(timezone.utc).isoformat());m['attempts'].append(record);dump(MANIFEST,m)
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI research source audit; Python urllib','Accept':'*/*'})
  try:response=urllib.request.urlopen(request,timeout=25)
  except urllib.error.HTTPError as e:response=e
  with response:
   record.update(status=response.code,final_url=response.geturl(),content_type=response.headers.get('Content-Type'),headers={k:response.headers[k] for k in ('ETag','Last-Modified','Content-Length') if k in response.headers});data=response.read(min(20000000,80000000-m['total_bytes'])+1)
  dest.write_bytes(data);record.update(path=dest.relative_to(ROOT).as_posix(),bytes=len(data),sha256=sha(dest));m['total_bytes']+=len(data)
  if len(data)>20000000 or m['total_bytes']>80000000:record['error']='Acquisition cap exceeded; partial payload preserved';raise RuntimeError(record['error'])
 except Exception as e:record['error']=repr(e)
 finally:record['finished_utc']=datetime.now(timezone.utc).isoformat();dump(MANIFEST,m)
 print({k:v for k,v in record.items() if k not in ('headers',)},flush=True)
if __name__=='__main__':
 assert len(sys.argv)==3;fetch(sys.argv[1],sys.argv[2])
