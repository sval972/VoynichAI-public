"""Finite exact primary-grammar HTML fetch; never follows corpus or other paths."""
import sys,json,time,hashlib,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
URL='https://www.ic.unicamp.br/~stolfi/voynich/00-EXPORT/00-06-07-word-grammar/'
def save(p,x):
    dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise urllib.error.HTTPError(req.full_url,code,'unfollowed source/path redirect',headers,fp)
n=int(sys.argv[1]);reg=json.loads((R/'data/metadata/E1148_preregistration.json').read_text());assert n in (1,2) and not (R/'results/E1148/source_received.json').exists();history=json.loads((R/'data/metadata/E1148_grammar_document_source_history.json').read_text());assert history['metadata_only']
if n==2:
    previous=json.loads((R/'results/E1148/acquisition/attempt1_result.json').read_text());assert not previous['success'] and previous['retry_eligible']
folder=f'results/E1148/acquisition/attempt{n}';save(folder+'_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),url=URL,attempt=n,entity_cap=reg['entity_cap'],timeout=reg['request_seconds'],before_raw_GET=True));start=time.monotonic();body=bytearray();headers={};error=None;success=False;retry=False
try:
    with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(URL,headers={'User-Agent':'VoynichAI local research source preservation'}),timeout=reg['request_seconds']) as response:
        assert response.geturl()==URL;headers=dict(response.headers.items());declared=response.headers.get('Content-Length');declared=int(declared) if declared else None
        if declared is not None and declared>reg['entity_cap']:raise ValueError('Declaredsourcecap')
        while True:
            if time.monotonic()-start>reg['request_seconds']:raise TimeoutError('30secondattemptcap')
            remaining=reg['entity_cap']-len(body)
            if not remaining:raise ValueError('Sourcecap withoutcertifiedEOF')
            b=response.read(min(65536,remaining))
            if not b:break
            body.extend(b)
        assert declared is None or declared==len(body)
    assert time.monotonic()-start<=reg['request_seconds'];p='literature/raw/E1148/source_document_original.html';dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:f.write(body)
    save('results/E1148/source_received.json',dict(url=URL,path=p,bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),headers=headers,attempt=n,utc=datetime.now(timezone.utc).isoformat(),rawentity_semantics_not_yet_read=True));success=True
except BaseException as e:
    error=dict(type=type(e).__name__,message=str(e));retry=not body and isinstance(e,(urllib.error.URLError,TimeoutError,ConnectionError)) and not isinstance(e,urllib.error.HTTPError)
    if isinstance(e,urllib.error.HTTPError):error.update(status=e.code,headers=dict(e.headers.items()) if e.headers else {})
    if body:
        dest=R/f'literature/raw/E1148/attempt{n}_original_partial.bin';dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('xb') as f:f.write(body)
save(folder+'_result.json',dict(success=success,retry_eligible=retry,url=URL,attempt=n,seconds=time.monotonic()-start,bytes_read=len(body),sha256=hashlib.sha256(body).hexdigest(),headers=headers,error=error));print('E1148attempt',n,'success',success,'bytes',len(body),'error',error,flush=True)
if not success:raise SystemExit(2)
