from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
sources=['literature/notes/LR117/01_institution_queries.json','literature/notes/LR117/02_first_holding_record.json']
anchors=[]
for name,source,literal,scope in [
    ('cached_edition_extent',sources[0],'Dresden 1912. 61 S. Aus:','Search rendering only, not admitted record'),
    ('cached_holding',sources[0],'(B a 93)','Search-rendered catalogue location, not physical availability proof'),
    ('challenge_identity',sources[1],"# Making sure you're not a bot!",'Opened route supplies challenge, not catalogue'),
    ('challenge_script',sources[1],'Anubis could not load its JavaScript.','No source execution or challenge interaction')]:
    text=load(source)['result'];assert text.count(literal)==1,(name,text.count(literal));start=text.index(literal)
    anchors.append(dict(id=name,source=source,start=start,end=start+len(literal),literal=literal,scope=scope))
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_report=True,queries=2,opens=1,finds=0,views=0,
       managed_calls=2,P1='NOT_READY_OPENED_RECORD_IS_CHALLENGE',P2='NOT_READY_NO_WHOLE_WORK_ROUTE',
       P3='UNRESOLVED_57_OR_67',
       candidate_inventory=[
           dict(order=1,host='digital.slub-dresden.de',kind='Institutional catalogue PDF search lead',
                action='First matching title/author1912 candidate opened',admission='Challenge HTML; record not admitted'),
           dict(order=2,host='digital.slub-dresden.de',kind='Prior1913 catalogue URL',action='Excluded closed LR116 route; not opened')],
       second_domain='No eligible digitale-sammlungen.de candidate in the combined retained return; no per-query absent-holdings claim',
       no_followup_route=True,no_challenge_interaction=True,anchors=anchors,
       source_bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources})
(root/'results/LR117/v1').mkdir(parents=True,exist_ok=False)
with (root/'results/LR117/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(anchors=len(anchors),queries=2,opens=1,P1=r['P1'])))
