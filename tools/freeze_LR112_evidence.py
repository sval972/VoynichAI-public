from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
spec=[
 ('05_primary_mechanism_sources.json','BERLIN 1931','edition_year','primary_pdf_title_page_text'),
 ('05_primary_mechanism_sources.json','Stammnoten, die wir jetzt praepositiones','principal_role','author_analysis_not_universal_grammar'),
 ('05_primary_mechanism_sources.json','Endungsnoten, jetzt declinationes','ending_role','author_analysis'),
 ('05_primary_mechanism_sources.json','Stamm- und Endungs','composition','author_analysis_with_historical_reconstruction'),
 ('05_primary_mechanism_sources.json','Die erste Gruppe kümmert sich weder','exceptions','nonuniform_inventory'),
 ('06_inventory_and_scope.json','vier verschiedenen Stellen um das','position','two_dimensional_role'),
 ('06_inventory_and_scope.json','Hauptzeichen oder durchkreuzen dieses.','crossing','two_dimensional_role'),
 ('06_inventory_and_scope.json','kleineren Nebenzeichen, das rings um das','roman_position','author_historical_argument'),
 ('06_inventory_and_scope.json','äußerlich gleiche Zeichen für ganz verschiedene Wörter','ambiguity','homography_author_report'),
 ('06_inventory_and_scope.json','verschiedene Stellung des Punktes','dot_position','positional_contrast_author_report'),
 ('03_mechanism_finds.json','wholesale use of','chronology','modern_authors_summary_not_fifteenth_century_attestation'),
 ('02_primary_introduction.json','https://doi.org/10.1515/9783111382692-001','modern_source_identity','rendered_upload_not_publisher_pdf_parity')]
rows=[]
for filename,literal,cid,status in spec:
    source='literature/notes/LR112/'+filename
    body=json.loads((root/source).read_text(encoding='utf-8'))['result']
    assert body.count(literal)==1,(cid,body.count(literal))
    start=body.index(literal)
    rows.append(dict(id=cid,source=source,start=start,end=start+len(literal),literal=literal,status=status))
paths=sorted((root/'literature/notes/LR112').glob('*.json'))
r=dict(utc=datetime.now(timezone.utc).isoformat(),P0='PENDING_AUDIT',P1='PASS_DOCUMENTARY_ONLY',
       P2='NOT_READY',P2_missing=['faithful_complete_sign_shapes_or_component_ID_mapping','exact_complete_expansion_and_composition_example','source_specific_image_rights'],
       primary_mechanism_source='A. Mentz, Die Entstehungsgeschichte der römischen Stenographie, Hermes66(1931), MGH hosted PDF',
       historical_origin_attributions='AUTHOR_RECONSTRUCTION_NOT_ESTABLISHED_FACT',
       modern_source='Boeddeker and McCay2024, DOI10.1515/9783111382692-001',
       positive_documentary_model='principal_plus_auxiliary_with_relative_position_and_crossing; nonuniform/ambiguous entries retained',
       no_native_or_fifteenth_century_attribution=True,no_images_or_corpus=True,
       queries=2,primary_opens=6,finds=3,managed_calls=6,claims=rows,scope_closed=True,
       selection='First qualifying explicit primary composition exposition is Mentz; general introduction does not supply principal/auxiliary rule. Search mirrors/class notes excluded; publisher excerpt timeout and HAB/dictionary errors preserved.',
       bindings={p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths})
out=root/'results/LR112/v1';out.mkdir(parents=True,exist_ok=False)
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(P1=r['P1'],P2=r['P2'],claims=len(rows))))
