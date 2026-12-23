from pathlib import Path
import sys,copy,json,hashlib,gzip,zipfile,zlib,struct,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E860_io as io,E860_contract as p,E860_reference as q
from tools.E858_fixtures import defaults,make
from tools.E858_contract import archive
from tools.run_E860 import pipeline
from tools.E860_verify import check
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
def same(label,functions,args,good=False):
 values=[]
 for fn in functions:
  try:value=fn(*args)
  except (ValueError,UnicodeError,EOFError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError):value=None
  values.append(value)
 assert (values[0]is not None)==(values[1]is not None)==good,label
 if good:assert values[0]==values[1],label
 cases.append(dict(label=label,accepted=good));return values[0]
plain=('#version: SYNTHETIC\n'+'\n'.join('synthetic'+str(i)+' z' for i in range(8))+'\n').encode();gz=gzip.compress(plain,mtime=0)
same('gzip_single',[p.expand,q.expand],[gz],True)
for label,data in [('gzip_truncated',gz[:-1]),('gzip_trailing',gz+b'x'),('gzip_concatenated',gz+gz),('gzip_bad_crc',gz[:-8]+bytes([gz[-8]^1])+gz[-7:]),('gzip_bad_signature',b'NO'+gz[2:]),('gzip_output_cap',gzip.compress(b'x'*8388609,mtime=0)),('gzip_input_cap',b'x'*2097153)]:same(label,[p.expand,q.expand],[data])
same('table_small',[p.table,q.table],[plain,8],True)
large=('#version: SYNTHETIC\n'+'\n'.join('synthetic'+str(i)+' z' for i in range(48894))+'\n').encode();v=same('table_actual_prefix_size',[p.table,q.table],[large],True);assert v['vocabulary_slots']==49408
for label,data,n in [('table_short',b'#h\na b\n',8),('table_duplicate',b'#h\na b\na b\n',2),('table_bad_pair',b'#h\na b c\n',1),('table_vocab_collision',b'#h\na </w>\n',1),('table_special_collision',b'#h\n<start_of_ text>\n',1),('table_bad_utf8',b'\xff',1),('table_bad_scalar',b'#h\n\xed\xa0\x80 b\n',1),('table_line_cap',b'#h\n'+b'a'*1025+b' b\n',1),('table_row_cap',b'\n'*300001,1),('table_bytes_cap',b'x'*8388609,1)]:same(label,[p.table,q.table],[data,n])
names=['open_clip/model_configs/ViT-B-16.json','open_clip/bpe_simple_vocab_16e6.txt.gz'];config={'embed_dim':4,'vision_cfg':{'width':8},'text_cfg':{'context_length':77}}
def fixture(config_bytes=None,gzip_bytes=None):
 fs=defaults();fs[names[0]]=json.dumps(config).encode() if config_bytes is None else config_bytes;fs[names[1]]=gz if gzip_bytes is None else gzip_bytes;raw=make(fs,compression=zipfile.ZIP_STORED);rows,_,_=archive(raw);assets=[next(r for r in rows if r['name']==name) for name in names];return raw,assets
raw,assets=fixture();same('two_asset_extract',[p.inspect,q.inspect],[raw,assets,config,8],True)
for label,data in [('JSON_duplicate',b'{"a":1,"a":2}'),('JSON_nonfinite',b'{"a":NaN}'),('JSON_UTF8',b'\xff'),('JSON_scalar',b'{"a":"\\ud800"}'),('JSON_not_object',b'[]'),('JSON_cap',b'{"a":"'+b'x'*4096+b'"}')]:
 r,a=fixture(config_bytes=data);same(label,[p.inspect,q.inspect],[r,a,config,8])
wrong=copy.deepcopy(config);wrong['embed_dim']=True;v=same('architecture_mismatch_preserved',[p.inspect,q.inspect],[raw,assets,wrong,8],True);assert not v[0]['architecture_exact_equal']
for label,key,value in [('asset_hash','SHA256','0'*64),('asset_offset','local_header_offset',1),('asset_size','uncompressed_bytes',4097),('asset_method','compression',99)]:
 a=copy.deepcopy(assets);a[0][key]=value;same(label,[p.inspect,q.inspect],[raw,a,config,8])
source=OUT+'/fixture.wheel';io.local(source).write_bytes(raw);io.write(source+'.spec.json',dict(assets=assets,expected_config=config,consumed=8));stages=[]
for label in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result']:
 out=OUT+'/stage_'+label
 def owner(cmd,stem,timeout):
  if label=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,.000001 if label=='timeout' else timeout)
  if label=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if label=='deadline' else None;ready=pipeline(out,source,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if label=='corrupt_result':
  path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/original_reference.json'));v['value']['tokenizer']['vocabulary_slots']+=1;io.write(path,v)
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
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E860_reading.py',root,path],root+'/child',10);io.write(root+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,no_actual_source_asset_parse=True));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages))))
