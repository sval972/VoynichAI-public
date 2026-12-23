from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);p=load('data/metadata/E557_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E557_request_binding.json');verify_bindings(b['bindings']);assert len(b['requests'])==b['max_logical_requests']==4
out=Path('literature/raw/E557/metadata_v1');out.mkdir(parents=True,exist_ok=False);result=Path('results/E557/request_summary.json');assert not result.exists();rows=[]
for request in b['requests']:
    identity=request['identity'];record=dict(identity=identity,URL=request['URL'],utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,metadata_only=True);part=out/(identity+'.partial');started=time.monotonic()
    class Redirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if newurl not in request['allowed_redirect_URLs']:raise ValueError('Redirect outside exact same-ID public metadata allowlist')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    try:
        req=urllib.request.Request(request['URL'],headers={'User-Agent':'VoynichAI bounded public metadata review','Accept-Encoding':'identity','Accept':'text/html'})
        try:response=urllib.request.build_opener(Redirect()).open(req,timeout=20)
        except urllib.error.HTTPError as error:response=error
        content=response.headers.get('Content-Type','').split(';')[0].strip().lower();record.update(HTTP_status=response.status,final_URL=response.geturl(),response_headers=dict(response.headers),content_type=content);dump(out/(identity+'_headers.json'),record);assert response.geturl() in request['allowed_redirect_URLs'] and content=='text/html'
        with response,part.open('xb') as file:
            count=0
            while True:
                if time.monotonic()-started>b['max_seconds_each']:raise TimeoutError('Metadata deadline')
                chunk=response.read(min(4096,b['max_bytes_each']-count+1))
                if not chunk:break
                if count+len(chunk)>b['max_bytes_each']:raise ValueError('Metadata cap, over-cap byte not saved')
                file.write(chunk);count+=len(chunk)
        final=out/(identity+'.body');part.rename(final);record.update(status='METADATA_RETAINED_NO_PAYLOAD',raw_path=final.as_posix(),bytes=final.stat().st_size,sha256=sha(final))
    except Exception as error:
        record.update(status='REFUSED_OR_UNAVAILABLE',error=dict(type=type(error).__name__,message=str(error)))
        if part.exists():record.update(partial_path=part.as_posix(),partial_bytes=part.stat().st_size,partial_SHA256=sha(part))
    record['seconds']=time.monotonic()-started;dump(out/(identity+'_receipt.json'),record);rows.append(record);print({k:record[k] for k in ['identity','status','HTTP_status','bytes','seconds'] if k in record},flush=True)
dump(result,dict(status='FOUR_LOGICAL_METADATA_ATTEMPTS_COMPLETE',requests=rows,no_native_payload=True))
