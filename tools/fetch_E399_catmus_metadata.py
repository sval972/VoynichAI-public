from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E399_preregistration.json');verify_bindings(reg['bindings'])
R=Path('results/E399/v1');assert not R.exists();R.mkdir(parents=True)
raw=Path('literature/raw/E399');assert not raw.exists();raw.mkdir()
urls=[reg['readme_url'],'https://huggingface.co/datasets/CATMuS/medieval/blob/main/train/'+reg['source_file']]
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
receipts=[];start=time.perf_counter()
for i,url in enumerate(urls):
    status=None;body=b'';headers={};error=None
    try:
        try:r=build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'VoynichAI personal research source preservation'}),timeout=reg['timeout_seconds'])
        except HTTPError as e:r=e
        with r:
            status=r.code;headers={k:r.headers[k] for k in ['Content-Type','Content-Length','Date','Last-Modified','Location','ETag','X-Repo-Commit'] if k in r.headers}
            body=r.read(reg['metadata_body_cap']+1)
    except (URLError,TimeoutError,OSError) as e:error=type(e).__name__+': '+str(e)
    p=raw/('metadata_response_'+str(i)+'.bin');p.write_bytes(body)
    receipts.append(dict(url=url,status=status,public_headers=headers,body_path=p.as_posix(),body_bytes=len(body),sha256=sha(p),within_body_cap=len(body)<=reg['metadata_body_cap'],error=error))
dump(R/'metadata_receipts.json',dict(fetched_utc=datetime.now(timezone.utc).isoformat(),requests=2,redirects_followed=0,receipts=receipts,dataset_downloads=0,label_reads=0,image_views=0,seconds=time.perf_counter()-start))
print(dict(receipts=[dict(status=r['status'],bytes=r['body_bytes'],error=r['error'],public_headers=r['public_headers']) for r in receipts],dataset_downloads=0,label_reads=0))
