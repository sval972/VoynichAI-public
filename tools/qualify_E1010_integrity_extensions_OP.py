from pathlib import Path
import sys,zipfile,io as buffer,copy,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_owned_inputs import bind
from tools.E1010_owned_PNG import make,chunk
from tools.E1010_integrity_A import project as A
from tools.E1010_integrity_B import project as B
from tools.E1007_zip_A import inspect_zip as ZA
from tools.E1007_zip_B import inspect_zip as ZB
root=io.BASE+'/qualification/integrity_extensions';io.local(root).mkdir(parents=True,exist_ok=False);good=[];refusals=[]
class Nonseek(buffer.BytesIO):
 def seekable(self):return False
 def seek(self,*a):raise OSError('Owned streaming fixture')
def compare(name,p,secondary=True):
 a,ar,af,ad=A(p,root+'/'+name+'_A',True);b,br,bf,bd=B(p,root+'/'+name+'_B',True);assert a==b and ar==br and ad==bd and a['prediction_pass']is True and a['secondary_format_prediction_pass']is secondary,name
 for left,right in zip(af,bf):assert io.local(left['path']).read_bytes()==io.local(right['path']).read_bytes()
 good.append(name);return a
p=bind(root+'/exact_document_input',documents=[b'X'*3072]+[b'Owned\n'for _ in range(7)]);compare('exact_document',p)
p=bind(root+'/unsupported_PNG_input',PNG=[make(chunks=[chunk(b'ABCD'),chunk(b'IDAT',b'opaque')])]+[make()for _ in range(7)]);compare('unsupported_PNG',p,None)
p=bind(root+'/streaming_input')
for d in p['archives']:
 original=io.local(d['path']).read_bytes();output=Nonseek()
 with zipfile.ZipFile(buffer.BytesIO(original))as src,zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED)as dst:
  for info in src.infolist():dst.writestr(info.filename,src.read(info))
 raw=output.getvalue();io.local(d['path']).write_bytes(raw);a=ZA(raw);assert a==ZB(raw)and all(r['flags']&8 for r in a['members']);d.update(bytes=len(raw),SHA256=io.sha(d['path']),expected_directory_count=a['directory_member_count'],expected_derived_metadata_SHA256=a['all_derived_members_UTF8_SHA256'])
compare('streaming_descriptors',p)
# A corrupted compressed payload is never a positive; returned prefixes/terminals remain.
p=bind(root+'/corrupt_payload_input');d=p['archives'][0];raw=bytearray(io.local(d['path']).read_bytes());v=ZA(bytes(raw));r=v['members'][0];start=r['reported_local_header_offset']+30+r['original_name_bytes'];raw[start]^=255;io.local(d['path']).write_bytes(raw);d.update(SHA256=io.sha(d['path']));assert ZA(bytes(raw))['all_derived_members_UTF8_SHA256']==d['expected_derived_metadata_SHA256']
for role,f in [('A',A),('B',B)]:
 out=root+'/corrupt_payload_'+role;returned=None
 try:returned=f(p,out,True)
 except(ValueError,OSError,EOFError,zipfile.BadZipFile,zlib.error):pass
 else:assert returned[0]['prediction_pass']is not True
 assert io.local(out+'/000_0_intent.json').is_file()and io.local(out+'/000_0_byte_receipt.json').is_file();receipt=io.read(out+'/000_0_byte_receipt.json');assert receipt['complete_EOF_size_CRC_verified']is False
 for terminal in io.local(out).glob('*_terminal.json'):assert io.read(terminal.relative_to(R).as_posix())['child_ended']
 refusals.append(role+'_corrupt_payload_not_positive_with_retention')
# Corrupt descriptor CRC after the payload: both preflight readers refuse before opens.
p=bind(root+'/bad_descriptor_input');d=p['archives'][0];source=io.local(d['path']).read_bytes();output=Nonseek()
with zipfile.ZipFile(buffer.BytesIO(source))as src,zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED)as dst:
 for info in src.infolist():dst.writestr(info.filename,src.read(info))
raw=bytearray(output.getvalue());v=ZA(bytes(raw));r=v['members'][0];stop=30+r['original_name_bytes']+r['reported_compressed_bytes'];assert raw[stop:stop+4]==b'PK\x07\x08';raw[stop+4]^=1;io.local(d['path']).write_bytes(raw);v=ZA(bytes(raw));d.update(bytes=len(raw),SHA256=io.sha(d['path']),expected_directory_count=v['directory_member_count'],expected_derived_metadata_SHA256=v['all_derived_members_UTF8_SHA256'])
for role,f in [('A',A),('B',B)]:
 out=root+'/bad_descriptor_'+role
 try:f(p,out,True)
 except(ValueError,TypeError,KeyError,OSError,EOFError):pass
 else:raise AssertionError('descriptor corruption')
 assert not io.local(out).exists();refusals.append(role+'_descriptor_refused_before_payload')
paths=['tools/E1010_integrity_A.py','tools/E1010_integrity_B.py','tools/E1010_local_A.py','tools/E1010_local_B.py','tools/E1010_owned_inputs.py','tools/qualify_E1010_integrity_extensions_OP.py','experiments/E1010_NATIVE_LITERAL_NAME_PREFLIGHT_ADDENDUM.md'];io.write(io.BASE+'/integrity_extensions_qualification.json',dict(utc=io.now(),status='PASS',complete_cases=good,refusals_with_scope_and_retention_checks=refusals,no_actual_selected_name_or_member_decode=True,bindings={p:io.sha(p)for p in paths}));print('E1010 data descriptors/corruption retention/full-document exactcap extensions PASS.')
