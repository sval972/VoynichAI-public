from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from hashlib import sha256
import sys,time,shutil
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
start=time.perf_counter();p=load('data/metadata/E721_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E721_'+n+'.json')['bindings'])
selection=load('results/E721/v1/source_selection.json');uri=selection['image_uri'];out=Path('results/E721/v1');dest=out/'acquisition_receipt.json';assert not dest.exists()
raw=Path('data/raw/native_images/E721');assert not raw.exists();raw.mkdir(parents=True)
body=raw/'response_body.bin';receipt=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=uri,get_attempts=1,redirects_allowed=False,views=0,image_admitted=False,raw_path=body.as_posix(),errors=[])
response=None
try:
    req=Request(uri,headers={'User-Agent':'VoynichAI-local-research/1.0','Accept':'image/jpeg','Accept-Encoding':'identity'})
    try:response=build_opener(NoRedirect()).open(req,timeout=p['timeout_seconds'])
    except HTTPError as error:response=error
    with response:
        receipt.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
        length=response.headers.get('Content-Length');length=int(length) if length is not None else None
        stream=retain_http_entity(response,body,byte_cap=p['byte_cap'],expected_length=length);receipt['stream']=stream
        assert receipt['status']==200 and receipt['resolved_url']==uri
        assert stream['complete'] and response.headers.get_content_type()=='image/jpeg'
    receipt.update(body_bytes=body.stat().st_size,body_sha256=sha(body))
    with Image.open(body) as im:assert im.format=='JPEG';size=list(im.size);assert size==selection['expected_dimensions'];im.verify()
    with Image.open(body) as im:
        assert im.width*im.height<=p['pixel_cap'];im.load();receipt.update(actual_dimensions=list(im.size),mode=im.mode,pixel_sha256=sha256(im.tobytes()).hexdigest())
    verified=out/'source_verified.jpg';assert not verified.exists();shutil.copyfile(body,verified)
    receipt.update(image_admitted=True,verified_image_path=verified.as_posix())
except Exception as error:
    receipt['errors'].append(type(error).__name__+': '+str(error));dump(raw/'outer_exception_graph.json',exception_graph(error))
    if body.exists():receipt.update(body_bytes=body.stat().st_size,body_sha256=sha(body))
receipt['seconds']=time.perf_counter()-start;dump(dest,receipt);assert receipt['seconds']<p['phase_seconds']
print({k:receipt.get(k) for k in ('status','body_bytes','actual_dimensions','image_admitted','errors','seconds')})
if not receipt['image_admitted']:raise SystemExit(2)
