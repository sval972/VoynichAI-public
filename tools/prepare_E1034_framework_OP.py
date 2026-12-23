from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
(R/'results/E1034/v1/qualification').mkdir(parents=True,exist_ok=False);before={};after={}
names=['E1030_io','E1030_document_A','E1030_document_B','E1030_assessment_A','E1030_assessment_B','E1030_worker','E1030_driver','E1030_source_view','E1030_finish','E1030_lifecycle','E1030_report','qualify_E1030','qualify_E1030_release','authorize_E1030_call','verify_E1030_capture_ready_OP','receipt_E1030_capture_OP','freeze_E1030','issue_E1030_launch','prepare_E1030_reading','record_E1030_reading','prepare_E1030_source_view','record_E1030_source_view','final_E1030','close_E1030']
for name in names:
 old='tools/'+name+'.py';new=old.replace('E1030','E1034');before[old]=sha(old);s=(R/old).read_text().replace('E1030','E1034').replace('recording_device','positional_point_channels').replace('stored_signal_semantics','pen_contact_boundary_semantics').replace('processing_or_selection','explicit_file_format')
 s=s.replace('EXPLICIT_SIGNAL_SOURCE_ASSERTIONS_VISIBLE','EXPLICIT_POINT_CONTACT_FORMAT_ASSERTIONS_VISIBLE').replace('SIGNAL_SEMANTICS_NOT_ESTABLISHED_IN_RETURN','POINT_CONTACT_FORMAT_NOT_ESTABLISHED_IN_RETURN')
 s=s.replace('UCI_TRAJECTORY_SEMANTICS_DOCUMENTARY_REPORT','UJI_POINT_CONTACT_FORMAT_DOCUMENTARY_REPORT').replace('trajectory-signal documentary','point/contact/format documentary').replace('signal-semantics contract','point/contact/format contract').replace('signal-semantics documentation','point/contact/format documentation').replace('logical_managed_signal_semantics_queries','logical_managed_point_contact_format_queries')
 if name=='E1030_finish':s=s.replace("replace('329 closed scopes','330 closed scopes'","replace('333 closed scopes','334 closed scopes'").replace("s.index('## Latest E1029')","s.index('## Latest E1033')").replace('330closed/27originalpartials','334closed/27originalpartials')
 if name=='qualify_E1030_release':s=s.replace('Character Trajectories','UJI Pen Characters')
 if name=='E1030_report':
  s=s.replace('Proposed UCI trajectory signal semantics','Source-supplied UJI point, contact and format documentation').replace('recording\ndevice, the physical types of stored numeric channels, and concrete processing\nor physical-contact selection of samples for the proposed collection?','stored positional points, pen-contact boundary markers, and a data format for\nthe specifically named UJI Pen Characters (Version 2) collection?').replace('Source assertions can disclose that numbers are transformed signals rather than\npositions without making them a physical reference.','Explicit positional and boundary descriptions still would not authenticate\nactual coordinates, physical events or data-file correctness.')
 ast.parse(s)
 with(R/new).open('x',encoding='utf8',newline='\n')as f:f.write(s)
 after[new]=sha(new)
old='data/metadata/E1030_capture_code.js.txt';new='data/metadata/E1034_capture_code.js.txt';before[old]=sha(old);s=(R/old).read_text().replace('E1030','E1034');a=s.index('const args =');b=s.index('\nconst started',a);s=s[:a]+'''const args = {search_query:[{q:'site:archive.ics.uci.edu "UJI Pen Characters" "Version 2"',domains:['archive.ics.uci.edu']}],response_length:'short'};'''+s[b:]
with(R/new).open('x',encoding='utf8',newline='\n')as f:f.write(s)
after[new]=sha(new);assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1034_framework_preparation.json',dict(utc=now(),original_sources_unchanged=before,new_bindings=after,actual_source_call=False,distinct_source_supplied_dataset_question=True))
print('E1034 separate scoped framework prepared, old files unchanged; no actual source call.')
