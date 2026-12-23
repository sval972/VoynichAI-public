"""Check one immutable page/link/stop ledger BEFORE an optional next action."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR139_policy import decision,first,destination
from tools.LR139_reference import reference_decision,reference_first,reference_destination
def main(index):
    path=f'literature/notes/LR139/node_{index:02d}.json';n=json.loads((R/path).read_text(encoding='utf8'))
    assert index==n['root']*3+n['depth'] and 0<=n['depth']<=2
    s=json.loads((R/n['source_note']).read_text(encoding='utf8'))['result']
    assert destination(n['resolved_url'],n['root'],n['visited_urls'])==reference_destination(n['resolved_url'],n['root'],n['visited_urls'])==n['destination_status']
    last=-1
    for l in n['links']:
        assert l['source_ref']==n['source_ref'] and decision(l,n['root'],n['used'])==reference_decision(l,n['root'],n['used'])==l['decision']
        a=l['start'];b=l['end'];assert a>=last and s[a:b]==l['literal'] and l['label'] in l['literal'];last=b
        assert l['literal']==f"\ue200cite\ue202{l['id']}\u2020{l['label']}\ue201"
    raw=first(n['links'],n['root'],n['used']);assert raw==reference_first(n['links'],n['root'],n['used'])==n['first_eligible_index']
    permitted=raw if n['depth']<2 and n['destination_status']=='INSTITUTIONAL' and not n['access_stop'] else None
    assert n['chosen_index']==permitted
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',node=path,node_sha256=hashlib.sha256((R/path).read_bytes()).hexdigest(),source_sha256=hashlib.sha256((R/n['source_note']).read_bytes()).hexdigest(),chosen_index=permitted,before_next_action=True)
    with (R/f'results/LR139/v1/node_check_{index:02d}.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
