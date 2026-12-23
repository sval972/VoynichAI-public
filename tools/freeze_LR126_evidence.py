from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
r=load('data/metadata/LR126_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
notes=sorted((root/'literature/notes/LR126').glob('*.json'));assert len(notes)==4
queries=[load(notes[i].relative_to(root).as_posix()) for i in [0,2]]
assert [n['args']['search_query'][0]['q'] for n in queries]==r['queries']
assert all(load(notes[i].relative_to(root).as_posix())['opens']==0 for i in [1,3])
anchors=[]
for path,needle in [('literature/notes/LR126/01_literal_citation_query.json','VIII (1929) S. 34 ff.'),
    ('literature/notes/LR126/01_literal_citation_query.json','Die hellenistische Tachygraphie'),
    ('literature/notes/LR126/01_literal_citation_query.json','Greek Shorthand Manuals'),
    ('literature/notes/LR126/03_topic_citation_query.json','VIII (1929) S. 34 ff.')]:
    s=load(path)['result'];i=s.index(needle)
    anchors.append(dict(source=path,start=i,end=i+len(needle),literal=needle))
out=root/'results/LR126/v1';out.mkdir(parents=True,exist_ok=False)
value=dict(utc=datetime.now(timezone.utc).isoformat(),P1='NOT_READY_NO_NEW_PRIMARY_IDENTITY',P2='NOT_READY',
    searches=2,opens_clicks=0,finds=0,ordinary_GETs=0,views=0,anchors=anchors,
    derivative_candidate_year1927_page43_not_adopted=True,original_literal_year1929_page34_unchanged=True,
    exact_article_title_and_primary_identity_unresolved=True,original_rules_admitted=False,
    incidental_search_snippets_documentary_development=True,scope_closed=True,
    bindings={p.relative_to(root).as_posix():sha(p.relative_to(root).as_posix()) for p in notes})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
print(json.dumps(dict(status='FROZEN',searches=2,opens=0,anchors=len(anchors))))
