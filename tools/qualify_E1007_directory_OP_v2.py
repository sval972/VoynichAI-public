from pathlib import Path
import sys,struct,io as buffer,zipfile,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_zip_A import inspect_zip as A
from tools.E1007_zip_B import inspect_zip as B
from tools.E1007_owned_packets import archive
root=io.BASE+'/qualification/directory_v2';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
def check(name,raw):
 p=root+'/'+name+'.zip';io.local(p).open('xb').write(raw);a=A(raw);b=B(raw);assert a==b,name;assert a['member_payload_decompressions']==0
 for row in a['members']:
  nb=bytes.fromhex(row['original_name_hex']);assert len(nb)==row['original_name_bytes']and hashlib.sha256(nb).hexdigest()==row['original_name_SHA256']
 good.append(name);return a
check('stored',archive());check('deflate',archive(method=8));a=check('empty',archive([]));assert a['directory_member_count']==0
a=check('duplicates',archive(['same','same']));assert a['duplicate_member_name_groups_count']==1
a=check('Unicode',archive(['é/界.txt']));assert a['members'][0]['name']=='é/界.txt'
raw=archive(['../a','/a','a~b','a:b']);assert raw.count(b'a~b')==2;raw=raw.replace(b'a~b',b'a'+bytes([92])+b'b');a=check('unsafe',raw);assert all(not r['safe_relative_path']for r in a['members'])
b=buffer.BytesIO()
with zipfile.ZipFile(b,'w')as z:
 for name,mode in [('link',0o120777),('fifo',0o010644),('folder/',0o040755)]:
  v=zipfile.ZipInfo(name);v.create_system=3;v.external_attr=mode<<16;v.extra=struct.pack('<HH4s',0xcafe,4,b'ABCD');v.comment=b'Owned member';z.writestr(v,b'Owned')
a=check('special_extra_comment',b.getvalue());assert a['members'][0]['reported_symlink']and a['members'][1]['reported_special_file']
raw=bytearray(archive(['a']));cd=raw.index(b'PK\x01\x02');raw[30]=0x82;raw[cd+46]=0x82;a=check('CP437',bytes(raw));assert a['members'][0]['name']=='é'and a['members'][0]['original_name_hex']=='82'
raw=bytearray(archive(['a']));cd=raw.index(b'PK\x01\x02');struct.pack_into('<H',raw,cd+10,99);a=check('unsupported_method_metadata',bytes(raw));assert not a['members'][0]['compression_supported']
raw=bytearray(archive(['a']));start=31;raw[start]^=1;a=check('corrupt_payload_directory_still_passes',bytes(raw));assert a['reported_member_CRCs_not_verified']
def refuse(name,raw):
 io.local(root+'/'+name+'.zip').open('xb').write(raw)
 for f in [A,B]:
  try:f(raw)
  except(ValueError,UnicodeError,OverflowError):pass
  else:raise AssertionError(name)
 bad.append(name)
base=archive(['a']);cd=base.index(b'PK\x01\x02');end=base.rindex(b'PK\x05\x06')
for name,offset,fmt,value in [('central_sig',cd,'4s',b'BAD!'),('count',end+10,'H',2),('offset',end+16,'I',1),('ZIP64',end+10,'H',65535),('encrypted',cd+8,'H',1),('multi_disk',end+4,'H',1),('name_zero',cd+46,'B',0),('UTF8_invalid',cd+8,'H',2048),('member_offset',cd+42,'I',cd)]:
 raw=bytearray(base);struct.pack_into('<'+fmt,raw,offset,value)
 if name=='UTF8_invalid':raw[cd+46]=255
 refuse(name,bytes(raw))
for name,raw in [('short',base[:10]),('truncated',base[:-1]),('tail',base+b'x'),('prefix',b'x'+base),('not_zip',b'owned LFS pointer')]:refuse(name,raw)
paths=['tools/E1007_zip_A.py','tools/E1007_zip_B.py','tools/E1007_owned_packets.py','tools/qualify_E1007_directory_OP_v2.py']
io.write(io.BASE+'/directory_qualification.json',dict(utc=io.now(),status='PASS',cases=good,refusals=bad,zero_member_opens_by_readers=True,corrupt_payload_does_not_validate_integrity=True,bindings={p:io.sha(p)for p in paths}));print('E1007 independent directory qualifiers PASS',len(good),len(bad))
