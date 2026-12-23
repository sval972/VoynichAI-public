from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,time,urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/E686_preregistration.json');verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E686_acquisition_code_freeze.json')['bindings']);out=Path('data/raw/external_herbals/E686_LJS62_f1r');out.mkdir(parents=True,exist_ok=False);p=out/'received_body.bin';r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=cfg['master_url'],attempt=1,complete=False,role=cfg['source_work_role']);start=time.monotonic();total=0;digest=sha256();hops=[]
class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        hops.append(dict(url=req.full_url,status=code,headers=dict(headers),next_url=newurl))
        if len(hops)>3:raise RuntimeError('Redirect limit')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
    response=urllib.request.build_opener(Redirects()).open(urllib.request.Request(cfg['master_url'],headers={'User-Agent':'VoynichAI-local-research/1.0'}),timeout=60)
    with response,p.open('xb') as handle:
        r.update(status=response.status,resolved_url=response.url,headers=dict(response.headers));assert response.status==200
        while True:
            if Path(cfg['stop_marker']).exists():r['stop_reason']='STOP_MARKER';break
            if time.monotonic()-start>=cfg['total_seconds']:r['stop_reason']='TIME_LIMIT';break
            data=response.read(min(1024*1024,cfg['max_download_bytes']-total+1))
            if not data:r['complete']=True;break
            handle.write(data);digest.update(data);total+=len(data)
            if total>cfg['max_download_bytes']:r['stop_reason']='BYTE_LIMIT';break
            if total%(8*1024*1024)==0:handle.flush();print(dict(received_bytes=total),flush=True)
        handle.flush()
    if r['complete'] and 'Content-Length' in r['headers']:
        if total!=int(r['headers']['Content-Length']):r.update(complete=False,stop_reason='CONTENT_LENGTH_MISMATCH')
except Exception as e:r.update(error_type=type(e).__name__,error=str(e))
r.update(bytes=total,sha256=digest.hexdigest(),path=p.as_posix() if p.exists() else None,seconds=time.monotonic()-start,redirects=hops);dump(out/'receipt.json',r);print({k:v for k,v in r.items() if k!='headers'},flush=True)
