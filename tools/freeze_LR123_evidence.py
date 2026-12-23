from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
anchors=[]
facts={
 '11_Wattenbach_Google_record':['L270: Title Das Schriftwesen im Mittelalter','L272: Edition 2','L273: Publisher S. Hirzel, 1875','L274: Original from Oxford University','L276: Length 569 pages','8†Download PDF'],
 '13_Wattenbach_OpenLibrary_record':['L91: 2. verm. aufl.','L304: 1875','L316: 569','url=https://archive.org/details/dasschriftwesen06wattgoog','31†PDF'],
 '07_Johnen_SLUB_record':['https://digital.slub-dresden.de/ppn367914603','Cache miss'],
 '09_Johnen_UPenn_record':['Cache miss'],
 '15_Wattenbach_archive_item':['https://openlibrary.org/borrow/ia/dasschriftwesen06wattgoog?ref=ol','Cache miss'],
 '17_Wattenbach_UPenn_record':['Cache miss']}
for name,literals in facts.items():
    p='literature/notes/LR123/'+name+'.json';s=load(p)['result']
    for literal in literals:
        i=s.index(literal);anchors.append(dict(source=p,start=i,end=i+len(literal),literal=literal))
out=root/'results/LR123/v1';out.mkdir(parents=True,exist_ok=False)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,search_queries=2,managed_opens_clicks=7,finds=1,ordinary_GETs=0,views=0,
 targets=dict(Johnen1911=dict(P1='NOT_READY_NO_OPEN_PRIMARY_COPY_RECORD',P2='NOT_READY_POINTERS_ONLY',selected_routes=2,SLUB_literal_lead='https://digital.slub-dresden.de/ppn367914603',primary_open_failures=['SLUB cache miss','UPenn cache miss']),
              Wattenbach1875=dict(P1='PASS_BIBLIOGRAPHIC_RECORDS_ONLY',P2='PASS_LITERAL_ARCHIVE_ITEM_LEAD',selected_routes=3,admitted_metadata=['GoogleBooks rEEJAAAAQAAJ','OpenLibrary OL6923028M'],
                printed_extent_claim=569,PDF_container_pages=None,literal_unvisited_archive_item='https://archive.org/details/dasschriftwesen06wattgoog',
                unvisited_PDF_pointers=['GoogleBooks link8','OpenLibrary link31'],borrow_route_failed_no_account_or_loan_action=True)),
 skipped_categories=['Citation-only PDFs/bibliographies','encyclopedias','booksellers including GooglePlay store','same-record duplicate forms','other editions'],
 page_reference_assignments='UNKNOWN; protocol grouping corrected additively before searches, not used for identity',
 later_edition_metadata_disagreement='OpenLibrary lists1896third; retained Haines OCR displaces fourth/1896/243; not resolved or substituted',
 original_rules_or_bytes_admitted=False,anchors=anchors,
 source_bindings={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'literature/notes/LR123').glob('*.json')})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(anchors=len(anchors),searches=2,opens=7,finds=1,Wattenbach_P1=r['targets']['Wattenbach1875']['P1'])))
