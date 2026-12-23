from pathlib import Path
from datetime import datetime,timezone
import urllib.request,urllib.error,json,hashlib,subprocess
from pypdf import PdfReader
root=Path.cwd();url='https://www.voynich.nu/extra/img/curr_main.pdf';p=root/'data/raw/E109_sources/currier_main_corrected_url.pdf';assert not p.exists();r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),note='Underscored filename discovered in primary bibliography/mirror listing; earlier non-underscored404 retained')
try:
 try:resp=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI research source audit (Python urllib)'}),timeout=30)
 except urllib.error.HTTPError as e:resp=e
 with resp:
  b=resp.read(25*1024**2+1);assert len(b)<=25*1024**2;p.write_bytes(b);r.update(status=resp.code,final_url=resp.geturl(),content_type=resp.headers.get('Content-Type'),path=p.relative_to(root).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),pdf_magic=b.startswith(b'%PDF-'),rights='Local research inspection; mirror of Currier papers, not verified against original seminar pages')
except Exception as e:r['error']=repr(e)
r['finished_utc']=datetime.now(timezone.utc).isoformat();(root/'results/E109/v1/downloads_03.json').write_text(json.dumps([r],indent=2),encoding='utf-8');print(r)
if r.get('pdf_magic'):
 pages=[dict(pdf_page=i+1,text=page.extract_text() or '') for i,page in enumerate(PdfReader(p).pages)];dest=root/'data/processed/E109_source_reading/currier_main_pages.json';dest.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8');print('pages',len(pages))
 for page in pages:
  if any(w in page['text'].lower() for w in ['final letter','initial letter','final character','first character','last character']):print('CURRIER PAGE',page['pdf_page'],page['text'])
