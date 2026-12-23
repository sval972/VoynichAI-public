"""One public PDF listed in the verified archive metadata; capped immutable download."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import urlopen,Request
from hashlib import sha256
import json,time
O=Path('literature/raw/LR025');metadata=json.loads((O/'08_archive_metadata_http.json').read_text(encoding='utf-8'))
file=next(f for f in metadata['files'] if f['name']=='b31362679.pdf')
assert not file.get('private') and int(file['size'])==32373822
p=O/'b31362679_1940_edition.pdf';record=O/'09_pdf_download_request.json';assert not p.exists() and not record.exists()
url='https://archive.org/download/b31362679/b31362679.pdf';limit=100*2**20;T=time.perf_counter()
info=dict(url=url,method='GET',download_number=1,maximum_bytes=limit,started_utc=datetime.now(timezone.utc).isoformat(),expected_bytes=int(file['size']),source_file_metadata=file)
try:
    with urlopen(Request(url,headers={'User-Agent':'VoynichAI research/1.0'}),timeout=45) as response:
        assert response.status==200 and int(response.headers.get('Content-Length','0'))<=limit
        info.update(status=response.status,received_url=response.url,headers=dict(response.headers));total=0;h=sha256()
        with p.open('xb') as handle:
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                total+=len(chunk);assert total<=limit;handle.write(chunk);h.update(chunk)
        assert total==int(file['size']) and p.read_bytes()[:5]==b'%PDF-'
        info.update(bytes=total,sha256=h.hexdigest(),complete=True)
except Exception as e:
    info.update(failure=repr(e),complete=False)
info['seconds']=time.perf_counter()-T
record.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in info.items() if k in ['status','bytes','failure','sha256','complete','seconds']},ensure_ascii=False))
