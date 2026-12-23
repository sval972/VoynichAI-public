from pathlib import Path
import sys,time,urllib.request,urllib.error,urllib.parse,ssl
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR078_raw_metadata_request_freeze.json');verify_bindings(p['bindings']);out=Path('literature/raw/LR078/version_metadata_fetch');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();url=p['advertised_url'];hops=[];total=0;state='NOT_READY';reason='HOP_CAP'
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
for i in range(p['max_HTTP_GET_hops']):
    if time.monotonic()-start>=p['max_seconds']:reason='TOTAL_TIME_CAP';break
    row=dict(url=url,started_utc=datetime.now(timezone.utc).isoformat(),status=None,headers=None,error=None);body=out/('hop_'+str(i)+'.body')
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI local scholarly source review','Accept':'text/plain,*/*;q=0.1'})
        try:response=opener.open(req,timeout=min(15,p['max_seconds']-(time.monotonic()-start)))
        except urllib.error.HTTPError as e:response=e
        row['status']=response.code;row['headers']=dict(response.headers.items());capped=False
        with response,body.open('xb') as target:
            while True:
                chunk=response.read(min(65536,p['max_bytes']-total+1))
                if not chunk:break
                target.write(chunk);total+=len(chunk)
                if total>p['max_bytes']:capped=True;reason='BODY_SIZE_CAP';break
                if time.monotonic()-start>=p['max_seconds']:capped=True;reason='TOTAL_TIME_CAP';break
        row.update(body=body.as_posix(),bytes=body.stat().st_size,sha256=sha(body),capped=capped);hops.append(row)
        if capped:break
        if row['status'] in [301,302,303,307,308]:
            nxt=urllib.parse.urljoin(url,response.headers.get('Location') or '');parsed=urllib.parse.urlsplit(nxt)
            if parsed.scheme!='https' or parsed.hostname not in p['allowed_redirect_hosts'] or parsed.username or parsed.password or Path(parsed.path).name!=p['exact_filename']:reason='REDIRECT_OUTSIDE_EXACT_SOURCE_ROUTE';break
            url=nxt;continue
        if row['status']==200:
            length=response.headers.get('Content-Length')
            if length is not None and int(length)!=body.stat().st_size:reason='CONTENT_LENGTH_MISMATCH';break
            state='COMPLETE_METADATA_BODY';reason=None
        else:reason='HTTP_STATUS_'+str(row['status'])
        break
    except Exception as e:row['error']=dict(type=type(e).__name__,message=str(e));hops.append(row);reason='REQUEST_ERROR';break
dump(Path('results/LR078_raw_metadata_fetch.json'),dict(status=state,reason=reason,logical_fetches=1,HTTP_GET_hops=len(hops),hops=hops,bytes=total,corpus_role='CANDIDATE_NOT_FITTING',no_corpus_admission=True,seconds=time.monotonic()-start));print(dict(status=state,reason=reason,bytes=total))
