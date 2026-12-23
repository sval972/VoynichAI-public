from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
names=['authorize_E1032_call','E1032_worker','E1032_runtime','E1032_request_controller','E1032_request','E1032_packet','E1032_owned_request_child','E1032_owned','E1032_lifecycle','E1032_io','E1032_header_gate','E1032_driver','E1032_directory_B','E1032_directory_A','freeze_E1032','issue_E1032_launch','prepare_E1032_reading','qualify_E1032_v2','qualify_E1032_release','qualify_E1032_directory_v1','record_E1032_reading','close_E1032','check_E1032_staged_lint_OP','check_E1032_release_lint_OP','check_E1032_completion_lint_OP']
before={};after={}
for name in names:
 old='tools/'+name+'.py';new=old.replace('E1032','E1036').replace('qualify_E1036_v2.py','qualify_E1036.py');before[old]=sha(old);s=(R/old).read_text().replace('E1032','E1036').replace('https://archive.ics.uci.edu/static/public/175/character+trajectories.zip','https://archive.ics.uci.edu/static/public/177/uji+pen+characters+version+2.zip').replace('mixoutALL_shifted.mat','uji2.names').replace('trajectories.names','ujipenchars2.txt').replace('/qualification/v2','/qualification/v1').replace('E1036_qualification_v2','E1036_qualification').replace('OP_E1036_qualification_v2','OP_E1036_qualification_v1').replace('E1036_UCI_OPAQUE_BUNDLE_DIRECTORY','E1036_UJI_OPAQUE_BUNDLE_DIRECTORY')
 if name=='E1032_header_gate':
  s=s.replace(" if 'content-type' not in fields:out['reason']='MISSING_CONTENT_TYPE';return out\n",'').replace(' mime=bool(re.fullmatch('," mime='content-type' not in fields or bool(re.fullmatch(").replace('BINARY_MIME=mime','BINARY_MIME_OR_ABSENT=mime')
 if name in ['E1032_directory_A','E1032_directory_B']:
  check=" if not raw.startswith(b'PK\\x03\\x04'):raise ValueError('byte0 local ZIP signature required')\n" if name.endswith('_A') else " if raw[:4]!=bytes([80,75,3,4]):raise ValueError('byte0 local ZIP signature required')\n"
  s=s.replace('def measure(raw):\n','def measure(raw):\n'+check,1)
 if name=='E1032_io':s=s.replace('\ndef verify():',"\n n=read('data/metadata/E1032_no_body_preservation_note.json');assert sha(n['packet'])==n['packet_SHA256'] and not local(n['original_missing_entity_path']).exists()\n\ndef verify():",1)
 if name=='qualify_E1032_v2':
  needle=" for name,c,status in cases:";extra="\n cases.extend([('absent_MIME_ZIP',dict(headers=[]),'COMPLETE_BODY'),('explicit_HTML_refused',dict(headers=[['Content-Type','text/html']],poison_read=True),'HEADER_REFUSAL'),('absent_MIME_nonZIP',dict(headers=[],body=b'OWNED not ZIP'),'COMPLETE_BODY')])\n";assert needle in s;s=s.replace(needle,extra+needle,1)
  needle=" for role in ['A','B']:";extra="\n for variant,c,expected in [('absent_MIME_ZIP',dict(headers=[]),True),('absent_MIME_nonZIP',dict(headers=[],body=b'OWNED not ZIP'),None),('byte0_signature',dict(body=b'X'+GOOD),None)]:\n  folder=root+'/pipeline_'+variant;io.local(folder).mkdir();source,_=packet(folder+'/raw',c);cp=folder+'/config.json';io.write(cp,dict(source=source));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass']is expected and a['complete_ledgers_identical']is True;checks.append(variant+'_prospective_gate_complete_pipeline')\n";assert needle in s;s=s.replace(needle,extra+needle,1)
 if name=='qualify_E1032_release':s=s.replace("['positive','negative','unavailable','invalid_ZIP']","['positive','negative','unavailable','invalid_ZIP','absent_MIME_ZIP','absent_MIME_nonZIP','byte0_signature']")
 if name=='E1032_lifecycle':
  s=s.replace("('qualification_v2','OP_E1036_qualification')","('qualification','OP_E1036_qualification_v1')").replace("replace('331 closed scopes','332 closed scopes'","replace('335 closed scopes','336 closed scopes'").replace("s.index('## Latest E1031')","s.index('## Latest E1035')").replace('332closed/27originalpartials','336closed/27originalpartials')
  s=s.replace("'data/metadata/E1026_no_body_preservation_note.json'","'data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json'")
  s=s.replace('**Approach.** Freeze one bounded ordinary GET, retain complete or partial opaque','**Approach.** Prospectively permit absent MIME only for opaque retention, require\nbyte0 local ZIP signature and complete directory format in both readers. This\nfirst UJI intake is not a retry of E1032, whose body remains absent.\nFreeze one bounded ordinary GET, retain complete or partial opaque')
 ast.parse(s)
 with(R/new).open('x',encoding='utf8',newline='\n')as f:f.write(s)
 after[new]=sha(new)
assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1036_framework_preparation.json',dict(utc=now(),original_sources_unchanged=before,new_bindings=after,actual_source_request=False,all_member_bodies_DEFAULT_CLOSED=True,first_new_resource_policy_explicit=True))
print('E1036 new scoped capture and readers prepared; old files unchanged, no source request.')
