from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
p=load('data/metadata/E547_preregistration.json');verify_bindings(p['bindings']);assert load('data/metadata/folio_split.json')['f1']['split']=='train';out=Path('results/E547/primary_source');out.mkdir(parents=True,exist_ok=False);raw=Path('data/images/E547');raw.mkdir(parents=True,exist_ok=False);path=raw/'f1r_primary_original.jpg';url=p['primary_URL'];start=time.monotonic();record=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,manual_views=0,role='ORIGINAL_TRAIN_f1_by_pinned_Yale_manifest')
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not resource_allowed(url,newurl):raise ValueError('Crossresource redirect refused')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
    req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI exact TRAIN primary-source frame comparison','Accept-Encoding':'identity'})
    try:response=urllib.request.build_opener(Redirect()).open(req,timeout=30)
    except urllib.error.HTTPError as error:response=error
    record.update(status=response.status,headers=dict(response.headers));dump(out/'request_headers.json',record);assert response.status==200
    with response,path.open('xb') as file:copy_body(response,file,33554432,start+60)
    record.update(raw_path=path.as_posix(),bytes=path.stat().st_size,sha256=sha(path))
    with Image.open(path) as image:record.update(format=image.format,width=image.width,height=image.height,mode=image.mode,orientation=image.getexif().get(274))
    record['metadata_ready']=record['format']=='JPEG' and [record['width'],record['height']]==p['dimensions'] and record['mode']=='RGB' and record['orientation'] in [None,1]
except Exception as failure:
    record.update(error=dict(type=type(failure).__name__,message=str(failure)),metadata_ready=False)
    if path.exists():record.update(raw_path=path.as_posix(),bytes=path.stat().st_size,sha256=sha(path))
record['seconds']=time.monotonic()-start;dump(out/'primary_source_receipt.json',record)
