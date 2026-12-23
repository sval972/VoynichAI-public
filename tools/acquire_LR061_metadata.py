from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import copy_body
p=load('data/metadata/LR061_metadata_request_binding.json');verify_bindings(p['bindings']);out=Path('literature/raw/LR061/ordinary_metadata_v1');out.mkdir(parents=True,exist_ok=False);rows=[]
for request in p['requests']:
    identity=request['identity'];record=dict(identity=identity,URL=request['URL'],utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,public_metadata_only=True);part=out/(identity+'.partial');started=time.monotonic()
    class Redirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if newurl not in request['allowed_redirect_URLs']:raise ValueError('Redirect outside exact public metadata allowlist; no login')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    try:
        req=urllib.request.Request(request['URL'],headers={'User-Agent':'VoynichAI bounded public metadata readiness review','Accept-Encoding':'identity','Accept':'text/html, application/json, application/linkset+json, text/plain'})
        try:response=urllib.request.build_opener(Redirect()).open(req,timeout=30)
        except urllib.error.HTTPError as error:response=error
        content=response.headers.get('Content-Type','').split(';')[0].strip().lower();record.update(HTTP_status=response.status,final_URL=response.geturl(),response_headers=dict(response.headers),content_type=content);dump(out/(identity+'_headers.json'),record);assert response.geturl() in request['allowed_redirect_URLs'];assert content in ['text/html','text/plain','application/json'] or content.endswith('+json')
        with response,part.open('xb') as file:copy_body(response,file,p['max_body_bytes'],started+p['max_seconds_each'])
        final=out/(identity+'.body');part.rename(final);record.update(status='METADATA_BODY_RETAINED_NOT_DATA_PAYLOAD',raw_path=final.as_posix(),bytes=final.stat().st_size,sha256=sha(final))
    except Exception as error:
        record.update(status='METADATA_REQUEST_REFUSED_OR_UNAVAILABLE',error=dict(type=type(error).__name__,message=str(error)))
        if part.exists():record.update(partial_path=part.as_posix(),partial_bytes=part.stat().st_size,partial_SHA256=sha(part))
    record['seconds']=time.monotonic()-started;dump(out/(identity+'_receipt.json'),record);rows.append(record);print({k:record[k] for k in ['identity','status','HTTP_status','bytes','seconds'] if k in record},flush=True)
target=Path('results/LR061/ordinary_metadata_request_summary.json');assert not target.exists();dump(target,dict(status='COMPLETE_TWO_BOUNDED_METADATA_ATTEMPTS',requests=rows,no_native_image_PDF_archive_or_annotation_payload=True,source_availability_not_established_by_HTTP_alone=True))
