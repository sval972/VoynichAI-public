"""Freeze source-bound documentary annotation, not image truth."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
source='literature/notes/LR111/02_primary_description.json'
text=json.loads((root/source).read_text(encoding='utf-8'))['result']
claims=[
 ('identity','Voss lat 4° 79','SOURCE_IDENTIFIER','qualified'),
 ('date','2nd quarter 9th century','ATTRIBUTED_DATE_NOT_CONTEMPORARY_CONTROL','qualified'),
 ('verse_role','The images are flanked by text drawn','ACCOMPANYING_VERSE_NOT_LITERAL_LABEL','qualified'),
 ('source_dependence','very closely related to','COPY_RELATION_NOT_INDEPENDENT_VOTES','qualified_with_debated_relationship'),
 ('instructions','short instructions to the illuminator','ILLUSTRATOR_INSTRUCTIONS_ROLE','qualified_author_attribution'),
 ('literal_instruction','[arctur]us maior et [mino]r cum serpente','PARTLY_RECONSTRUCTED_COMPOSITE_INSTRUCTION','uncertain_literal_letters'),
 ('instruction_folio','fol 3v.','FOLIO_BINDING_FOR_INSTRUCTION','qualified_author_attribution'),
 ('rights','may be subject to','REPRODUCED_COLOUR_PICTURES_RIGHTS_WARNING','not_clearance'),
 ('editorial_uncertainty','For a full list, see Mutterlich _____, pp. _______.','UNFILLED_EDITORIAL_REFERENCE','unresolved')]
rows=[]
for cid,quote,role,status in claims:
    assert text.count(quote)==1,(cid,text.count(quote))
    start=text.index(quote)
    rows.append(dict(id=cid,source=source,start=start,end=start+len(quote),
                     literal=quote,role=role,status=status))
paths=sorted((root/'literature/notes/LR111').glob('*.json'))
out=root/'results/LR111/v1';out.mkdir(parents=True,exist_ok=False)
record=dict(utc=datetime.now(timezone.utc).isoformat(),annotation_exposed_source=True,
            claims=rows,queries=2,opens=1,finds=2,managed_returns=4,
            P0='PENDING_AUDIT',P1='NOT_READY',P2='NOT_READY',
            P1_reason='No complete literal inscription exclusively naming a distinct figure established in read scope; partial instruction names composite group',
            P2_reason='No unique original image object and rights bound; PDF warning is not image clearance',
            physical_views=0,native_corpus_reads=0,scope_closed=True,
            no_general_absence_claim=True,
            return_bindings={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths})
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:
    json.dump(record,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(claims=len(rows),P1=record['P1'],P2=record['P2'])))
