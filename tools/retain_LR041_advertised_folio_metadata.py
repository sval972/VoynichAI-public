from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import urljoin
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
class Links(HTMLParser):
    def __init__(self):super().__init__();self.rows=[];self.current=None
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.current=dict(href=dict(attrs).get('href'),text='')
    def handle_data(self,text):
        if self.current is not None:self.current['text']+=text
    def handle_endtag(self,tag):
        if tag=='a' and self.current is not None:self.rows.append(self.current);self.current=None
url='https://ica.themorgan.org/manuscript/thumbs/159345';out=Path('literature/raw/LR041');out.mkdir(exist_ok=True)
p=out/'advertised_thumbnail_metadata.html';assert not p.exists()
meta=dict(requested_utc=datetime.now(timezone.utc).isoformat(),requested_url=url,ordinary_metadata_request=1,image_requests=0,retries=0)
try:
    with urlopen(Request(url,headers={'User-Agent':'VoynichAI source-readiness research'}),timeout=30) as r:
        meta.update(status=r.status,final_url=r.url,headers=dict(r.headers),content_type=r.headers.get_content_type());data=r.read(2**20+1);assert len(data)<=2**20
    assert meta['content_type']=='text/html';p.write_bytes(data);meta.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    parser=Links();parser.feed(data.decode('utf-8'));links=[dict(**a,resolved_url=urljoin(meta['final_url'],a['href'])) for a in parser.rows if a['href'] and a['text'].strip()=='M.873 fol. 1r'];meta['first_advertised_folio_links']=links
except (HTTPError,URLError) as e:meta.update(failure_type=type(e).__name__,failure=str(e));meta['status']=getattr(e,'code',None)
dump(out/'advertised_thumbnail_metadata_request.json',meta);print({k:meta.get(k) for k in ('status','failure','content_type','first_advertised_folio_links')})
