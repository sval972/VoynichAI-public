import sys,urllib.request,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
root=Path.cwd();out=root/'data/raw/E080_sources';assert not out.exists();out.mkdir(parents=True);attempts=[];total=0
for aid in ['D08-1085','P11-1025','W11-1511','2020.emnlp-main.471']:
 url=f'https://aclanthology.org/{aid}.pdf';r=dict(id=aid,url=url,started_utc=datetime.now(timezone.utc).isoformat())
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research source preservation'}),timeout=45) as response:
   data=response.read(20_000_001-total);assert data.startswith(b'%PDF') and len(data)+total<=20_000_000;p=out/f'{aid}.pdf';p.write_bytes(data);total+=len(data);r.update(status=response.status,final_url=response.url,path=p.relative_to(root).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
 except Exception as e:r.update(error=repr(e))
 r['finished_utc']=datetime.now(timezone.utc).isoformat();attempts.append(r)
(root/'data/metadata/E080_source_manifest.json').write_text(json.dumps(dict(created_utc=datetime.now(timezone.utc).isoformat(),attempts=attempts,downloaded_bytes=total,search_queries=6,reviewed_primary_papers=5,existing_source='data/raw/L001_sources/HK_Q16-1006.pdf'),indent=2)+'\n',encoding='utf-8');print(attempts)
