from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E978_preregistration.json')['bindings'].items():assert sha(p)==h,p
oldurl='https://api.github.com/repos/danielgaskell/voynich/git/trees/HEAD?recursive=1';url=read('data/metadata/E978_source_spec.json')['url']
names=['E977_request.py','E977_packet.py','E977_headers_A.py','E977_headers_B.py','E977_io.py','E977_driver.py','E977_worker.py','E977_actual_driver_entry.py','E977_fixture_source_worker.py','E977_qualification_helpers.py','authorize_E977_call.py','build_E977_OP.py','final_E977.py','freeze_E977.py','issue_E977_launch_permit.py','prepare_E977_reading.py','record_E977_reading.py','qualify_E977.py','qualify_E977_outer.py','close_E977.py','prepare_E977_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E977','E978').replace(oldurl,url)
 if name=='E977_worker.py':s=s.replace('E978_tree_A','E978_blob_csv_A').replace('E978_tree_B','E978_blob_csv_B')
 if name=='E977_qualification_helpers.py':
  s=s.replace('import sys,json,urllib.error,http.client','import sys,json,urllib.error,http.client,hashlib,base64')
  a=s.index('Q=');b=s.index('\ndef body(c):',a)
  s=s[:a]+'''Q=io.BASE+'/qualification'
def csv_bytes(negative=False):return b'sample,group\\nowned1,early\\n' if negative else b'sample,group\\nowned1,early\\nowned2,public\\n'
def blob(payload):
 h=hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\\0'+payload).hexdigest()
 return dict(sha=h,node_id='OwnedNode',size=len(payload),url='https://api.github.com/repos/danielgaskell/voynich/git/blobs/'+h,content=base64.b64encode(payload).decode(),encoding='base64'),dict(blob_SHA1=h,bytes=len(payload))
def catalogue(negative=False):return blob(csv_bytes(negative))[0]
def pin_for(c):return blob(csv_bytes(c.get('negative',False)))[1]
'''+s[b:]
  s=s.replace("p=acquire(folder,o);assert", "p=acquire(folder,o);io.write(folder+'/owned_pin.json',pin_for(c or{}));assert")
 if name=='E977_fixture_source_worker.py':
  s=s.replace('import Opener','import Opener,pin_for').replace('acquire(out,o);assert',"acquire(out,o);io.write(out+'/owned_pin.json',pin_for(io.read(case)));assert")
 if name=='qualify_E977.py':
  s=s.replace('E978_tree_A','E978_blob_csv_A').replace('E978_tree_B','E978_blob_csv_B').replace('catalogue,packet,Q,URL','catalogue,packet,Q,URL,blob')
  a=s.index('def metadata(');b=s.index('sources={}',a);s=s[:a]+(R/'tools/E978_blob_csv_cases.txt').read_text('utf8')+'\n'+s[b:]
 if name=='freeze_E977.py':
  s=s.replace('import sys,subprocess,ast,json,hashlib,re,datetime,urllib.request,ssl,http.client','import sys,subprocess,ast,json,hashlib,re,datetime,urllib.request,ssl,http.client,csv,base64,_csv,binascii')
  s=s.replace('http.client.__file__}', 'http.client.__file__,csv.__file__,base64.__file__,_csv.__file__,binascii.__file__}')
 if name=='authorize_E977_call.py':s=s.replace('exclusive one-HEAD/no-body intent','exclusive one-GET/pinned-blob intent')
 if name=='prepare_E977_stage_manifest_OP.py':s=s.replace('actual_BUILD_reserved_HEAD_after_release','actual_BUILD_reserved_GET_after_release').replace('no HEAD or body request','no actual GET or blob request')
 if name=='freeze_E977.py':s=s.replace('HEAD-only client/config','GET pinned-blob client/config')
 if name=='record_E977_reading.py':s=s.replace('repository tree metadata only; no file contents or raw header read','pinned metadata table only; no participant transcription archive or raw header read')
 if name=='close_E977.py':
  s=s.replace('E978_HUMAN_CONTROL_TREE_REPORT.md','E978_PINNED_CONTROL_METADATA_REPORT.md').replace("projection['inventory']","projection['metadata_table']")
  s=s.replace("root_reported_tree_SHA1=inv['root_tree_reported_SHA1']if inv else None,human_metadata_nodes=len(inv['human_nodes'])if inv else None,human_omitted_metadata_nodes=inv['human_omitted_nodes']if inv else None", "reported_blob_SHA1=inv['reported_blob_SHA1']if inv else None,decoded_metadata_SHA256=inv['decoded_SHA256']if inv else None,metadata_data_records=inv['data_record_count']if inv else None")
  s=s.replace('participant_file_contents_not_acquired=True','designated_participant_transcription_archive_not_acquired=True').replace('source_pointer_from_provisional_E976_reading_not_independent_corroboration','source_pointer_from_E977_metadata_not_independent_corroboration').replace('no_article_or_control_or_native_content_request=True','no_designated_participant_or_native_archive_request=True')
  s=s.replace('277 closed scopes/22 originalP0partials','278 closed scopes/22 originalP0partials') if False else s
  s=s.replace("assert '276 closed scopes/22 originalP0partials'in s;s=s.replace('276 closed scopes/22 originalP0partials','277 closed scopes/22 originalP0partials',1);at=s.index('## Latest E976')", "assert '277 closed scopes/22 originalP0partials'in s;s=s.replace('277 closed scopes/22 originalP0partials','278 closed scopes/22 originalP0partials',1);at=s.index('## Latest E977')")
  s=s.replace('277closed/22originalpartials','278closed/22originalpartials').replace('reported-repository Git tree metadata GET','pinned metadata-table Git blob GET').replace('Candidate inventory only/no payload or native admission','Metadata table only/no participant text or native admission').replace('One bounded tree metadata GET; separate strict tree validators, no file contents','One bounded pinned-blob GET; independent base64/CSV/content-identity checks, no participant text')
 ast.parse(s);(R/'tools'/name.replace('E977','E978')).open('xb').write(s.encode())
for name in ['tools/E978_blob_csv_A.py','tools/E978_blob_csv_B.py']:ast.parse((R/name).read_text('utf8'))
write('data/metadata/E978_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},new_independent_base64_and_CSV_paths=True,owned_fixture_pins_explicit_in_qualification_only=True,actual_target_pin_always_frozen_spec=True,E976_absences_preserved=True,no_source_request=True))
print('E978 pinned blob/CSV pipeline prepared; independent decoding paths, no source acquisition.')
