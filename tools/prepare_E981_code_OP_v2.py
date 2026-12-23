from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E981_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E979_request.py','E979_packet.py','E979_headers_A.py','E979_headers_B.py','E979_io.py','E979_driver.py','E979_worker.py','E979_actual_driver_entry.py','E979_fixture_source_worker.py','E979_qualification_helpers.py','E979_blob_csv_A.py','E979_blob_csv_B.py','E979_runtime.py','authorize_E979_call.py','build_E979_OP.py','final_E979.py','freeze_E979.py','issue_E979_launch_permit.py','prepare_E979_reading.py','record_E979_reading.py','qualify_E979.py','qualify_E979_outer.py','close_E979.py','prepare_E979_stage_manifest_OP.py']
oldurl=read('data/metadata/E979_source_spec.json')['url'];url=read('data/metadata/E981_source_spec.json')['url']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E979','E981').replace(oldurl,url)
 if name in ['E979_blob_csv_A.py','E979_blob_csv_B.py']:
  s=s.replace('def normalize(raw,pin):','def decode_exact_blob(raw,pin):');a=s.index(" text=payload.decode('utf8')");b=s.index('\ndef inspect_packet',a);isA=name.endswith('_A.py');root='x'if isA else'data';removed="len(x['content'])-len(compact)"if isA else'removed'
  s=s[:a]+f" return payload,dict(reported_blob_SHA1={root}['sha'],reported_URL={root}['url'],reported_size={root}['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed={removed})\n\ndef normalize(raw,pin,ids):\n from tools.E981_zip_{'A'if isA else'B'} import inspect_zip\n payload,identity=decode_exact_blob(raw,pin);directory=inspect_zip(payload,ids);return dict(**identity,**directory)\n"+s[b:]
  needle='n=normalize'if isA else'table=normalize';at=s.index(' '+needle,s.index('def inspect_packet'))
  parent='root'if isA else'folder';ioalias='env'
  ins=f" if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):ids=env.read(({parent}/'owned_metadata_ids.json').relative_to(env.R).as_posix())['ids']\n else:\n  idspec=env.read('data/metadata/E981_source_spec.json');ids=env.read(idspec['metadata_id_path'])['ids'];assert len(ids)==45\n"
  s=s[:at]+ins+s[at:];s=s.replace('read_bytes(),pin)','read_bytes(),pin,ids)').replace('read_bytes(),expected)','read_bytes(),expected,ids)').replace('metadata_table','zip_directory').replace('UNASSESSED_PINNED_METADATA_SOURCE','UNASSESSED_PINNED_ARCHIVE_SOURCE')
 if name=='E979_qualification_helpers.py':
  s=s.replace('import sys,json,urllib.error,http.client,hashlib,base64','import sys,json,urllib.error,http.client,hashlib,base64,zipfile,io,struct,binascii')
  a=s.index('def csv_bytes(');b=s.index('\ndef blob(',a)
  s=s[:a]+'''def make_zip(entries,compression=8,archive_comment=b''):
 buffer=io.BytesIO()
 with zipfile.ZipFile(buffer,'w')as z:
  z.comment=archive_comment
  for name,payload,options in entries:
   v=zipfile.ZipInfo(name,(2022,1,1,0,0,0));v.create_system=3;v.compress_type=compression;v.external_attr=((0o040755<<16)|16)if name.endswith('/')else(0o100644<<16)
   for key,value in options.items():setattr(v,key,value)
   z.writestr(v,payload)
 return buffer.getvalue()
def csv_bytes(negative=False):return make_zip([(n,b'Owned invented text\\n',{})for n in(['Owned - A.txt']if negative else['Owned - A.txt','Owned - B.txt'])])
def ids_for(c):return dict(ids=['Owned - A','Owned - B'])
'''+s[b:]
  s=s.replace("io.write(folder+'/owned_pin.json',pin_for(c or{}));assert","io.write(folder+'/owned_pin.json',pin_for(c or{}));io.write(folder+'/owned_metadata_ids.json',ids_for(c or{}));assert")
 if name=='E979_fixture_source_worker.py':s=s.replace('Opener,pin_for','Opener,pin_for,ids_for').replace("io.write(out+'/owned_pin.json',pin_for(io.read(case)));assert","io.write(out+'/owned_pin.json',pin_for(io.read(case)));io.write(out+'/owned_metadata_ids.json',ids_for(io.read(case)));assert")
 if name=='E979_runtime.py':s=s.replace('import sys,hashlib,json,re,datetime,urllib.request,ssl,http.client,csv,base64,_csv,binascii','import sys,hashlib,json,re,datetime,urllib.request,ssl,http.client,csv,base64,_csv,binascii,zipfile,struct').replace('csv,base64,_csv,binascii]','csv,base64,_csv,binascii,zipfile,struct]')
 if name=='qualify_E979.py':
  s=s.replace('import sys,copy,json','import sys,copy,json,struct,binascii').replace('catalogue,packet,Q,URL,blob','catalogue,packet,Q,URL,blob,make_zip')
  a=s.index('def metadata(');b=s.index('sources={}',a);s=s[:a]+(R/'tools/E981_zip_cases.txt').read_text('utf8')+'\n'+s[b:]
 if name=='prepare_E979_reading.py':
  s=s.replace('import sys,json','import sys,json,copy')
  needle="v={k:a[k]for k in ['P0','P1','prediction_pass','projection','all_owned_children_ended']};text=";assert needle in s
  replacement="""v={k:a[k]for k in ['P0','P1','prediction_pass','projection','all_owned_children_ended']};v=copy.deepcopy(v)
if v['projection']and v['projection']['zip_directory']:
 directory=v['projection']['zip_directory'];rows=directory.pop('members');directory['human_members']=rows[:32];directory['human_omitted_members']=max(0,len(rows)-32)
 from tools.E981_blob_csv_A import decode_exact_blob as decodeA
 from tools.E981_blob_csv_B import decode_exact_blob as decodeB
 raw=io.local(io.BASE+'/raw/entity.bin').read_bytes();spec=io.read('data/metadata/E981_source_spec.json');pin=dict(blob_SHA1=spec['pinned_blob_SHA1'],bytes=spec['pinned_decoded_bytes']);payload,meta=decodeA(raw,pin);other,metaB=decodeB(raw,pin);assert payload==other and meta==metaB and meta['decoded_SHA256']==directory['decoded_SHA256']
 io.local(io.BASE+'/retained_source').mkdir(exist_ok=False);target=io.BASE+'/retained_source/archive.zip';io.local(target).open('xb').write(payload);assert io.sha(target)==meta['decoded_SHA256']and io.local(target).stat().st_size==spec['pinned_decoded_bytes']
text="""
  s=s.replace(needle,replacement)
 if name=='close_E979.py':
  s=s.replace('E981_PINNED_CONTROL_METADATA_REPORT.md','E981_PINNED_ZIP_MANIFEST_REPORT.md').replace("projection['metadata_table']","projection['zip_directory']").replace('decoded_metadata_SHA256','decoded_archive_SHA256').replace("metadata_data_records=inv['data_record_count']if inv else None","directory_members=inv['directory_member_count']if inv else None")
  s=s.replace("extra=['logs/storage_resume_2026_10_03/OP_E981_code_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E981_code_preparation_v1_guard.json']","extra=[]")
  needle="assert '278 closed scopes/23 originalP0partials'in s;s=s.replace('278 closed scopes/23 originalP0partials','279 closed scopes/23 originalP0partials',1);at=s.index('## Latest E978')";assert needle in s;s=s.replace(needle,"assert '280 closed scopes/23 originalP0partials'in s;s=s.replace('280 closed scopes/23 originalP0partials','281 closed scopes/23 originalP0partials',1);at=s.index('## Latest E980')")
  s=s.replace('279closed/23originalpartials','281closed/23originalpartials').replace('pinned metadata-table Git blob GET','pinned ZIP-directory Git blob GET').replace('Metadata table only/no participant text or native admission','Directory-name relation only/no decompression or native admission').replace('One bounded pinned-blob GET; independent base64/CSV/content-identity checks, no participant text','One pinned ZIP blob GET; independent directory readers, literal-ID relation and no member decompression')
 if name.endswith('.py'):ast.parse(s)
 (R/'tools'/name.replace('E979','E981')).open('xb').write(s.encode())
for name in ['E981_zip_A.py','E981_zip_B.py']:ast.parse((R/'tools'/name).read_text('utf8'))
write('data/metadata/E981_code_preparation.json',dict(utc=now(),preparation_version=2,inherited_working_guard_convention=True,templates={p:sha(p)for p in ['tools/'+n for n in names]},independent_directory_algorithms_and_blob_decoders=True,retained_raw_archive_bytes_after_final_before_one_reading=True,no_member_payload_decompression=True,no_source_request=True))
print('E981 pinned ZIP-directory/literal-ID pipeline prepared; no source or member payload opened.')
