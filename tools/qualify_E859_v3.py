from pathlib import Path
import sys,copy,json,hashlib,zipfile,struct,zlib,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E859_io as io,E859_contract as p,E859_reference as q
from tools.E858_fixtures import defaults,make
from tools.E858_contract import archive
from tools.run_E859 import pipeline
from tools.E859_verify import check
from tools.E859_reader import text
OUT=io.BASE+'/qualification/v3';io.local(OUT).mkdir(parents=True)
names=['__init__.py','factory.py','transform.py','tokenizer.py','model.py','pretrained.py'];files=defaults()
for i,n in enumerate(names):files['open_clip/'+n]=('# SYNTHETIC العربية 🙂\nimport os as unused\nfrom pathlib import Path\nclass Example:\n def method(self):\n  return '+str(i)+'\ndef example():\n return 42\n').encode()
raw=make(files);rows,blobs,_=archive(raw);fixed=[dict(path='open_clip/'+n,present=True,bytes=len(files['open_clip/'+n]),SHA256=hashlib.sha256(files['open_clip/'+n]).hexdigest()) for n in names];expected={f['path']:['Example','example'] for f in fixed};cases=[]
def same(label,data=raw,rs=None,fs=None,good=False):
 rs=copy.deepcopy(rows) if rs is None else rs;fs=copy.deepcopy(fixed) if fs is None else fs;values=[]
 for fn in [p.inspect,q.inspect]:
  try:v=fn(data,rs,fs)
  except (ValueError,UnicodeError,SyntaxError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):v=None
  values.append(v)
 assert (values[0]is not None)==(values[1]is not None)==good,label
 if good:assert values[0]==values[1];assert all(len(text(m))<40000 for m in values[0])
 cases.append(dict(label=label,accepted=good))
 return values[0]
same('deflate',good=True)
for label,kwargs in [('stored',dict(compression=zipfile.ZIP_STORED)),('data_descriptor',dict(descriptor=True))]:
 data=make(files,**kwargs);rs,_,_=archive(data);same(label,data,rs,good=True)
for label,key,value in [('hash','SHA256','0'*64),('size','bytes',1),('missing','present',False),('name','path','open_clip/absent.py')]:
 fs=copy.deepcopy(fixed);fs[0][key]=value;same(label,fs=fs)
for label,key,value in [('offset','local_header_offset',1),('method','compression',99),('CRC','CRC32','00000000'),('row_hash','SHA256','0'*64),('row_size','uncompressed_bytes',32769),('rawname','raw_name_hex','00')]:
 rs=copy.deepcopy(rows);rs[next(i for i,r in enumerate(rs) if r['name']==fixed[0]['path'])][key]=value;same(label,rs=rs)
rs=copy.deepcopy(rows);rs.append(copy.deepcopy(next(r for r in rs if r['name']==fixed[0]['path'])));same('duplicate_inventory',rs=rs)
same('input_cap',raw+b'0'*2097152)
same('truncated',raw[:40])
for label,payload in [('UTF8',b'\xff'),('scalar',b'# \xed\xa0\x80\n'),('syntax',b'def :\n'),('member_cap',b'#'+b'a'*32768)]:
 altered=files.copy();altered['open_clip/__init__.py']=payload;data=make(altered,compression=zipfile.ZIP_STORED);rs,_,_=archive(data);fs=copy.deepcopy(fixed);fs[0].update(bytes=len(payload),SHA256=hashlib.sha256(payload).hexdigest());same(label,data,rs,fs)
altered={k:(b'#'+b'a'*20999+b'\n') if k.startswith('open_clip/') else v for k,v in files.items()};data=make(altered,compression=zipfile.ZIP_STORED);rs,_,_=archive(data);fs=[dict(path=f['path'],present=True,bytes=len(altered[f['path']]),SHA256=hashlib.sha256(altered[f['path']]).hexdigest()) for f in fixed];same('aggregate_cap',data,rs,fs)
source=OUT+'/fixture.wheel';io.local(source).write_bytes(raw);io.write(source+'.spec.json',dict(rows=rows,fixed=fixed,expected_names=expected));stages=[]
for label in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result']:
 out=OUT+'/stage_'+label
 def owner(cmd,stem,timeout):
  if label=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,.000001 if label=='timeout' else timeout)
  if label=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if label=='deadline' else None;ready=pipeline(out,source,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if label=='corrupt_result':
  path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/original_reference.json'));v['value'][0]['bytes']+=1;io.write(path,v)
  try:check(out,source)
  except AssertionError:stages.append(dict(mode=label,corruption_rejected=True))
  else:raise AssertionError(label)
 else:assert (check(out,source)['P0']=='PASS_SCOPED_PROVENANCE')==ready==(label=='good');stages.append(dict(mode=label,complete=ready))
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 root=OUT+'/nested/reading_'+label;io.local(root).mkdir(parents=True);io.write(root+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=root+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps(dict(status=label,note='SYNTHETIC العربية 🙂 strictbytes.'),ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E859_reading.py',root,path],root+'/child',10);io.write(root+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
io.write(io.BASE+'/qualification_v3.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,no_actual_source_module_body_parse=True));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages))))
