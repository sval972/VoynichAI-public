from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,time,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
start=time.perf_counter();p=load('data/metadata/LR102_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/LR102_'+n+'.json')['bindings'])
out=Path('results/LR102/v1');assert not out.exists();out.mkdir(parents=True)
raw=Path('data/raw/external_methods/LR102');assert not raw.exists();raw.mkdir(parents=True);body=raw/'response_body.bin'
r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=p['url'],get_attempts=1,redirects_allowed=False,body_path=body.as_posix(),PDF_admitted=False,body_read_as_article=False,errors=[])
try:
    request=Request(p['url'],headers={'User-Agent':'VoynichAI local primary-methods research','Accept':'application/pdf','Accept-Encoding':'identity'})
    try:response=build_opener(NoRedirect()).open(request,timeout=p['timeout_seconds'])
    except HTTPError as e:response=e
    with response:
        r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()))
        length=response.headers.get('Content-Length');length=int(length) if length is not None else None
        r['stream']=retain_http_entity(response,body,byte_cap=p['byte_cap'],expected_length=length)
        assert r['status']==200 and r['resolved_url']==p['url'] and r['stream']['complete']
        assert response.headers.get_content_type() in ('application/pdf','application/octet-stream')
    assert body.read_bytes()[:5]==b'%PDF-'
    pdf=Path('literature/raw/LR102/tagger_author_v1.pdf');pdf.parent.mkdir(parents=True,exist_ok=True);assert not pdf.exists();shutil.copyfile(body,pdf)
    r.update(PDF_admitted=True,PDF_path=pdf.as_posix(),PDF_sha256=sha(pdf),body_bytes=body.stat().st_size,body_sha256=sha(body))
except Exception as error:
    r['errors'].append(type(error).__name__+': '+str(error));dump(raw/'outer_exception_graph.json',exception_graph(error))
    if body.exists():r.update(body_bytes=body.stat().st_size,body_sha256=sha(body))
r['seconds']=time.perf_counter()-start;dump(out/'acquisition_receipt.json',r)
if r['PDF_admitted']:
    paths=[q.as_posix() for root in (raw,out,Path('literature/raw/LR102')) for q in root.rglob('*') if q.is_file()]
    dest=Path('data/metadata/LR102_source_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_article_content_review=True,bindings={path:sha(path) for path in paths}))
print({key:r.get(key) for key in ('status','PDF_admitted','body_bytes','errors','seconds')})
if not r['PDF_admitted']:raise SystemExit(2)
