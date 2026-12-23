from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
spec=[
 ('02_primary_sources.json','Scriptorium, Tome 62 n°1, 2008. pp. 46-73.','article_identity','Primary Haines article metadata'),
 ('02_primary_sources.json','first to suggest this was the prolific German cataloguer Valentin Rose','attribution_origin','Haines reports attribution history, not an autograph author name'),
 ('02_primary_sources.json','categorically disagreed','critical_disagreement','Haines reports Mentz rejection of the attribution'),
 ('02_primary_sources.json','had already become near fact','dependence','Repeated scholarly attribution is not independent corroboration'),
 ('04_witness_and_catalogue.json','In a hand of circ. 1300.','witness_date','Library dating of one witness, not invention date'),
 ('04_witness_and_catalogue.json','explicit ars notoria','title_variant','Catalogue colophon variant retained'),
 ('04_witness_and_catalogue.json','L27: TRACTS on shorthand, music, &c., with spurious works of Aristotle, in Latin.','catalogue_scope_language','Description says Latin'),
 ('04_witness_and_catalogue.json','L74:     English','catalogue_language_field','Structured language field differs; unresolved'),
 ('04_witness_and_catalogue.json','Late 13th century-14th century','collection_range','Broad item date metadata, not early authorship proof')]
claims=[]
for filename,literal,cid,scope in spec:
    source='literature/notes/LR115/'+filename;text=load(source)['result']
    assert text.count(literal)==1,(cid,text.count(literal))
    start=text.index(literal);claims.append(dict(id=cid,source=source,start=start,end=start+len(literal),literal=literal,scope=scope))
paths=sorted((root/'literature/notes/LR115').glob('[0-9][0-9]_*.json'))
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_report=True,P0='PENDING_AUDIT',
       P1='NOT_READY_NO_QUALIFIED_RULE',P2='PASS_CATALOGUE_WITNESS_ONLY',P3='NOT_READY',
       queries=2,primary_opens_or_clicks=5,finds=0,managed_calls=5,
       primary_article_read_scope='First printed page46 OCR/metadata only, not full46-73 article',
       Mentz_named_edition='1912 citation identified in Haines; underlying edition not read',
       other_MGH_PDF='41-page document returned zero text lines; title/edition/rule not qualified',
       philpapers_access='403',pdf_control='PNG icon reference only; no PDF body or pixel view',
       claims=claims,attribution_confidence='UNRESOLVED_NOT_ACCEPTED_AS_JOHN_OF_TILBURY',
       language_metadata_conflict='Catalogue scope Latin; structured Languages English; no silent resolution',
       no_fifteenth_century_or_native_link=True,source_examples_documentary_quarantined=True,
       no_images_or_corpus=True,scope_closed=True,
       selection='First institutional bibliographic hit only publication notice; MGH scholarly lead had no text. Haines primary critique supplies attribution evidence; library record supplies witness metadata. HCI/modern summaries are not medieval rule authorities.',
       bindings={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths})
out=root/'results/LR115/v1';out.mkdir(parents=True,exist_ok=False)
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(claims=len(claims),P1=r['P1'],P2=r['P2'],P3=r['P3'])))
