from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import urllib.request,urllib.error,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/LR092_file_selection_freeze.json');verify_bindings(cfg['bindings']);root=Path('data/raw/external_methods/LR092/files');root.mkdir(parents=True,exist_ok=False);receipts=[]
class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>3:raise RuntimeError('Redirect cap')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for choice in cfg['files']:
    folder=root/choice['path'];folder.mkdir(parents=True);body=b'';r=dict(name=choice['path'],requested_url=choice['url'],commit=cfg['commit'],attempt=1,started_utc=datetime.now(timezone.utc).isoformat(),role='INERT_PRIMARY_METHOD_SOURCE_NOT_EXECUTED')
    try:
        try:response=urllib.request.build_opener(Redirects()).open(urllib.request.Request(choice['url'],headers={'User-Agent':'VoynichAI-local-read-only-research/1.0'}),timeout=60)
        except urllib.error.HTTPError as e:response=e
        with response:
            r.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),mime=response.headers.get_content_type())
            if not r['mime'].startswith('text/'):raise ValueError('Nontextbody notread')
            while len(body)<=262144:
                chunk=response.read(min(65536,262145-len(body)))
                if not chunk:break
                body+=chunk
            r['complete']=len(body)<=262144
    except Exception as e:r.update(error_type=type(e).__name__,error=str(e),complete=False)
    if body:
        p=folder/'body.bin';p.write_bytes(body);r.update(path=p.as_posix(),bytes=len(body),sha256=sha256(body).hexdigest())
    r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(folder/'receipt.json',r);receipts.append(r);print({k:v for k,v in r.items() if k!='headers'},flush=True)
dump(root/'acquisition.json',receipts)
