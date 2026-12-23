from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
r=read('data/metadata/LR130_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR130').glob('*.json'));assert len(paths)==4
anchors=[]
for name,ns in {'02_open1.json':['edidit Guilelmus Schmitz','Schmitz, Wilhelm, 1828-1898','Publication date','1893','Lipsiae : Teubneri','Boston Public Library','Met 132 losse tabn. in cassette','Pages\nL256:     394','Language\nL218:','und','B/W PDF download','PDF download'],
 '04_click2.json':['https://archive.org/download/commentariinotar00schm/commentariinotar00schm_bw.pdf','https://dn710709.ca.archive.org/0/items/commentariinotar00schm/commentariinotar00schm_bw.pdf','not accessible via this tool','non-retryable error']}.items():
    p='literature/notes/LR130/'+name;s=read(p)['result']
    for n in ns:
        i=s.index(n);anchors.append(dict(source=p,start=i,end=i+len(n),literal=n))
out=R/'results/LR130/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),P1='PASS_METADATA_IDENTITY_ONLY',P2='PASS_LITERAL_ROUTE_ONLY_FETCH_INACCESSIBLE',opens_clicks=2,scope_closed=True,anchors=anchors,edition_number=None,language_metadata='und (not a language determination)',scan_pages_metadata=394,loose_tables_metadata=132,metadata_not_verified_physical_collation=True,copy='Boston Public Library, distinct from Google UC/Ohio records',B_W_derived_representation_not_original_ink=True,book_bytes_admitted=False,unvisited_regular_PDF_pointer=136,bindings={p:sha(p) for p in paths})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
with (R/'data/metadata/LR130_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=v['utc'],documentary_development=True,managed_opens_clicks=2,searches=0,finds=0,ordinary_GETs=0,views=0,OCR_explicit_text_extraction=0,book_bytes_admitted=False,native_DCS_CATMuS_protected_body_reads=0,new_native_images=0,pristine_evaluation_claimed=False,failed_route_not_retried=True),f,indent=2);f.write('\n')
print(json.dumps(dict(anchors=len(anchors),metadata_only=True,route_failed=True)))
