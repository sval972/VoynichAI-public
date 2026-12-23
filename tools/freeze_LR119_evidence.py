from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
sources=[f'literature/notes/LR119/0{i}_oxford_query.json' for i in [1,2]]
anchors=[]
for p,literal,scope in [(sources[0],'Annual Gift Lists | Corpus Christi College Oxford','Institution correct, numbered gift list not MS233'),
                       (sources[0],'The Pelican Record','College magazine/page reference, not target manuscript'),
                       (sources[1],'No results were found for the provided queries','Second exact query empty')]:
    raw=json.loads((root/p).read_text());assert raw['error'] is None
    text=raw['result'];assert text.count(literal)==1;start=text.index(literal)
    anchors.append(dict(source=p,start=start,end=start+len(literal),literal=literal,scope=scope))
(root/'results/LR119/v1').mkdir(parents=True,exist_ok=False)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_report=True,queries=2,opens=0,finds=0,views=0,managed_calls=2,
       P1='NOT_READY_NO_WITNESS_RECORD',P2='NOT_READY_NO_ITEM_METADATA',P3='NOT_READY_NO_MANUSCRIPT_ROUTE',
       first_query_results=2,first_query_eligible=0,second_query='empty',
       exclusions=[dict(order=1,title='Annual Gift Lists',reason='233 is modern book-list numbering, not a manuscript shelfmark'),
                   dict(order=2,title='82344 CCC Pelican 2010 / The Pelican Record',reason='College magazine contents/pagination, not target manuscript')],
       anchors=anchors,source_bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources},
       witness_relationship='BL citation remains a lead; no primary Oxford record admitted or merged with Royal/Cambridge')
with (root/'results/LR119/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(queries=2,opens=0,rejected_results=2,anchors=3)))
