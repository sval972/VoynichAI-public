from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
R=Path('literature/raw/LR027');first=load(R/'download_attempt1.json');assert first['status']==200 and first['ordinary_public_request'] and sha(first['path'])==first['sha256']
url='https://repository.upenn.edu/bitstreams/6ba8dfa4-0ee1-4b73-a98d-b24f99320a3e/download';assert '<'+url+'>' in first['headers']['Link']
out=R/'Davis_2020_original_article_v1.pdf';receipt=R/'download_attempt2.json';assert not out.exists() and not receipt.exists()
record=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),ordinary_public_request=True,no_access_control_bypass=True,link_provenance='HTTP Link rel=item application/pdf from preserved public author-linked repository handle')
try:
 with urllib.request.urlopen(url,timeout=45) as response:
  data=response.read(30*1024*1024+1);assert len(data)<=30*1024*1024;assert data.startswith(b'%PDF-');out.write_bytes(data);record.update(status=response.status,final_url=response.geturl(),headers=dict(response.headers),bytes=len(data),path=out.as_posix(),sha256=sha(out),PDF_header_verified=True)
except (urllib.error.URLError,TimeoutError,OSError) as exc:record.update(status='failed',error_type=type(exc).__name__,error=str(exc))
record['finished_utc']=datetime.now(timezone.utc).isoformat();dump(receipt,record);print(record)
