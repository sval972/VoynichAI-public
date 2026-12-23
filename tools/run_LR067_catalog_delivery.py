from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,urllib.parse,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR067_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR067/v1');out.mkdir(parents=True,exist_ok=False);raw=Path('literature/raw/LR067');raw.mkdir(exist_ok=False);start=time.monotonic();rows=[];url=p['url'];status='NOT_READY_SOURCE_ACCESS'
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(NoRedirect())
for n in range(p['max_requests']):
    parsed=urllib.parse.urlparse(url);assert parsed.scheme=='https' and parsed.hostname=='south-asian.bodleian.ox.ac.uk' and parsed.port in [None,443] and not parsed.username
    row=dict(request_index=n,url=url,started_utc=datetime.now(timezone.utc).isoformat(),method='GET',headers=None,http_status=None,exception=None,body_path=None,body_bytes=0,body_sha256=None,complete_body=False,content_admitted=False);response=None
    try:
        try:response=opener.open(urllib.request.Request(url,headers={'User-Agent':'VoynichAI local research metadata check','Accept':'text/html,application/xml,text/xml,text/plain','Accept-Encoding':'identity'}),timeout=min(p['socket_timeout'],max(1,p['max_seconds']-(time.monotonic()-start))))
        except urllib.error.HTTPError as error:response=error
        row['http_status']=response.code;row['headers']=list(response.headers.items());ctype=response.headers.get_content_type();row['content_type']=ctype
        if ctype not in ['text/html','application/xhtml+xml','application/xml','text/xml','text/plain']:row['refusal']='UNADMITTED_CONTENT_TYPE'
        else:
            body=response.read(p['max_body_bytes']+1);row['complete_body']=len(body)<=p['max_body_bytes'];body_path=raw/f'response_{n}.body';body_path.write_bytes(body);row.update(body_path=body_path.as_posix(),body_bytes=len(body),body_sha256=hashlib.sha256(body).hexdigest(),content_admitted=len(body)<=p['max_body_bytes'])
            if not row['complete_body']:row['refusal']='BODY_CAP'
    except (urllib.error.URLError,TimeoutError,OSError) as error:row['exception']=repr(error)
    finally:
        if response is not None:response.close()
    rows.append(row);dump(out/'request_receipts.json',rows)
    if row['http_status'] in [301,302,303,307,308] and not row['exception']:
        location=dict((k.lower(),v) for k,v in row['headers']).get('location');candidate=urllib.parse.urljoin(url,location or '');parsed=urllib.parse.urlparse(candidate)
        if location and parsed.scheme=='https' and parsed.hostname=='south-asian.bodleian.ox.ac.uk' and parsed.port in [None,443] and not parsed.username and time.monotonic()-start<p['max_seconds'] and n+1<p['max_requests']:url=candidate;continue
        row['redirect_refused_or_budget_exhausted']=True;dump(out/'request_receipts.json',rows)
    if row['http_status']==200 and row['content_admitted'] and not row['exception']:status='METADATA_RETRIEVED_REQUIRES_DOCUMENTARY_REVIEW'
    break
dump(out/'summary.json',dict(status=status,requests=len(rows),images=0,views=0,seconds=time.monotonic()-start,raw_HTTP_bytes=True,no_subordinate_or_script_execution=True));print(load(out/'summary.json'))
