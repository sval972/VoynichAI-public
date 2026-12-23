"""One ordinary public institutional PDF request; no alternate-route bypass."""
from pathlib import Path
from datetime import datetime,timezone
import urllib.request,hashlib,json
url='https://iiif.wellcomecollection.org/pdf/b30630150';o=Path('literature/raw/LR020');o.mkdir(parents=True,exist_ok=True);p=o/'Meyerhof_1935_glossary_article_original.pdf';record=o/'download_01.json';assert not p.exists() and not record.exists()
r=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),maximum_bytes=30000000,ordinary_public_request=True)
try:
    with urllib.request.urlopen(url,timeout=30) as response:
        content=response.read(30000001);assert len(content)<=30000000 and content.startswith(b'%PDF-'),(len(content),response.headers.get('Content-Type'))
        p.write_bytes(content);r.update(status='pass',bytes=len(content),sha256=hashlib.sha256(content).hexdigest(),path=p.as_posix(),HTTP_status=response.status,content_type=response.headers.get('Content-Type'))
except Exception as e:r.update(status='unavailable',error_type=type(e).__name__,error=str(e))
r['finished_utc']=datetime.now(timezone.utc).isoformat();record.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(r)
