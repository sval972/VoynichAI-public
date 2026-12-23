from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
r=read('data/metadata/LR128_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/LR128').glob('*.json'));assert len(paths)==11
anchors=[]
needles={'03_open1.json':['Commentarii notarum tironianarum: cum prolegomenis','Wilhelm Schmitz','B.G. Teubneri, 1893','UC Southern Regional Library Facility','Dec 29, 2016','117 pages','Section 32  | 130'],
 '05_open2.json':['Edidit Guilelmus Schmitz','Teubneri, 1893'],
 '08_open3.json':['samt Ergänzungen aus der Wolfenbüttler Handschrift','Ferdinand Ruess','B.G. Teubner, 1914','The Ohio State University','Mar 5, 2025','Length  | 4 pages','Page 21','Download EPUB','Download PDF'],
 '10_click4.json':['Cache miss','output=epub']}
for name,ns in needles.items():
    p='literature/notes/LR128/'+name;s=read(p)['result']
    for n in ns:
        i=s.index(n);anchors.append(dict(source=p,start=i,end=i+len(n),literal=n))
sel=read(paths[-1]);out=R/'results/LR128/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),anchors=anchors,selection=sel,searches=2,opens_clicks=4,finds=0,ordinary_GETs=0,views=0,book_bytes_admitted=False,metadata_not_original_rule_reading=True,scope_closed=True,bindings={p:sha(p) for p in paths})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
with (R/'data/metadata/LR128_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=v['utc'],documentary_development=True,searches=2,opens_clicks=4,ordinary_GETs=0,views=0,explicit_text_extraction=0,native_DCS_CATMuS_protected_body_reads=0,new_native_images=0,pristine_evaluation_claimed=False,failed_EPUB_not_retried=True),f,indent=2);f.write('\n')
print(json.dumps(dict(anchors=len(anchors),scope_closed=True)))
