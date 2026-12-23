from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import sys,urllib.request,urllib.error,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E593_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E593/v1');out.mkdir(parents=True,exist_ok=False);raw=Path('literature/raw/E593');raw.mkdir(exist_ok=False);rows=[]
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if urlsplit(newurl).netloc!=urlsplit(req.full_url).netloc or urlsplit(newurl).path!=urlsplit(req.full_url).path:raise ValueError('Different service resource redirect refused')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for source in p['sources']:
    i=source['source_index'];body=bytearray();r=dict(source=source,started_utc=datetime.now(timezone.utc).isoformat(),info=None)
    try:
        try:response=urllib.request.build_opener(Redirect()).open(urllib.request.Request(source['info_url'],headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}),timeout=30)
        except urllib.error.HTTPError as error:response=error
        with response:
            r.update(http_status=response.status,final_url=response.geturl(),headers=dict(response.headers));complete=False
            while len(body)<p['metadata_cap']:
                chunk=response.read(min(65536,p['metadata_cap']-len(body)))
                if not chunk:complete=True;break
                body.extend(chunk)
            r['status']='COMPLETE' if complete and response.status==200 else 'HTTP_ERROR' if response.status!=200 else 'CAPPED'
        if r['status']=='COMPLETE':r['info']=json.loads(body)
    except Exception as error:r.update(error=dict(type=type(error).__name__,message=str(error)))
    path=raw/f'case_{i}_info.json.body';path.write_bytes(body);r.update(path=path.as_posix(),bytes=len(body),sha256=sha(path));dump(out/f'case_{i}_service_receipt.json',r);rows.append(r);print(dict(source=i,status=r.get('status'),bytes=r['bytes']),flush=True)
dump(out/'service_summary.json',dict(rows=rows,image_requests=0,no_manual_views=True))
