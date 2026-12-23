"""One ordinary public metadata retry; no authentication or alternate protected route."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import urlopen,Request
from hashlib import sha256
import json
O=Path('literature/raw/LR025');p=O/'08_archive_metadata_http.json';record=O/'08_archive_metadata_request.json'
assert not p.exists() and not record.exists()
url='https://archive.org/metadata/b31362679'
info=dict(url=url,method='GET',ordinary_public_retry_of_failed_web_open=True,retrieval_number=7,started_utc=datetime.now(timezone.utc).isoformat(),maximum_bytes=2*2**20)
try:
    with urlopen(Request(url,headers={'User-Agent':'VoynichAI research/1.0'}),timeout=30) as response:
        body=response.read(2*2**20+1);assert len(body)<=2*2**20
        p.write_bytes(body)
        info.update(status=response.status,received_url=response.url,bytes=len(body),sha256=sha256(body).hexdigest(),headers=dict(response.headers))
    data=json.loads(body);assert data.get('metadata',{}).get('identifier')=='b31362679'
    info['metadata']=data['metadata']
    info['pdf_files']=[{k:f.get(k) for k in ['name','size','format','source','private']} for f in data.get('files',[]) if f.get('name','').lower().endswith('.pdf')]
except Exception as e:
    info['failure']=repr(e)
record.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in info.items() if k in ['status','bytes','failure','metadata','pdf_files']},ensure_ascii=False))
