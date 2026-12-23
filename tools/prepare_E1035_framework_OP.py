from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
names=['authorize_E1031_call','E1031_collect_B','E1031_collect_A','E1031_lifecycle','E1031_io','E1031_header_gate','E1031_driver','E1031_packet','E1031_owned_request_child','E1031_owned','E1031_request','E1031_request_controller','E1031_select_B','E1031_select_A','E1031_runtime','E1031_worker','freeze_E1031','issue_E1031_launch','prepare_E1031_reading','qualify_E1031','qualify_E1031_release','record_E1031_reading','close_E1031','check_E1031_staged_lint_OP','check_E1031_release_lint_OP','check_E1031_completion_lint_OP']
before={};after={}
for name in names:
 old='tools/'+name+'.py';new=old.replace('E1031','E1035');before[old]=sha(old);s=(R/old).read_text().replace('E1031','E1035').replace('https://archive.ics.uci.edu/dataset/175/character%2Btrajectories','https://archive.ics.uci.edu/dataset/177/uji%2Bpen%2Bcharacters%2Bversion%2B2').replace('Character Trajectories','UJI Pen Characters (Version 2)').replace('character trajectories','uji pen characters (version 2)').replace(' character   TRAJECTORIES ',' uji   PEN CHARACTERS (VERSION 2) ').replace("'Character','Cháracter'","'UJI','ÚJI'").replace('experiments/E1035_RESOLVED_LITERAL_CLARIFICATION_v1.md','experiments/E1035_UJI_LITERAL_BUNDLE_LOCATOR_PROTOCOL.md')
 if name=='E1031_io':
  anchor='\ndef verify():';assert anchor in s;s=s.replace(anchor,"\n n=read('data/metadata/E1032_no_body_preservation_note.json');assert sha(n['packet'])==n['packet_SHA256'] and not local(n['original_missing_entity_path']).exists()\n"+anchor,1)
 if name=='E1031_lifecycle':
  s=s.replace("replace('330 closed scopes','331 closed scopes'","replace('334 closed scopes','335 closed scopes'").replace("s.index('## Latest E1030')","s.index('## Latest E1034')").replace('331closed/27originalpartials','335closed/27originalpartials').replace('E1035_UCI_LITERAL_BUNDLE_LOCATOR_REPORT','E1035_UJI_LITERAL_BUNDLE_LOCATOR_REPORT')
  s=s.replace("'data/metadata/E1026_no_body_preservation_note.json'","'data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json'")
  s=s.replace('No data/physical/native admission follows from any outcome here.','No data/physical/native admission follows from any outcome here. E1034 explicit\ncontact-boundary supportFalse remains unchanged, including any positive locator.')
 ast.parse(s)
 with(R/new).open('x',encoding='utf8',newline='\n')as f:f.write(s)
 after[new]=sha(new)
assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1035_framework_preparation.json',dict(utc=now(),original_sources_unchanged=before,new_bindings=after,actual_source_request=False,source_identity_literal_only=True,contact_gate_not_repaired=True))
print('E1035 separate UJI locator framework prepared; old files unchanged, no source request.')
