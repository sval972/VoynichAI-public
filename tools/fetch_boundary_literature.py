from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,hashlib,concurrent.futures
root=Path.cwd();base=root/'data/raw/E109_sources';jobs=[('timm_publisher.response','https://www.tandfonline.com/doi/full/10.1080/01611194.2019.1596999'),('smith_ponzi_preprint.pdf','https://agnosticvoynich.files.wordpress.com/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf'),('currier_proceedings.pdf','https://media.defense.gov/2021/Jul/13/2002761428/-1/-1/0/PROCEEDINGS-OF-A-SEMINAR-30-NOVEMBER-1976.PDF'),('units_2608_17096v1.pdf','https://arxiv.org/pdf/2608.17096v1')]
def fetch(job):
 name,url=job;p=base/name;assert not p.exists();r=dict(url=url,name=name,started_utc=datetime.now(timezone.utc).isoformat(),rights='Local research source inspection; redistribution not assumed')
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI research source audit (Python urllib)'})
  try:response=urllib.request.urlopen(request,timeout=40)
  except urllib.error.HTTPError as e:response=e
  with response:
   data=response.read(20*1024**2+1);assert len(data)<=20*1024**2,'Stricter four-file aggregate cap';p.write_bytes(data);r.update(status=response.code,final_url=response.geturl(),content_type=response.headers.get('Content-Type'),headers={k:response.headers.get(k) for k in ['ETag','Last-Modified','Content-Length']},path=p.relative_to(root).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),pdf_magic=data.startswith(b'%PDF-'))
 except Exception as e:r['error']=repr(e)
 r['finished_utc']=datetime.now(timezone.utc).isoformat();return r
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(fetch,jobs))
assert sum(r.get('bytes',0) for r in rows)<=80*1024**2
(root/'results/E109/v1/downloads_01.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
for r in rows:print(r['name'],r.get('status'),r.get('bytes'),r.get('pdf_magic'),r.get('error'),flush=True)
