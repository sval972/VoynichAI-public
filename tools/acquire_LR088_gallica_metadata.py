from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/LR088_preregistration.json');verify_bindings(cfg['bindings'])
root=Path('data/raw/external_herbals/LR088_Gallica');root.mkdir(parents=True,exist_ok=False);receipts=[]
class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.count=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1
        if self.count>3:raise RuntimeError('Redirect cap')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for index,url in enumerate(cfg['urls']):
    d=root/str(index);d.mkdir();body=b'';r=dict(index=index,requested_url=url,attempt=1,started_utc=datetime.now(timezone.utc).isoformat(),role='LINKED_VIEWER_HTML_METADATA_ONLY')
    try:
        try:response=urllib.request.build_opener(Redirects()).open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI-local-documentary-research/1.0','Accept':'text/html'}),timeout=60)
        except urllib.error.HTTPError as e:response=e
        with response:
            r.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),mime=response.headers.get_content_type(),charset=response.headers.get_content_charset() or 'utf-8')
            if r['mime'] not in ('text/html','application/xhtml+xml'):raise ValueError('NON_HTML_NOT_READ')
            while len(body)<=5*1024*1024:
                chunk=response.read(min(65536,5*1024*1024+1-len(body)))
                if not chunk:break
                body+=chunk
            r['complete']=len(body)<=5*1024*1024
    except Exception as e:r.update(error_type=type(e).__name__,error=str(e),complete=False)
    if body:
        p=d/'body.bin';p.write_bytes(body);r.update(path=p.as_posix(),bytes=len(body),sha256=sha256(body).hexdigest())
    r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(d/'receipt.json',r);receipts.append(r);print({k:v for k,v in r.items() if k!='headers'},flush=True)
dump(root/'acquisition.json',receipts)
