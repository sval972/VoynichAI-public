"""Bounded E053 primary-source bytes; default verified TLS and no source replacement."""
import sys,json,hashlib,urllib.request
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
candidate,name,url=sys.argv[1:];base=ROOT/'data/raw/E053_sources';base.mkdir(parents=True,exist_ok=True);target=base/name;assert target.parent==base and not target.exists();manifest=ROOT/'data/metadata/E053_acquisition.json';entries=load(manifest) if manifest.exists() else [];success=[r for r in entries if r.get('status')==200];assert len(success)<24;remaining=60000000-sum(r['bytes'] for r in success);cap=min(20000000,remaining);assert cap>0
row=dict(candidate=candidate,url=url,path=target.relative_to(ROOT).as_posix(),retrieved_utc=datetime.now(timezone.utc).isoformat(),transport='Python urllib default verified TLS')
try:
 req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research corpus audit','Accept':'*/*'})
 with urllib.request.urlopen(req,timeout=35) as response:
  declared=response.headers.get('Content-Length');row['declared_content_length']=declared
  if declared is not None and int(declared)>cap:raise ValueError('Declared asset size exceeds frozen cap')
  parts=[];size=0
  while True:
   block=response.read(min(65536,cap-size+1))
   if not block:break
   size+=len(block)
   if size>cap:raise ValueError('Streamed asset exceeds frozen cap')
   parts.append(block)
  payload=b''.join(parts);target.write_bytes(payload);row.update(status=response.status,final_url=response.url,bytes=len(payload),sha256=sha(target),content_type=response.headers.get('Content-Type'),last_modified=response.headers.get('Last-Modified'),etag=response.headers.get('ETag'))
except Exception as error:row.update(status='failed',error=str(error))
entries.append(row);dump(manifest,entries);print(json.dumps(row,ensure_ascii=True))
