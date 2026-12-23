from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,ssl,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR078_version_page_request_freeze.json');verify_bindings(p['bindings']);out=Path('literature/raw/LR078/version_page_fetch');out.mkdir(exist_ok=False);start=time.monotonic()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
r=dict(url=p['url'],started_utc=datetime.now(timezone.utc).isoformat(),status=None,headers=None,state='REQUEST_ERROR',error=None)
body=out/'body.html'
try:
    req=urllib.request.Request(p['url'],headers={'User-Agent':'VoynichAI local scholarly source review','Accept':'text/html'})
    try:response=opener.open(req,timeout=15)
    except urllib.error.HTTPError as e:response=e
    r.update(status=response.code,headers=dict(response.headers.items()))
    with response,body.open('xb') as f:
        while True:
            chunk=response.read(min(65536,p['max_bytes']-f.tell()+1))
            if not chunk:break
            f.write(chunk)
            if f.tell()>p['max_bytes'] or time.monotonic()-start>=p['max_seconds']:
                r['state']='CENSORED';break
        else:raise AssertionError('Unreachable')
    if r['state']!='CENSORED':r['state']='COMPLETE_HTTP_BODY'
except Exception as e:r['error']=dict(type=type(e).__name__,message=str(e))
if body.exists():r.update(body=body.as_posix(),bytes=body.stat().st_size,sha256=sha(body))
r['seconds']=time.monotonic()-start;dump(Path('results/LR078_version_page_fetch.json'),r);print({k:r[k] for k in ['status','state','seconds','error']})
