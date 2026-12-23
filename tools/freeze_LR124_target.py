from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit,parse_qs
import json,hashlib,re
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
source='literature/notes/LR124/03_literal_PDF_result.json';s=load(source)['result']
m=re.search(r'L0: Failed to fetch (https://\S+): Cache miss',s);assert m
url=m[1];u=urlsplit(url);q=parse_qs(u.query)
assert u.scheme=='https' and u.hostname=='books.google.com' and u.path.endswith('.pdf') and q['id']==['rEEJAAAAQAAJ'] and q['output']==['pdf']
meta='literature/notes/LR124/01_current_Google_metadata.json';text=load(meta)['result'];anchors=[]
for literal in ['L270: Title Das Schriftwesen im Mittelalter','L272: Edition 2','L273: Publisher S. Hirzel, 1875','L274: Original from Oxford University','L276: Length 569 pages','8†Download PDF']:
    i=text.index(literal);anchors.append(dict(source=meta,start=i,end=i+len(literal),literal=literal))
anchors.append(dict(source=source,start=m.start(1),end=m.end(1),literal=url))
out=root/'results/LR124/v1';out.mkdir(parents=True,exist_ok=False)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,P1='PASS_CURRENT_EDITION_METADATA',P2='PASS_SOURCE_PROVIDED_TARGET_URL',P3='NOT_READY_MANAGED_CACHE_MISS',
 literal_target_url=url,source=source,start=m.start(1),end=m.end(1),source_sha256=hashlib.sha256((root/source).read_bytes()).hexdigest(),
 url_constructed_or_modified=False,metadata_reader_crawl_label='6 months ago; not independently live HTTP verified',signature_validity='UNKNOWN',
 managed_opens_clicks=2,managed_PDF_resolution_attempts=1,managed_PDF_contents_received=False,finds=0,ordinary_GETs=0,images=0,
 anchors=anchors,source_bindings={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'literature/notes/LR124').glob('*.json')})
with (out/'target_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(target_frozen=True,anchors=len(anchors),P2=r['P2'],P3=r['P3'])))
