from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
r=load('data/metadata/LR127_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
for a in r['leads']:
    assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
notes=sorted((root/'literature/notes/LR127').glob('*.json'));assert len(notes)==11
assert [load(notes[i].relative_to(root).as_posix())['args']['search_query'][0]['q'] for i in [0,5]]==r['queries']
for i,j in [(1,2),(3,4),(6,7),(8,9)]:
    c=load(notes[i].relative_to(root).as_posix());n=load(notes[j].relative_to(root).as_posix())
    assert c['before_request'] and c['args']==n['args']
anchors=[]
for name,needles in {
    '03_Mentz_record1.json':['P. 5464 Text 2','A. Mentz, Die hellenistische Tachygraphie, APF 8, 1927, 37.','Griechisch','472 dpi'],
    '05_Mentz_record2.json':['P. 5464: Urkunde','35 (descr.) und 37.','Griechisch-Koptisch','P_05464_R_001.jpg','P_05464_V_001.jpg'],
    '08_Milne_record1.json':['Cache miss'],
    '10_Milne_record2.json':['Greek Shorthand Manuals, ed. H.J.M. Milne. London 1934.','Egypt Exploration Society, Graeco-Roman Memoirs 24','Includes nos. 1—6 of P.Ant.']}.items():
    path='literature/notes/LR127/'+name;s=load(path)['result']
    for needle in needles:
        i=s.index(needle);anchors.append(dict(source=path,start=i,end=i+len(needle),literal=needle))
selection=load('literature/notes/LR127/11_selection_and_limits.json')
out=root/'results/LR127/v1';out.mkdir(parents=True,exist_ok=False)
value=dict(utc=datetime.now(timezone.utc).isoformat(),anchors=anchors,
    P1a=selection['P1a'],P1b=selection['P1b'],P2a=selection['P2a'],P2b=selection['P2b'],
    metadata_scope_limits=dict(Mentz=selection['P1a_scope'],Milne=selection['P1b_scope']),
    searches=2,opens_clicks=4,finds=0,ordinary_GETs=0,views=0,
    same_object_museum_records_not_independent=True,source_year1929_vs_primary1927_unresolved=True,
    source_citation_not_repaired=True,new_article_or_book_bytes_or_rules_admitted=False,
    incidental_metadata_search_snippets_documentary_development=True,scope_closed=True,
    bindings={p.relative_to(root).as_posix():sha(p.relative_to(root).as_posix()) for p in notes})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
print(json.dumps(dict(status='FROZEN',anchors=len(anchors),opens=4,views=0)))
