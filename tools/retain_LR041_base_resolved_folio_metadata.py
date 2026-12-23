from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,urlunsplit
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
import hashlib,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load,sha
class Document(HTMLParser):
    def __init__(self):super().__init__();self.base=None;self.links=[];self.current=None;self.images=[];self.text=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='base' and self.base is None:self.base=a.get('href')
        if t=='a':self.current=dict(href=a.get('href'),text='')
        if t=='img':self.images.append(a)
    def handle_data(self,d):
        self.text.append(d)
        if self.current is not None:self.current['text']+=d
    def handle_endtag(self,t):
        if t=='a' and self.current is not None:self.links.append(self.current);self.current=None
source=Path('literature/raw/LR041/advertised_thumbnail_metadata.html');meta1=load('literature/raw/LR041/advertised_thumbnail_metadata_request.json');assert sha(source)==meta1['sha256']
doc=Document();doc.feed(source.read_text(encoding='utf8'));links=[a for a in doc.links if a['text'].strip()=='M.873 fol. 1r'];assert len(links)==1 and doc.base
resolved=urljoin(urljoin(meta1['final_url'],doc.base),links[0]['href']);parts=urlsplit(resolved);assert parts.hostname=='ica.themorgan.org' and parts.scheme in ('http','https')
url=urlunsplit(('https',parts.netloc,parts.path,parts.query,parts.fragment)) # TLS upgrade only, source-derived path unchanged.
out=Path('literature/raw/LR041');p=out/'first_folio_metadata.html';assert not p.exists()
meta=dict(requested_utc=datetime.now(timezone.utc).isoformat(),ordinary_metadata_request=2,requested_url=url,source_html_sha256=sha(source),document_base_href=doc.base,literal_anchor_href=links[0]['href'],base_resolved_url=resolved,tls_upgrade_only=True,prior_naive_resolution_not_changed=True,image_requests=0,retries=0)
try:
    with urlopen(Request(url,headers={'User-Agent':'VoynichAI source-readiness research'}),timeout=30) as r:
        meta.update(status=r.status,final_url=r.url,content_type=r.headers.get_content_type());data=r.read(2**20+1);assert len(data)<=2**20
    assert meta['content_type']=='text/html';p.write_bytes(data);meta.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    page=Document();page.feed(data.decode('utf8'));meta.update(images_advertised_not_requested=page.images,links=page.links,text_file='literature/raw/LR041/first_folio_extracted_text.txt')
    (out/'first_folio_extracted_text.txt').write_text('\n'.join(s.strip() for s in page.text if s.strip()),encoding='utf8')
except (HTTPError,URLError) as e:meta.update(failure_type=type(e).__name__,failure=str(e),status=getattr(e,'code',None))
dump(out/'first_folio_metadata_request.json',meta);print({k:meta.get(k) for k in ('status','failure','final_url','bytes','image_requests')})
