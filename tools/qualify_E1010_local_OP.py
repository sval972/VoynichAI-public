from pathlib import Path
import sys,io as buffer,zipfile,struct,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1007_zip_A import inspect_zip as ZA
from tools.E1007_zip_B import inspect_zip as ZB
from tools.E1010_local_A import inspect as A
from tools.E1010_local_B import inspect as B
root=io.BASE+'/qualification/local';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
class Nonseek(buffer.BytesIO):
 def seekable(self):return False
 def seek(self,*a):raise OSError('Owned no seek')
def make(method=0,stream=False,name='owned/nested.bin',extra=b''):
 f=Nonseek()if stream else buffer.BytesIO()
 with zipfile.ZipFile(f,'w',compression=method)as z:
  info=zipfile.ZipInfo(name);info.compress_type=method;info.extra=extra;z.writestr(info,b'Owned\0binary bytes')
 return f.getvalue()
def check(name,raw):
 io.local(root+'/'+name+'.zip').open('xb').write(raw);a=ZA(raw);b=ZB(raw);assert a==b;row=a['members'][0];left=A(raw,row,a['central_directory_offset']);right=B(raw,row,b['central_directory_offset']);assert left==right;good.append(name);return a,left
check('stored',make());check('deflate',make(8));check('UTF8',make(8,name='owned/é界.bin'));check('extra',make(8,extra=struct.pack('<HH4s',0xcafe,4,b'ABCD')))
d,local=check('signed_descriptor',make(8,True));raw=make(8,True);end=local['compressed_end'];assert raw[end:end+4]==b'PK\x07\x08';unsigned=bytearray(raw[:end]+raw[end+4:]);eocd=unsigned.rindex(b'PK\x05\x06');struct.pack_into('<I',unsigned,eocd+16,d['central_directory_offset']-4);check('unsigned_descriptor',bytes(unsigned))
base=make(8);meta=ZA(base);row=meta['members'][0];central=meta['central_directory_offset']
def refuse(name,raw,edited=None):
 io.local(root+'/'+name+'.bin').open('xb').write(raw);r=copy.deepcopy(row)if edited is None else edited
 for f in [A,B]:
  try:f(raw,r,central)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,struct.error):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,offset,fmt,value in [('signature',0,'4s',b'BAD!'),('version',4,'H',99),('flags',6,'H',1),('method',8,'H',99),('time',10,'H',1),('CRC',14,'I',1),('compressed_size',18,'I',1),('uncompressed_size',22,'I',1),('name_length',26,'H',1),('extra_length',28,'H',65535),('name',30,'B',88)]:
 raw=bytearray(base);struct.pack_into('<'+fmt,raw,offset,value);refuse(name,bytes(raw))
r=copy.deepcopy(row);r['reported_local_header_offset']=central;refuse('bad_offset',base,r)
paths=['tools/E1010_local_A.py','tools/E1010_local_B.py','tools/qualify_E1010_local_OP.py','tools/E1007_zip_A.py','tools/E1007_zip_B.py']
io.write(io.BASE+'/local_qualification.json',dict(utc=io.now(),status='PASS',cases=good,refusals=bad,no_actual_member_or_selection_decode=True,bindings={p:io.sha(p)for p in paths}));print('E1010 independent local headers/raw names/sizes/CRC/data-descriptor checks PASS',len(good),len(bad))
