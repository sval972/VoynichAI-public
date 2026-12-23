from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E985_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E984_io.py','E984_driver.py','E984_worker.py','E984_actual_driver_entry.py','build_E984_OP.py','final_E984.py','issue_E984_launch_permit.py','E984_runtime.py','qualify_E984_outer.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E984','E985')
 if name=='E984_driver.py':
  s=s.replace(',stem,180)',',stem,20)')
  needle="else:io.permit();assert source==io.SOURCE";assert needle in s
  s=s.replace(needle,"else:io.permit();io.guard('OP_E985_authorize_call_v1');assert source==io.SOURCE")
  s=s.replace('local_historical_pair_DEVELOPMENT_not_native_or_physical_abbreviation_evidence','local_cached_code_window_DEVELOPMENT_not_execution_or_physical_truth')
 if name=='E984_worker.py':s=s.replace('E985_align_A','E985_window_A').replace('E985_align_B','E985_window_B').replace('LOCAL_INPUT_OR_ALIGNMENT_CONTRACT_REFUSAL','LOCAL_CODE_FRAME_OR_WINDOW_REFUSAL').replace('local scalar-alignment actor ended; no source text human-displayed.','local source-window actor ended; raw actual source window stays in ignored cache.')
 if name=='final_E984.py':s=s.replace('limit=450','limit=60')
 if name=='qualify_E984_outer.py':s=s.replace("('censored',None)","('nonpass',None)")
 ast.parse(s);(R/'tools'/name.replace('E984','E985')).open('xb').write(s.encode())
mapping={'explicit_missing_record_explanation_supported':'source_record_correspondence_visible','document_boundary_rule_visible':'editorial_transformations_explicit','output_identifier_rule_visible':'physical_abbreviation_links_documented','SELECTION':'CORRESPONDENCE','BOUNDARY':'TRANSFORM','IDENTIFIER':'PHYSICAL'}
for name in ['E983_notes_A.py','E983_notes_B.py','E983_notes_qualification.py']:
 s=(R/'tools'/name).read_bytes().decode().replace('E983','E985')
 for a,b in mapping.items():s=s.replace(a,b)
 ast.parse(s);(R/'tools'/name.replace('E983','E985')).open('xb').write(s.encode())
s=(R/'tools/prepare_E983_owned_presentation_OP.py').read_bytes().decode().replace('E983','E985');ast.parse(s);(R/'tools/prepare_E985_owned_presentation_OP.py').open('xb').write(s.encode())
write('data/metadata/E985_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},source_window_content_excluded_from_actual_tracked_outputs=True,actual_raw_root_needs_exclusive_authorization_stage=True,no_source_UTF8_read_or_execution_yet=True))
print('E985 local-only raw-window controller framework prepared; no actual source inspection.')
