from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
import sys,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.LR044_illustration_routes import routes
reg=load('data/metadata/LR044_scope_registration.json');verify_bindings(reg['bindings']);start=time.perf_counter();r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_LR044_illustration_routes'));assert r.wasSuccessful() and r.testsRun==6;R=Path('results/LR044/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=6,failures=0,errors=0));body=b'';status=None;headers={};error=None
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
req=Request(reg['url'],headers={'User-Agent':'VoynichAI personal research source preservation','Accept':'text/html'})
try:
    try:response=build_opener(NoRedirect()).open(req,timeout=reg['timeout_seconds'])
    except HTTPError as e:response=e
    with response:
        status=response.code;headers={k:response.headers[k] for k in ['Content-Type','Content-Length','Date','Last-Modified','Location'] if k in response.headers};body=response.read(reg['body_cap']+1)
except (URLError,TimeoutError,OSError) as e:error=type(e).__name__+': '+str(e)
p=Path('literature/raw/LR044_guide_metadata_response.html');assert not p.exists();p.write_bytes(body);within=len(body)<=reg['body_cap'];ready=status==200 and within and error is None
try:decoded=body.decode('utf8') if ready else None
except UnicodeDecodeError:decoded=None;error='UTF8 decoding failed; source bytes preserved';ready=False
selection=routes(decoded,reg['url']) if ready else dict(all_img_tags=[],selected=[],source_adjacency_not_depicted_content=True)
dump(R/'http_receipt.json',dict(fetched_utc=datetime.now(timezone.utc).isoformat(),url=reg['url'],requests=1,redirects_followed=0,status=status,selected_public_headers=headers,body_path=p.as_posix(),body_sha256=sha(p),body_bytes=len(body),within_body_cap=within,utf8_decoded=ready,error=error,image_requests=0,views=0,seconds=time.perf_counter()-start));dump(R/'illustration_routes.json',selection);dump(R/'predictions.json',dict(D1='PASS' if len(selection['selected'])==2 else 'NOT_READY',D2='PENDING_INDEPENDENT',D3='NOT_READY'));print(dict(http_status=status,body_bytes=len(body),image_tags=len(selection['all_img_tags']),selected=[dict(purpose=s['purpose'],url=s['url'],image_index=s['image_index']) for s in selection['selected']],error=error))
