from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E980_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E979_request.py','E979_packet.py','E979_headers_A.py','E979_headers_B.py','E979_io.py','E979_driver.py','E979_worker.py','E979_actual_driver_entry.py','E979_fixture_source_worker.py','E979_qualification_helpers.py','E979_blob_csv_A.py','E979_blob_csv_B.py','E979_runtime.py','authorize_E979_call.py','build_E979_OP.py','final_E979.py','freeze_E979.py','issue_E979_launch_permit.py','prepare_E979_reading.py','record_E979_reading.py','qualify_E979.py','qualify_E979_outer.py','close_E979.py','prepare_E979_stage_manifest_OP.py']
oldurl=read('data/metadata/E979_source_spec.json')['url'];url=read('data/metadata/E980_source_spec.json')['url']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E979','E980').replace(oldurl,url)
 if name in ['E979_blob_csv_A.py','E979_blob_csv_B.py']:
  a=s.index(" if text.startswith")if name.endswith('_A.py')else s.index(" if text[:1]")
  b=s.index('\ndef inspect_packet',a)
  if name.endswith('_A.py'):
   tail=''' if '\\0'in text or len(text)>4860:raise ValueError('document NUL/scalar cap')
 crlf=text.count('\\r\\n')
 return dict(reported_blob_SHA1=x['sha'],reported_URL=x['url'],reported_size=x['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=len(x['content'])-len(compact),UTF8_document=text,document_scalars=len(text),document_BOM_present=text.startswith('\\ufeff'),raw_line_endings=dict(CRLF=crlf,LF=text.count('\\n')-crlf,CR=text.count('\\r')-crlf),document_bytes_and_whitespace_preserved=True,no_semantic_or_native_admission=True,prediction_pass=bool(text),P1='PINNED_UTF8_DOCUMENT_READY_ONLY'if text else'PINNED_UTF8_DOCUMENT_EMPTY')
'''
  else:
   tail=''' if any(c=='\\0'for c in text)or len(text)>4860:raise ValueError('document bounds')
 crlf=lf=cr=0;j=0
 while j<len(text):
  if text[j]=='\\r':
   if j+1<len(text)and text[j+1]=='\\n':crlf+=1;j+=2;continue
   cr+=1
  elif text[j]=='\\n':lf+=1
  j+=1
 return dict(reported_blob_SHA1=data['sha'],reported_URL=data['url'],reported_size=data['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed,UTF8_document=text,document_scalars=len(text),document_BOM_present=text[:1]=='\\ufeff',raw_line_endings=dict(CRLF=crlf,LF=lf,CR=cr),document_bytes_and_whitespace_preserved=True,no_semantic_or_native_admission=True,prediction_pass=len(text)>0,P1='PINNED_UTF8_DOCUMENT_READY_ONLY'if len(text)>0 else'PINNED_UTF8_DOCUMENT_EMPTY')
'''
  s=s[:a]+tail+s[b:];s=s.replace('metadata_table','document')
 if name=='E979_qualification_helpers.py':
  a=s.index('def csv_bytes(');b=s.index('\ndef blob(',a);s=s[:a]+"def csv_bytes(negative=False):return b''if negative else b'Owned metadata role document.'\n"+s[b:]
 if name=='qualify_E979.py':
  a=s.index('def metadata(');b=s.index('sources={}',a);s=s[:a]+(R/'tools/E980_document_cases.txt').read_text('utf8')+'\n'+s[b:]
  s=s.replace('from tools.E980_runtime import qualify as qualify_runtime','from tools.E980_runtime import qualify as qualify_runtime\nfrom tools.E980_notes_qualification import qualify as qualify_notes')
  s=s.replace("runtime_qualification=qualify_runtime(),cases=cases","runtime_qualification=qualify_runtime(),documentary_note_qualification=qualify_notes(),cases=cases")
 if name=='freeze_E979.py':s=s.replace("assert q['runtime_qualification']['status']=='PASS';","assert q['documentary_note_qualification']['status']=='PASS'and q['runtime_qualification']['status']=='PASS';")
 if name=='close_E979.py':
  s=s.replace('E980_PINNED_CONTROL_METADATA_REPORT.md','E980_PINNED_README_ROLE_REPORT.md').replace("projection['metadata_table']","projection['document']")
  s=s.replace("metadata_data_records=inv['data_record_count']if inv else None","document_scalars=inv['document_scalars']if inv else None").replace('decoded_metadata_SHA256','decoded_document_SHA256').replace('whole_returned_tree_JSON_machine_access','whole_returned_blob_JSON_machine_access')
  needle="plan=io.read('data/metadata/E980_closure_plan.json')";assert needle in s
  s=s.replace(needle,"from tools.E980_notes_A import check as noteA\nfrom tools.E980_notes_B import check as noteB\nnotes=io.read('data/metadata/E980_human_documentary_notes.json');document=a['projection']['document']['UTF8_document'];note=noteA(document,notes);assert note==noteB(document,notes);io.write(io.BASE+'/documentary_note_audit.json',note)\n"+needle)
  s=s.replace('E978_original_freeze_partial_and_absences_preserved=True,','E978_original_freeze_partial_and_absences_preserved=True,public_native_or_protected_quarantine=notes[\'public_native_example_or_membership_unclear\'],')
  s=s.replace("extra=['logs/storage_resume_2026_10_03/OP_E980_code_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E980_code_preparation_v1_guard.json']","extra=[]")
  needle="assert '278 closed scopes/23 originalP0partials'in s;s=s.replace('278 closed scopes/23 originalP0partials','279 closed scopes/23 originalP0partials',1);at=s.index('## Latest E978')";assert needle in s;s=s.replace(needle,"assert '279 closed scopes/23 originalP0partials'in s;s=s.replace('279 closed scopes/23 originalP0partials','280 closed scopes/23 originalP0partials',1);at=s.index('## Latest E979')")
  s=s.replace('279closed/23originalpartials','280closed/23originalpartials').replace('pinned metadata-table Git blob GET','pinned role-documentation Git blob GET').replace('Metadata table only/no participant text or native admission','First-party role documentation only/no participant or native admission').replace('One bounded pinned-blob GET; independent base64/CSV/content-identity checks, no participant text','One pinned document GET; independent UTF8/content identity and literal-note checks, no participant text')
 if name.endswith('.py'):ast.parse(s)
 (R/'tools'/name.replace('E979','E980')).open('xb').write(s.encode())
for name in ['E980_notes_A.py','E980_notes_B.py','E980_notes_qualification.py']:ast.parse((R/'tools'/name).read_text('utf8'))
write('data/metadata/E980_code_preparation.json',dict(utc=now(),preparation_version=2,inherited_working_guard_convention_no_failed_v1_created=True,templates={p:sha(p)for p in ['tools/'+n for n in names]},independent_blob_decoders_and_document_frames=True,one_observer_two_literal_note_validators=True,no_source_request=True,all_old_partial_absences_preserved=True))
print('E980 pinned document and attributed-note pipeline prepared before request; no role truth inferred.')
