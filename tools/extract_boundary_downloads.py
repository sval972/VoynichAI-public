from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,hashlib
from pypdf import PdfReader
root=Path.cwd();url='https://www.voynich.nu/extra/img/currmain.pdf';p=root/'data/raw/E109_sources/currier_selected.pdf';assert not p.exists();r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat())
try:
 try:resp=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI research source audit (Python urllib)'}),timeout=30)
 except urllib.error.HTTPError as e:resp=e
 with resp:
  b=resp.read(25*1024**2+1);assert len(b)<=25*1024**2;p.write_bytes(b);r.update(status=resp.code,final_url=resp.geturl(),content_type=resp.headers.get('Content-Type'),path=p.relative_to(root).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),pdf_magic=b.startswith(b'%PDF-'),rights='Local research inspection; redistribution not assumed')
except Exception as e:r['error']=repr(e)
r['finished_utc']=datetime.now(timezone.utc).isoformat();(root/'results/E109/v1/downloads_02.json').write_text(json.dumps([r],indent=2),encoding='utf-8');print(r)
rows=[]
for name in ['smith_ponzi_preprint','units_2608_17096v1','currier_selected']:
 src=root/f'data/raw/E109_sources/{name}.pdf'
 if not src.exists() or not src.read_bytes().startswith(b'%PDF-'):continue
 pages=[dict(pdf_page=i+1,text=page.extract_text() or '') for i,page in enumerate(PdfReader(src).pages)];dest=root/f'data/processed/E109_source_reading/{name}_pages.json';dest.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(dict(source=src.relative_to(root).as_posix(),target=dest.relative_to(root).as_posix(),pages=len(pages),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),target_sha256=hashlib.sha256(dest.read_bytes()).hexdigest()));print(name,len(pages),sum(len(p['text']) for p in pages))
(root/'results/E109/v1/new_extractions.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
