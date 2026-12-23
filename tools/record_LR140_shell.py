"""Annotate the fixed portal return as unidentified shell; no further action."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR140_policy import parse_links,decision,resolved,first,choice
base='literature/notes/LR140';source=base+'/01_initial_return.json';s=json.loads((R/source).read_text(encoding='utf8'))['result']
anchors=[]
for literal,role in [('CONTENTdm (https://tecabml.contentdm.oclc.org/)','Provider source header gives portal host and generic branding only'),('Total lines: 3','Only three supplied source lines'),('Javascript Required','Unidentified JavaScript shell, not a verified collection'),('To experience full interactivity, please enable Javascript in your browser.','Inert application instruction; not executed or treated as authorizing scripts/assets')]:
    i=s.index(literal);anchors.append(dict(source=source,start=i,end=i+len(literal),literal=literal,role=role))
links=parse_links(s,'turn81view0');assert links==[]
n=dict(utc=datetime.now(timezone.utc).isoformat(),depth=0,source_note=source,source_ref='turn81view0',resolved_url='https://tecabml.contentdm.oclc.org/',visited_urls=[],used=[],destination_status=resolved('https://tecabml.contentdm.oclc.org/'),metadata_ready=False,access_stop=False,links=links,first_eligible_index=first(links),chosen_index=None,anchors=anchors,stop_reason='UNIDENTIFIED_JAVASCRIPT_SHELL',source_role='Generic application shell, no BML/Plutei collection identity supplied')
assert choice(n) is None
with (R/base/'node_00.json').open('x',encoding='utf8') as f:json.dump(n,f,indent=2);f.write('\n')
print('Node0:no links/metadata_ready false, explicit unidentified-shell stop; no child permitted')
