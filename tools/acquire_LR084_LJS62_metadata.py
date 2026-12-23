from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from urllib.parse import urljoin
import sys,urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/LR084_metadata_delivery_freeze.json');verify_bindings(cfg['bindings']);out=Path('data/raw/external_herbals/LR084_LJS62');out.mkdir(parents=True,exist_ok=False);rows=[]
class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>3:raise RuntimeError('Redirect limit')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for name,url in cfg['selected_urls'].items():
    d=out/name;d.mkdir();r=dict(name=name,requested_url=url,utc=datetime.now(timezone.utc).isoformat(),attempt=1,role='EXTERNAL_HERBAL_DOCUMENTARY_METADATA_ONLY')
    try:
        response=urllib.request.build_opener(Redirects()).open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI-local-research/1.0'}),timeout=60)
        with response:body=response.read(5*1024*1024+1);r.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),complete=len(body)<=5*1024*1024)
        p=d/'body.bin';p.write_bytes(body);r.update(path=p.as_posix(),bytes=len(body),sha256=sha256(body).hexdigest())
    except Exception as e:r.update(error_type=type(e).__name__,error=str(e),complete=False)
    dump(d/'receipt.json',r);rows.append(r);print({k:v for k,v in r.items() if k!='headers'},flush=True)
dump(out/'acquisition.json',rows)
