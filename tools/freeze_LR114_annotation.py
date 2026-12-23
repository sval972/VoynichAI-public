from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
spec=[
 ('01_document.json','kritischen Edition von Wilhelm Schmitz (1893)','edition','Author identifies edition basis'),
 ('01_document.json','W&ouml;rter in einer jeweiligen Grundform.','word_role','Base-form word-note lexicon, not ordinary letters'),
 ('01_document.json','insbesondere der Identifikation der Flexionsendungen.','ending_role','Syllable/ending lookup role'),
 ('01_document.json','auf einer graphischen Analyse','index_role','Graphical lookup criterion, not a productive grammar'),
 ('01_document.json','Absetzen von Griffel oder Feder','stroke_definition','Source defines a stroke by uninterrupted pen motion'),
 ('01_document.json','kr&auml;ftigste erscheint.','strong_line','Judgment-dependent prominent line selection'),
 ('01_document.json','das zuerst geschrieben','head_order','Head depends on writing order, not independently observed from static shape'),
 ('03_document.json','15000 Noten der CNT','coverage_denominator','Author approximate count including apparatus variants, not independently measured'),
 ('03_document.json','etwa 13000 eingearbeitet.','coverage_numerator','Author approximate incorporation claim, not exact parsed inventory size'),
 ('03_document.json','Wilhelm Schmitz: Commentarii Notarum Tironianarum (1893), Tabulae.','edition_bibliography','Explicit source edition; not a dated snapshot of every entry'),
 ('03_document.json','MGH Studien und Texte 27, 2000','supplement','Later Hellmann source also contributes'),
 ('03_document.json','ohne Hauptnachweis.','unreferenced_entries','Some commonly used entries may lack primary reference')]
claims=[]
for filename,literal,cid,interpretation in spec:
    path='literature/notes/LR114/'+filename;doc=load(path);assert doc['decode_ready']
    text=doc['decoded']['text'];assert text.count(literal)==1,(cid,text.count(literal))
    start=text.index(literal)
    claims.append(dict(id=cid,source=path,start=start,end=start+len(literal),literal=literal,
                       role='DOCUMENTARY_AUTHOR_STATEMENT',interpretation=interpretation))
rows=[load('literature/notes/LR114/'+name) for name in ['01_document.json','02_document.json','03_document.json']]
assert [r['decode_ready'] for r in rows]==[True,False,True]
out=dict(utc=datetime.now(timezone.utc).isoformat(),annotation_before_report=True,
         P0='PENDING_AUDIT',P1='NOT_READY_STRUCTURE_DOCUMENT_UNDECODED',P2='NOT_READY',P3='NOT_READY',
         qualified_partial=['Schmitz1893 edition basis plus later sources','word/ending lookup organization','judgment and writing-order requirements in graphical indexing'],
         no_productive_composition_rule_claim=True,no_word_or_image_entry_admitted=True,
         decode_status=[r['decode_ready'] for r in rows],claims=claims,
         source_family_dependence_preserved=True,no_native_or_protected_body=True,scope_closed=True)
with (root/'results/LR114/v1/annotation_freeze.json').open('x',encoding='utf-8') as f:json.dump(out,f,indent=2,ensure_ascii=False);f.write('\n')
print(json.dumps(dict(claims=len(claims),P1=out['P1'],P2=out['P2'],P3=out['P3'])))
