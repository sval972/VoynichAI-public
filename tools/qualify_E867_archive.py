from pathlib import Path
from types import SimpleNamespace
import sys,io,zipfile,struct,zlib,random,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E867_io as io8,E867_archive_producer as ap,E867_archive_reference as aq
from tools.E858_fixtures import make,defaults,locations,DIST
OUT=io8.BASE+'/qualification/archive';io8.local(OUT).mkdir(parents=True);cases=[]
def parse(module,raw):
 rows,blobs,layout=module.archive(raw);records=module.record(blobs,DIST)
 return dict(member_count=len(rows),members=rows,RECORD=records,layout=layout)
p=SimpleNamespace(inspect=lambda raw:parse(ap,raw));q=SimpleNamespace(inspect=lambda raw:parse(aq,raw))
exceptions=(ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError)
def same(label,raw,good=True):
 path=OUT+'/'+str(len(cases)).zfill(3)+'_'+label+'.whl';io8.local(path).open('xb').write(raw);values=[]
 for f in [p.inspect,q.inspect]:
  try:values.append(f(raw))
  except exceptions:values.append(None)
 assert (values[0]is not None)==(values[1]is not None)==good,(label,[None if v is None else v['member_count'] for v in values])
 if good:assert values[0]==values[1],label
 cases.append(label);return path,values[0]
goodpath,base=same('deflated-positive',make());same('stored-positive',make(compression=zipfile.ZIP_STORED));same('data-descriptor-positive',make(descriptor=True));same('unknown-extra-preserved',make(extra=struct.pack('<HH',0xcafe,3)+b'ABC'))
files=defaults();files['open_clip/empty/']=b'';same('directory-not-RECORD-file',make(files))
for label,name in [('traversal','../outside.py'),('absolute','/outside.py'),('empty-component','open_clip//x.py'),('dot-component','open_clip/./x.py'),('colon','C:x.py'),('long-name','x'*257),('Unicode-name','open_clip/é.py')]:
 files=defaults();files[name]=b'SYNTHETIC';same(label,make(files),False)
files=defaults();files['open_clip/A.py']=b'1';files['open_clip/a.py']=b'2';same('casefold-collision',make(files),False);same('duplicate-name',make(duplicate='open_clip/model.py'),False)
same('symlink',make(attributes=('open_clip/model.py',0o120777<<16)),False);same('ZIP64-extra-refused',make(extra=struct.pack('<HH',1,0)),False);same('Unicode-path-alias-extra-refused',make(extra=struct.pack('<HH',0x7075,0)),False)
raw=make();locs,end=locations(raw);name,central,local=next(x for x in locs if x[0]=='open_clip/model.py')
for label,offset,fmt,value in [('multidisk-EOCD',end+4,'<H',1),('multidisk-member',central+34,'<H',1),('ZIP64-needed',central+6,'<H',45),('reserved-needed',central+7,'<B',1),('member-too-large',central+24,'<I',8388609),('local-offset-overlap',central+42,'<I',0)]:
 b=bytearray(raw);struct.pack_into(fmt,b,offset,value);same(label,bytes(b),False)
for label,flag in [('encrypted',1),('unsupported-flag',0x10)]:
 b=bytearray(raw)
 for offset in [central+8,local+6]:struct.pack_into('<H',b,offset,flag)
 same(label,bytes(b),False)
for label,char in [('raw-backslash',b'\\'),('raw-NUL',b'\0')]:
 b=bytearray(raw);position=name.index('/')
 for offset in [central+46+position,local+30+position]:b[offset:offset+1]=char
 same(label,bytes(b),False)
b=bytearray(raw);old=struct.unpack_from('<I',b,central+16)[0]^1
for off in [central+16,local+14]:struct.pack_into('<I',b,off,old)
same('payload-CRC-corrupt',bytes(b),False)
same('truncated',raw[:-1],False);same('trailing-bytes',raw+b'X',False);same('input-cap',b'X'*(8388608+1),False)
files=defaults();files['open_clip/compression_bomb.bin']=b'Z'*1048576;same('compression-ratio-cap',make(files),False)
# Aggregate cap exercised with valid per-file sizes/ratios and compressed input below2MiB.
files=defaults();rng=random.Random(858)
for n in range(5):
 b=bytearray(7*1024**2);b[::64]=rng.randbytes(len(b[::64]));files['opaque_'+str(n)+'.bin']=bytes(b)
b=make(files);assert len(b)<=2097152
with zipfile.ZipFile(io.BytesIO(b)) as z:assert all(i.file_size<=8388608 and (i.file_size==0 or i.file_size<=200*i.compress_size) for i in z.infolist())
same('aggregate-uncompressed-cap',b,False);del files,b
for label,change in [('RECORD-hash',lambda rows:rows[0].__setitem__(1,'sha256='+'A'*43)),('RECORD-size',lambda rows:rows[0].__setitem__(2,'999')),('RECORD-missing',lambda rows:rows.pop(0)),('RECORD-duplicate',lambda rows:rows.append(rows[0].copy())),('RECORD-self-fields',lambda rows:rows[-1].__setitem__(2,'0')),('RECORD-algorithm',lambda rows:rows[0].__setitem__(1,'sha1=UNKNOWN'))]:same(label,make(record_change=change),False)
files=defaults();files['opaque_over_old_cap.bin']=random.Random(867).randbytes(3*1024**2)
large=make(files,compression=zipfile.ZIP_STORED);assert 2**21<len(large)<2**23
same('new_raw_and_compressed_caps_positive',large)
io8.write(io8.BASE+'/qualification_archive.json',dict(utc=io8.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_actual_source_ZIPparse=True,adapted_E858_archive_RECORD_cases=True,new_raw_compressed_cap_positive_above_old_2MiB=True))
print(json.dumps(dict(status='PASS',cases=len(cases))))
