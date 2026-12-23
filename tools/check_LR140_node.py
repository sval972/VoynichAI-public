from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR140_policy import parse_links,decision,resolved,first,choice
from tools.LR140_reference import reference_parse,reference_decision,reference_resolved,reference_first,reference_choice
def main(depth):
    path=f'literature/notes/LR140/node_{depth:02d}.json';n=json.loads((R/path).read_text(encoding='utf8'));assert type(depth) is int and n['depth']==depth and 0<=depth<=2
    s=json.loads((R/n['source_note']).read_text(encoding='utf8'))['result'];p=parse_links(s,n['source_ref']);assert p==reference_parse(s,n['source_ref'])
    assert len(p)==len(n['links'])
    for parsed,saved in zip(p,n['links']):
        assert {k:v for k,v in saved.items() if k!='decision'}==parsed and saved['decision']==decision(parsed,n['used'])==reference_decision(parsed,n['used'])
    assert n['destination_status']==resolved(n['resolved_url'],n['visited_urls'])==reference_resolved(n['resolved_url'],n['visited_urls'])
    assert n['first_eligible_index']==first(n['links'],n['used'])==reference_first(n['links'],n['used'])
    assert n['chosen_index']==choice(n)==reference_choice(n)
    for a in n['anchors']:assert s[a['start']:a['end']]==a['literal']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',node=path,node_sha256=hashlib.sha256((R/path).read_bytes()).hexdigest(),source_sha256=hashlib.sha256((R/n['source_note']).read_bytes()).hexdigest(),chosen_index=n['chosen_index'],before_next_action=True)
    with (R/f'results/LR140/v1/node_check_{depth:02d}.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out))
