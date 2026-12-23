from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,json,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
out=Path('data/raw/external_herbals/LR083_catalogues');out.mkdir(parents=True,exist_ok=False)
urls=[('collection','https://openn.library.upenn.edu/html/0001.html'),('ljs46','https://openn.library.upenn.edu/Data/0001/html/ljs46.html')]
rows=[]
class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>3:raise RuntimeError('Redirect limit')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for name,url in urls:
    root=out/name;root.mkdir();record=dict(name=name,requested_url=url,utc=datetime.now(timezone.utc).isoformat(),role='EXTERNAL_HERBAL_DOCUMENTARY_METADATA_ONLY',attempt=1)
    try:
        opener=urllib.request.build_opener(Redirects());response=opener.open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI-local-research/1.0'}),timeout=60)
        with response:
            body=response.read(5*1024*1024+1);record.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),complete=len(body)<=5*1024*1024)
        path=root/'body.bin';path.write_bytes(body);record.update(path=path.as_posix(),bytes=len(body),sha256=sha256(body).hexdigest())
    except Exception as e:record.update(error_type=type(e).__name__,error=str(e),complete=False)
    dump(root/'receipt.json',record);rows.append(record);print({k:v for k,v in record.items() if k!='headers'},flush=True)
dump(out/'acquisition.json',rows)
