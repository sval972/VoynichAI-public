from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.parse import urljoin
import sys,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR064_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR064/v1');out.mkdir(parents=True,exist_ok=False);raw=Path('literature/raw/LR064');raw.mkdir(exist_ok=False)
class Scripts(HTMLParser):
    def __init__(self):super().__init__();self.scripts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script' and a.get('type')=='module' and a.get('src'):self.scripts.append(a['src'])
routes=[]
for i in range(2):
    parser=Scripts();parser.feed(Path(f'literature/raw/LR063/case_{i}_html.body').read_text(encoding='utf8'));urls=[urljoin('https://digital.bodleian.ox.ac.uk/',s) for s in parser.scripts];assert urls==[p['url']];routes.append(urls)
body=bytearray();receipt=dict(url=p['url'],started_utc=datetime.now(timezone.utc).isoformat(),cap_bytes=p['max_bytes'])
try:
    try:response=urllib.request.urlopen(urllib.request.Request(p['url'],headers={'User-Agent':'Mozilla/5.0','Accept':'application/javascript,text/javascript;q=0.9,*/*;q=0.1'}),timeout=30)
    except urllib.error.HTTPError as error:response=error
    with response:
        receipt.update(http_status=response.status,final_url=response.geturl(),headers=dict(response.headers));complete=False
        while len(body)<p['max_bytes']:
            chunk=response.read(min(65536,p['max_bytes']-len(body)))
            if not chunk:complete=True;break
            body.extend(chunk)
        receipt['status']='COMPLETE' if complete and response.status==200 else 'HTTP_ERROR' if response.status!=200 else 'CAPPED'
except Exception as error:receipt.update(status='REQUEST_ERROR',error_type=type(error).__name__,error=str(error))
target=raw/'viewer_module.body';target.write_bytes(body);receipt.update(body_path=target.as_posix(),bytes=len(body),sha256=sha(target),finished_utc=datetime.now(timezone.utc).isoformat());dump(out/'receipt.json',receipt);dump(out/'summary.json',dict(status='MODULE_SOURCE_ACQUISITION_COMPLETE',old_html_module_routes=routes,receipt=receipt,image_requests=0,script_execution=False));print(dict(status=receipt['status'],bytes=len(body)))
