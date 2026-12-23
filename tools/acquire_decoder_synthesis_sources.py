import sys,urllib.request,hashlib
from pathlib import Path
from datetime import datetime,timezone
from pypdf import PdfReader
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import dump,sha
out=root/'data/raw/E096_sources';out.mkdir();der=root/'data/processed/E096_source_reading';der.mkdir();attempts=[];derivatives=[];total=0
sources=[('phipson_smyth','https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf'),('hemerik_goeman','https://link.springer.com/content/pdf/10.1007/s11749-017-0571-1.pdf'),('cawley_talbot','https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf')]
for name,url in sources:
 r=dict(id=name,url=url,started_utc=datetime.now(timezone.utc).isoformat())
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research source preservation'}),timeout=35) as response:
   data=response.read(20_000_001-total);assert len(data)+total<=20_000_000
   p=out/(name+('.pdf' if data.startswith(b'%PDF') else '.response'));p.write_bytes(data);total+=len(data);r.update(status=response.status,final_url=response.url,path=p.relative_to(root).as_posix(),bytes=len(data),sha256=sha(p),is_pdf=data.startswith(b'%PDF'))
   if r['is_pdf']:
    pages=[dict(pdf_page=i+1,text=p.extract_text()) for i,p in enumerate(PdfReader(p).pages)];d=der/(name+'_pages.json');dump(d,pages);derivatives.append(dict(source=r['path'],sha256=sha(p),derivative=d.relative_to(root).as_posix(),derivative_sha256=sha(d),pages=len(pages)))
 except Exception as e:r['error']=repr(e)
 r['finished_utc']=datetime.now(timezone.utc).isoformat();attempts.append(r)
 dump(root/'data/metadata/E096_source_manifest.json',dict(attempts=attempts,downloaded_bytes=total,search_queries=4,direct_web_opens=2,new_primary_papers=3,search_notes=['First Phipson domain-restricted query returned no matching source; second found author-hosted corrected preprint.','PMC direct open returned recaptcha; indexed article text available; downloading publisher PDF.'],new_native_exposure=False))
 dump(root/'data/metadata/E096_source_derivatives.json',derivatives)
print(attempts)
