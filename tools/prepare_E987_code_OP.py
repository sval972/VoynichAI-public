from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E987_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E986_io.py','E986_driver.py','E986_worker.py','E986_actual_driver_entry.py','final_E986.py','qualify_E986_outer.py','build_E986_OP.py','issue_E986_launch_permit.py','prepare_E986_reading.py','record_E986_reading.py','E986_runtime.py','prepare_E986_owned_presentation_OP.py','prepare_E986_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E986','E987')
 if name=='E986_io.py':
  s=s.replace("for path,h in read(REG)['local_input_hash_bindings'].items():assert sha(path)==h,path", "for path,h in read(REG)['local_input_hash_bindings'].items():assert sha(path)==h,path")
 if name=='E986_driver.py':
  s=s.replace("before=io.sha(source);actors=[];values=[]","before=io.sha(source);actors=[];values=[]\n from tools.E987_source_bindings import snapshot\n source_bindings=snapshot(io.read(source));")
  s=s.replace("assert io.sha(source)==before;projection", "assert io.sha(source)==before and snapshot(io.read(source))==source_bindings;projection")
  s=s.replace("('cached_Git_metadata_DEVELOPMENT_not_payload_role_or_commit_authentication',True)","('local_source_bindings',source_bindings),('candidate_source_DEVELOPMENT_not_role_or_commit_authentication',True)")
 if name=='E986_worker.py':
  s=s.replace('E987_tree_A','E987_content_A').replace('E987_tree_B','E987_content_B').replace('CACHED_TREE_OR_ANCHOR_CONTRACT_REFUSAL','PAIR_PACKET_OR_SPEC_CONTRACT_REFUSAL')
 if name=='issue_E986_launch_permit.py':s=s.replace("['run','independent_audit.json','raw']","['run','independent_audit.json','source_controller_terminal.json','tool_intent.json']")
 if name=='prepare_E986_stage_manifest_OP.py':
  needle="('final','final_E987.py','final')"
  s=s.replace(needle,"('authorize','authorize_E987_call.py','authorize_call'),('source','acquire_E987.py','source'),"+needle)
  s=s.replace('nine_checked_stages=True','eleven_checked_stages=True')
 if name=='final_E986.py':
  s=s.replace("else:io.permit();assert config==", "else:io.permit();io.guard('OP_E987_source_v1');assert config==")
 ast.parse(s);(R/'tools'/name.replace('E986','E987')).open('xb').write(s.encode())
