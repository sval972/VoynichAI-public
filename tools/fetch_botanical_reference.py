from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import sys
from pypdf import PdfReader
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
OUT=Path('data/raw/E126_sources');OUT.mkdir(parents=True);R=Path('results/E126/v1');R.mkdir(parents=True,exist_ok=True)
url='https://www.floraiberica.es/floraiberica/texto/pdfs/01_029_05_Juniperus.pdf';p=OUT/'flora_iberica_juniperus.pdf';rec=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),target=p.as_posix(),transport='Single registered optional primary-source download')
try:
 with urlopen(Request(url,headers={'User-Agent':'VoynichAI source preservation'}),timeout=30) as rr:
  b=rr.read(20971521);assert len(b)<=20971520;assert b.startswith(b'%PDF');p.write_bytes(b);rec.update(outcome='saved',status=rr.status,resolved_url=rr.url,bytes=len(b),sha256=sha(p),content_type=rr.headers.get('Content-Type'))
 pdf=PdfReader(p);rec['pages']=len(pdf.pages);text='\n'.join(f'PDFPAGE{i+1}\n'+page.extract_text() for i,page in enumerate(pdf.pages));out=R/'flora_juniperus_extracted.txt';out.write_text(text,encoding='utf-8');rec.update(text_path=out.as_posix(),text_sha256=sha(out))
 print('bytes',len(b),'pages',len(pdf.pages));print([(i+1,page.extract_text()[:120]) for i,page in enumerate(pdf.pages)])
except Exception as e:rec.update(outcome='failed',error=str(e));print(rec)
dump(R/'download.json',rec)

