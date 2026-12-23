from pathlib import Path
import sys,copy,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E997_io as io
from tools.E997_input_contract import pins
from tools.E997_input_A import read_all as A
from tools.E997_input_B import read_all as B
from tools.E997_qualification_helpers import problem,values,rewrite
root=io.BASE+'/qualification/inputs';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,edit=None,bad=True):
 s=problem(root+'/'+str(len(cases)).zfill(3))
 if edit:edit(s)
 results=[]
 for read in [A,B]:
  try:pins(s);results.append(read(s))
  except(ValueError,TypeError,KeyError,UnicodeError,RecursionError,OSError,EOFError,zlib.error):results.append(None)
 assert results[0]==results[1],name
 if bad:assert results[0]is None,name
 else:assert results[0]is not None,name
 cases.append(dict(name=name,refused=bad));return s
test('complete owned frames',bad=False)
for name,edit in [('extra spec',lambda s:s.update(extra=1)),('wrong version',lambda s:s.update(version='bad')),('bool cap',lambda s:s.update(raw_cap=True)),('native permission',lambda s:s.update(no_native_input=False)),('new key permission',lambda s:s.update(no_new_key_search=False)),('wrong model count',lambda s:s['expected'].update(words=100)),('bool expected count',lambda s:s['expected'].update(labels=True)),('unexpected expected field',lambda s:s['expected'].update(extra=1)),('missing input',lambda s:s['inputs'].pop('model')),('duplicate path',lambda s:s['inputs'].__setitem__('alternative',copy.deepcopy(s['inputs']['reference']))),('bad checksum',lambda s:s['inputs']['model'].update(sha256='0'*64)),('bool size',lambda s:s['inputs']['model'].update(bytes=True))]:test(name,edit)
def change(s,key,fn):
 data=values(s)[key];fn(data);rewrite(s,key,data)
changes=[('model scalar','model',lambda x:x.clear()),('duplicate words','model',lambda x:x['words'].append(x['words'][0])),('empty word','model',lambda x:x['words'].append('')),('duplicate alphabet','model',lambda x:x['plaintext_alphabet'].__setitem__(1,'a')),('multiscalar unit','model',lambda x:x['plaintext_alphabet'].__setitem__(1,'bb')),('outside word unit','model',lambda x:x['words'].append('z')),('bool cipher','model',lambda x:x['ciphertext'].__setitem__(0,True)),('outside cipher label','model',lambda x:x['ciphertext'].__setitem__(0,2)),('duplicate ID','model',lambda x:x['rules'].append(dict(id='ID',u='',v='',w='a'))),('outside rule unit','model',lambda x:x['rules'].append(dict(id='X',u='z',v='',w='a'))),('noninjective map','reference',lambda x:x['mapping'].__setitem__(1,0)),('bool map','reference',lambda x:x['mapping'].__setitem__(0,False)),('outside map','alternative',lambda x:x['mapping'].__setitem__(0,2)),('witness missing parallel','reference',lambda x:x['witness'].pop('emissions')),('witness wrong emission','reference',lambda x:x['witness']['emissions'].__setitem__(0,'b')),('witness bool span','reference',lambda x:x['witness']['cipher_spans'].__setitem__(0,[False,True])),('witness output list','reference',lambda x:x['witness'].__setitem__('output',['a','a'])),('witness wrong terminal','alternative',lambda x:x['witness'].update(output='aa')),('witness bad rule','alternative',lambda x:x['witness']['rule_ids'].__setitem__(0,'MISSING'))]
for name,key,fn in changes:test(name,lambda s,key=key,fn=fn:change(s,key,fn))
for key in ['model','reference','alternative']:
 for name,raw in [('duplicate JSON',b'{"x":1,"x":2}\n'),('nonfinite',b'{"x":NaN}\n'),('surrogate',b'{"x":"\\ud800"}\n'),('invalid UTF8',b'\xff\n')]:
  body=raw if key=='model'else gzip.compress(raw,mtime=0);test(name+' '+key,lambda s,key=key,body=body:rewrite(s,key,body,True))
for key in ['reference','alternative']:
 for name,fn in [('truncated gzip',lambda b:b[:-3]),('bad CRC',lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]),('invalid trailer',lambda b:b+b'X')]:test(name+' '+key,lambda s,key=key,fn=fn:rewrite(s,key,fn(io.local(s['inputs'][key]['path']).read_bytes()),True))
def concat(s):
 for key in ['reference','alternative']:
  body=gzip.decompress(io.local(s['inputs'][key]['path']).read_bytes()).replace(b'\n',b'\r\n');mid=len(body)//2;rewrite(s,key,gzip.compress(body[:mid],mtime=0)+gzip.compress(body[mid:],mtime=0)+b'\0'*3,True)
s=test('complete concatenated CRLF gzip with terminal zeros',concat,bad=False);caps=0
for reader in [A,B]:
 for key in ['raw_cap','decoded_cap','line_cap']:
  bounded=copy.deepcopy(s);bounded[key]=1
  try:reader(bounded)
  except(ValueError,EOFError,OSError,zlib.error):caps+=1
  else:raise AssertionError('reader cap')
assert caps==6
io.write(io.BASE+'/input_qualification.json',dict(status='PASS',cases=cases,reader_cap_refusals=caps,complete_raw_decoded_frames_and_original_certificates=True,actual_old_control_model_and_keys_not_decoded=True,code_bindings={p:io.sha(p)for p in ['tools/E997_input_A.py','tools/E997_input_B.py','tools/E997_input_contract.py','tools/E997_qualification_helpers.py','tools/qualify_E997_inputs_OP.py']}));print('E997 complete owned input/checksum/frame/certificate/refusal qualification PASS; actual fixed control unopened.')
