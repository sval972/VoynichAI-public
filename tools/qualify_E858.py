from pathlib import Path
import sys,io,zipfile,struct,zlib,random,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E858_io as io8,E858_contract as p,E858_reference as q,E858_reader as reader
from tools.E858_fixtures import make,defaults,locations,DIST
from tools.run_E858 import pipeline
from tools.E858_verify import check
OUT=io8.BASE+'/qualification';io8.local(OUT).mkdir(parents=True);cases=[]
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
files=defaults();files['open_clip/empty/']=b'';same('directory-not-RECORD-file',make(files));files=defaults();files.pop(DIST+'/LICENSE');_,v=same('missing-exact-license-UNKNOWN',make(files));assert v['metadata']['LICENSE']['present']is False
files=defaults();files.pop('open_clip/model.py');_,v=same('missing-code-path-not-repaired',make(files));assert not next(x for x in v['fixed_code_paths'] if x['path']=='open_clip/model.py')['present']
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
same('truncated',raw[:-1],False);same('trailing-bytes',raw+b'X',False);same('input-cap',b'X'*(2097152+1),False)
files=defaults();files['open_clip/compression_bomb.bin']=b'Z'*1048576;same('compression-ratio-cap',make(files),False)
# Aggregate cap exercised with valid per-file sizes/ratios and compressed input below2MiB.
files=defaults();rng=random.Random(858)
for n in range(5):
 b=bytearray(7*1024**2);b[::64]=rng.randbytes(len(b[::64]));files['opaque_'+str(n)+'.bin']=bytes(b)
b=make(files);assert len(b)<=2097152
with zipfile.ZipFile(io.BytesIO(b)) as z:assert all(i.file_size<=8388608 and (i.file_size==0 or i.file_size<=200*i.compress_size) for i in z.infolist())
same('aggregate-uncompressed-cap',b,False);del files,b
for label,change in [('RECORD-hash',lambda rows:rows[0].__setitem__(1,'sha256='+'A'*43)),('RECORD-size',lambda rows:rows[0].__setitem__(2,'999')),('RECORD-missing',lambda rows:rows.pop(0)),('RECORD-duplicate',lambda rows:rows.append(rows[0].copy())),('RECORD-self-fields',lambda rows:rows[-1].__setitem__(2,'0')),('RECORD-algorithm',lambda rows:rows[0].__setitem__(1,'sha1=UNKNOWN'))]:same(label,make(record_change=change),False)
for label,member,content in [('version-mismatch','METADATA',b'Name: open-clip-torch\nVersion: 2.24.1\n'),('duplicate-nameheader','METADATA',b'Name: open-clip-torch\nName: open-clip-torch\nVersion: 2.24.0\n'),('wrong-tag','WHEEL',b'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: cp312-cp312-win_amd64\n'),('bad-license-UTF8','LICENSE',b'\xff'),('license-cap','LICENSE',b'x'*16385)]:
 files=defaults();files[DIST+'/'+member]=content;same(label,make(files),False)
for member in ['METADATA','WHEEL']:
 files=defaults();files.pop(DIST+'/'+member);same('missing-'+member,make(files),False)
stages=[]
for label in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result']:
 out=OUT+'/stage_'+label
 def owner(cmd,stem,timeout):
  if label=='failed_worker':io8.write(cmd[-1],dict(SYNTHETIC_exclusive_collision=True))
  s=io8.owned(cmd,stem,.000001 if label=='timeout' else timeout)
  if label=='missing_result' and s['returncode']==0:io8.local(cmd[-1]).rename(io8.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if label=='deadline' else None;ready=pipeline(out,goodpath,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if label=='corrupt_result':
  path=out+'/reference.json';v=io8.read(path);io8.local(path).rename(io8.local(out+'/original_reference.json'));v['value']['member_count']+=1;io8.write(path,v)
  try:check(out,goodpath)
  except AssertionError:stages.append(dict(mode=label,corruption_rejected=True))
  else:raise AssertionError(label)
 else:assert (check(out,goodpath)['P0']=='PASS_SCOPED_PROVENANCE')==ready==(label=='good');stages.append(dict(mode=label,complete=ready))
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io8.owned([io8.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io8.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 root=OUT+'/nested/reading_'+label;io8.local(root).mkdir(parents=True);io8.write(root+'/intent.json',dict(utc=io8.now(),SYNTHETIC=True));path=root+'/input.json'
 if label=='BAD_UTF8':io8.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io8.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io8.local(path).write_bytes(json.dumps(dict(status=label,note='SYNTHETIC العربية 🙂 strictbytes.'),ensure_ascii=False).encode())
 s=io8.owned([io8.WORKER,'-X','utf8','tools/record_E858_reading.py',root,path],root+'/child',10);io8.write(root+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
a=dict(P0='SYNTHETIC',P1='SYNTHETIC',P2='META',P3='NONE',producer_reference_agree=True,projection=base);assert reader.text(a).isascii()
io8.write(io8.BASE+'/qualification.json',dict(utc=io8.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,no_actual_source_wheel_parse=True,no_AST_code_review_execution_extraction_install_model_or_native=True));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages))))