for suffix in ['A','B']:
 name='E979_headers_'+suffix+'.py';s=(R/'tools'/name).read_text(encoding='utf8').replace('2**20','131072').replace('1048576','131072');(R/'tools'/name.replace('E979','E987')).open('xb').write(s.encode())
 name='E983_blob_csv_'+suffix+'.py';s=(R/'tools'/name).read_text(encoding='utf8');s=s[s.index('"""'):s.index('\ndef inspect_packet')];s=s.replace('danielgaskell/voynich','chirila/Voynich-public').replace('2**20','131072').replace('1048576','131072');s=s[:s.index(" text=payload.decode('utf8')")]
 if suffix=='A':
  s+=''' identity=dict(reported_blob_SHA1=x['sha'],reported_URL=x['url'],reported_size=x['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=len(x['content'])-len(compact))
 try:text=payload.decode('utf8')
 except UnicodeError:return dict(**identity,UTF8_valid=False,NUL_present=None,format_pass=False,format=None)
 c=text.count('\\r\\n');parts=text.split('\\n')
 metrics=dict(scalars=len(text),BOM_present=text.startswith('\\ufeff'),CRLF=c,LF=text.count('\\n')-c,CR=text.count('\\r')-c,HT=text.count('\\t'),LF_segments=len(parts),empty_LF_segments=sum(x==''for x in parts),nonempty_LF_segments=sum(x!=''for x in parts),terminal_LF=text.endswith('\\n'))
 return dict(**identity,UTF8_valid=True,NUL_present='\\0'in text,format_pass='\\0'not in text,format=metrics)
'''
 else:
  s+=''' identity=dict(reported_blob_SHA1=data['sha'],reported_URL=data['url'],reported_size=data['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed)
 try:text=payload.decode('utf8')
 except UnicodeError:return dict(**identity,UTF8_valid=False,NUL_present=None,format_pass=False,format=None)
 crlf=lf=cr=ht=0;j=0
 while j<len(text):
  if text[j]=='\\r':
   if j+1<len(text)and text[j+1]=='\\n':crlf+=1;j+=2;continue
   cr+=1
  elif text[j]=='\\n':lf+=1
  elif text[j]=='\\t':ht+=1
  j+=1
 empties=0;segment_length=0
 for ch in text:
  if ch=='\\n':empties+=int(segment_length==0);segment_length=0
  else:segment_length+=1
 empties+=int(segment_length==0);total=crlf+lf+1
 metrics=dict(scalars=len(text),BOM_present=text[:1]=='\\ufeff',CRLF=crlf,LF=lf,CR=cr,HT=ht,LF_segments=total,empty_LF_segments=empties,nonempty_LF_segments=total-empties,terminal_LF=text[-1:]=='\\n')
 return dict(**identity,UTF8_valid=True,NUL_present=any(ch=='\\0'for ch in text),format_pass=all(ch!='\\0'for ch in text),format=metrics)
'''
 s+='''
def inspect_problem(spec,diagnostic_path):
 from tools import E987_io as env
 from tools.E987_packet import load
 from tools.E987_headers_SUFFIX import decide
 from tools.E987_source_bindings import validate_spec
 validate_spec(spec)
 rows=[]
 for index,pin in enumerate(spec['sources']):
  path=spec['private_root']+'/'+str(index)+'/packet.json';p,root=load(path,pin['url']);d=decide(p['response_status'],p['header_pairs'])
  if d!=p['header_decision']:raise ValueError('header decision disagreement')
  meta={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type','close_error_type']};meta.update(role=pin['role'],repository_path=pin['repository_path'],header_decision=d,identity=None,content_contract='SOURCE_UNASSESSED')
  if p['source_status']=='COMPLETE_ENTITY'and p['response_url']==pin['url']and d['status']=='HEADER_READY':
   try:n=normalize((root/'entity.bin').read_bytes(),dict(blob_SHA1=pin['blob_SHA1'],bytes=pin['bytes']))
   except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):meta['content_contract']='CONTENT_CONTRACT_REFUSAL'
   else:meta.update(identity=n,content_contract='EXACT_OBJECT_FORMAT_PASS'if n['format_pass']else'EXACT_OBJECT_FORMAT_FAIL')
  rows.append(meta)
 values=[None if v['identity']is None else v['identity']['format_pass']for v in rows]
 pred=None if any(v is None for v in values)else all(values)
 result=dict(sources=rows,prediction_pass=pred,P1='PAIR_SOURCE_UNASSESSED'if pred is None else'PAIR_EXACT_UTF8_NO_NUL'if pred else'PAIR_EXACT_OBJECT_FORMAT_FAIL',candidate_roles_and_native_membership_not_verified=True,no_body_display_or_physical_control_admission=True)
 env.write(diagnostic_path,dict(metadata_only=True,result=result));return result
'''.replace('SUFFIX',suffix)
 ast.parse(s);(R/'tools'/('E987_content_'+suffix+'.py')).open('xb').write(s.encode())
name='E979_packet.py';s=(R/'tools'/name).read_text(encoding='utf8').replace('E979','E987').replace('def load(path):','def load(path,expected_url):').replace("'https://api.github.com/repos/danielgaskell/voynich/git/blobs/cc34c01319d30fe66310765e54d97fca6a279264'",'expected_url')
s=s.replace("('entity.bin','complete_entity_bytes','complete_entity_SHA256',2**20)","('entity.bin','complete_entity_bytes','complete_entity_SHA256',131072)").replace("('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',2**20+1)","('partial_entity.bin','partial_entity_bytes','partial_entity_SHA256',131073)").replace("p['partial_entity_bytes']!=2**20+1","p['partial_entity_bytes']!=131073")
ast.parse(s);(R/'tools/E987_packet.py').open('xb').write(s.encode())
write('data/metadata/E987_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names+['E979_headers_A.py','E979_headers_B.py','E983_blob_csv_A.py','E983_blob_csv_B.py','E979_packet.py']},content_bodies_not_returned_or_saved_in_tracked_outputs=True,independent_base64_and_format_scans=True,no_source_request=True))
print('E987 fixed metadata-only two-object framework prepared; no source acquisition.')
