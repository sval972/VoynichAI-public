from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urljoin
import urllib.request,urllib.error,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/LR087_preregistration.json');verify_bindings(cfg['bindings'])
root=Path('data/raw/external_herbals/LR087_MediManus');root.mkdir(parents=True,exist_ok=False)
r=dict(requested_url=cfg['url'],started_utc=datetime.now(timezone.utc).isoformat(),attempt=1,role='DOCUMENTARY_STATIC_HTML_NO_PIXELS')
class Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self):self.n=0
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.n+=1
        if self.n>3:raise RuntimeError('Redirect cap')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
body=b''
try:
    try:response=urllib.request.build_opener(Redirects()).open(urllib.request.Request(cfg['url'],headers={'User-Agent':'VoynichAI-local-documentary-research/1.0','Accept':'text/html'}),timeout=60)
    except urllib.error.HTTPError as e:response=e
    with response:
        r.update(status=response.status,resolved_url=response.url,headers=dict(response.headers),mime=response.headers.get_content_type())
        if r['mime'] not in ('text/html','application/xhtml+xml'):raise ValueError('NON_HTML_BODY_NOT_READ')
        while len(body)<=5*1024*1024:
            chunk=response.read(min(65536,5*1024*1024+1-len(body)))
            if not chunk:break
            body+=chunk
        r['complete']=len(body)<=5*1024*1024
        r['charset']=response.headers.get_content_charset() or 'utf-8'
except Exception as e:r.update(error_type=type(e).__name__,error=str(e),complete=False)
if body:
    p=root/'body.bin';p.write_bytes(body);r.update(path=p.as_posix(),bytes=len(body),sha256=sha256(body).hexdigest())
r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(root/'receipt.json',r)
out=Path('results/LR087/v1');out.mkdir(parents=True,exist_ok=False)
class Anchors(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.anchors=[];self.active=None;self.bases=[];self.ignore=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag in ('script','style'):self.ignore+=1
        if tag=='base':self.bases.append(d)
        if tag=='a':
            if self.active is not None:raise ValueError('Nested anchor ambiguity')
            self.active=dict(index=len(self.anchors),attributes=d,text_chunks=[])
    def handle_data(self,data):
        if self.active is not None and not self.ignore:self.active['text_chunks'].append(data)
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.ignore=max(0,self.ignore-1)
        if tag=='a' and self.active is not None:
            self.active['text']=' '.join(''.join(self.active['text_chunks']).split());href=self.active['attributes'].get('href')
            self.active['resolved_href']=urljoin(r.get('resolved_url',cfg['url']),href) if href else None
            self.anchors.append(self.active);self.active=None
parsed=dict(parsed=False,anchors=[],base_elements=[],no_target_requests=True)
if r.get('complete') and r.get('status')==200:
    try:
        text=body.decode(r['charset'],errors='strict');p=Anchors();p.feed(text);p.close();assert p.active is None
        parsed.update(parsed=True,anchors=p.anchors,base_elements=p.bases,document_has_selected_greek=all(s in text for s in ['ἴρις','ἄκορον']))
    except Exception as e:parsed.update(parse_error_type=type(e).__name__,parse_error=str(e))
dump(out/'all_static_anchors.json',parsed)
selected=[x for x in parsed['anchors'] if x['text'] in ('f. 05r','Bibliothèque nationale de France, graecus 2180')]
dump(out/'selected_documentary_links.json',dict(selected=selected,base_elements=parsed['base_elements'],selection='Exact visible labels already documented in LR085; duplicates retained',image_endpoint_verified=False,rights_verified=False,images_requested=0))
print({k:v for k,v in r.items() if k not in ('headers',)});print(dict(parsed=parsed['parsed'],anchors=len(parsed['anchors']),selected=len(selected)))
