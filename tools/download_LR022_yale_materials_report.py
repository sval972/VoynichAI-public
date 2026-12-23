from pathlib import Path
from datetime import datetime,timezone
import urllib.request,json,hashlib
O=Path('literature/raw/LR022');O.mkdir(parents=True,exist_ok=True)
p=O/'Yale_materials_report_original.pdf';log=O/'download_01.json';assert not p.exists() and not log.exists()
url='https://library.yale.edu/sites/default/files/2026-06/voynich_analysis.pdf'
r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),maximum_bytes=30000000,ordinary_public_request=True,web_tool_public_PDF_access_already_confirmed=True,no_alternate_access_route=True)
try:
    with urllib.request.urlopen(url,timeout=30) as response:
        b=response.read(30000001);assert len(b)<=30000000 and b.startswith(b'%PDF-')
        p.write_bytes(b);r.update(status='pass',bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),path=p.as_posix(),HTTP_status=response.status,resolved_url=response.url,content_type=response.headers.get('Content-Type'),last_modified=response.headers.get('Last-Modified'),etag=response.headers.get('ETag'))
except Exception as e:r.update(status='unavailable',error_type=type(e).__name__,error=str(e))
r['finished_utc']=datetime.now(timezone.utc).isoformat();log.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(r)
