from pathlib import Path
import sys,copy,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E998_io as io
from tools.E998_input_contract import pins
from tools.E998_input_A import read_all as A
from tools.E998_input_B import read_all as B
from tools.E998_qualification_helpers import problem,values,rewrite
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
test('complete fixed cache source frames',bad=False)
for name,edit in [('wrong version',lambda s:s.update(version='bad')),('extra field',lambda s:s.update(extra=1)),('bool cap',lambda s:s.update(record_cap=True)),('native permission',lambda s:s.update(no_native_input=False)),('new key permission',lambda s:s.update(no_new_key_search=False)),('wrong macro count',lambda s:s['expected'].update(macro_rows=99)),('wrong pending count',lambda s:s['expected'].update(pending_states=2)),('bool macro partition',lambda s:s['expected'].update(macro_edges_by_key=[True,3])),('bad checksum',lambda s:s['inputs']['model'].update(sha256='0'*64)),('duplicate source path',lambda s:s['inputs'].__setitem__('macro_B',copy.deepcopy(s['inputs']['macro_A']))),('unequal cached byte premise',lambda s:s['inputs']['macro_A'].update(sha256='0'*64)),('missing input',lambda s:s['inputs'].pop('model'))]:test(name,edit)
def change(s,key,fn):
 data=values(s)[key];fn(data);rewrite(s,key,data)
changes=[('model missing keys','model',lambda x:x.clear()),('empty word','model',lambda x:x['words'].append('')),('multiscalar unit','model',lambda x:x['plaintext_alphabet'].__setitem__(1,'bb')),('bool cipher','model',lambda x:x['ciphertext'].__setitem__(0,True)),('noninjective key','reference',lambda x:x['mapping'].__setitem__(1,0)),('bool key','reference',lambda x:x['mapping'].__setitem__(0,False)),('bool old span','reference',lambda x:x['witness']['cipher_spans'].__setitem__(0,[False,True])),('wrong old terminal','alternative',lambda x:x['witness'].update(output='b')),('extra macro field','macro_A',lambda x:x[0].update(extra=1)),('bool macro key','macro_A',lambda x:x[0].update(key=False)),('bool word ID','macro_A',lambda x:x[0].update(word=True)),('bad pending ID','macro_A',lambda x:x[0].update(pending=99)),('bad next pending','macro_A',lambda x:x[0].update(next_pending=1)),('bad rule ID','macro_A',lambda x:x[0].update(rule=99)),('bad word ID','macro_A',lambda x:x[0].update(word=99)),('bool emitted label','macro_A',lambda x:x[0].update(emitted_labels=[False])),('outside emitted label','macro_A',lambda x:x[0].update(emitted_labels=[2])),('wrong literal emission','macro_A',lambda x:x[0].update(emitted_labels=[1])),('invalid empty emission','macro_A',lambda x:x[0].update(emitted_labels=[])),('duplicate cached row','macro_A',lambda x:x.__setitem__(1,copy.deepcopy(x[0]))),('reordered cache','macro_A',lambda x:x.reverse()),('missing row','macro_A',lambda x:x.pop()),('extra row','macro_A',lambda x:x.append(copy.deepcopy(x[0])))]
for name,key,fn in changes:test(name,lambda s,key=key,fn=fn:change(s,key,fn))
for key in ['model','reference','macro_A']:
 for name,raw in [('duplicate JSON',b'{"x":1,"x":2}\n'),('nonfinite',b'{"x":NaN}\n'),('surrogate',b'{"x":"\\ud800"}\n'),('invalid UTF8',b'\xff\n')]:
  body=raw if key=='model'else gzip.compress(raw,mtime=0);test(name+' '+key,lambda s,key=key,body=body:rewrite(s,key,body,True))
for key in ['reference','macro_A']:
 for name,fn in [('truncated gzip',lambda b:b[:-3]),('bad CRC',lambda b:b[:-8]+bytes([b[-8]^1])+b[-7:]),('invalid trailer',lambda b:b+b'X')]:test(name+' '+key,lambda s,key=key,fn=fn:rewrite(s,key,fn(io.local(s['inputs'][key]['path']).read_bytes()),True))
def concat(s):
 for key in ['reference','alternative','macro_A']:
  body=gzip.decompress(io.local(s['inputs'][key]['path']).read_bytes()).replace(b'\n',b'\r\n');mid=len(body)//2;rewrite(s,key,gzip.compress(body[:mid],mtime=0)+gzip.compress(body[mid:],mtime=0)+b'\0'*3,True)
s=test('complete concatenated CRLF gzip terminal zeros',concat,bad=False);caps=0
for reader in [A,B]:
 for key in ['raw_cap','decoded_cap','line_cap','record_cap']:
  bounded=copy.deepcopy(s);bounded[key]=0
  try:reader(bounded)
  except(ValueError,EOFError,OSError,zlib.error):caps+=1
  else:raise AssertionError('reader cap')
assert caps==8
io.write(io.BASE+'/input_qualification.json',dict(status='PASS',cases=cases,reader_cap_refusals=caps,complete_original_equations_and_separate_macro_cache_frames=True,actual_old_macro_cache_control_and_native_inputs_not_decoded=True,code_bindings={p:io.sha(p)for p in ['tools/E998_input_A.py','tools/E998_input_B.py','tools/E998_input_contract.py','tools/E998_qualification_helpers.py','tools/qualify_E998_inputs_OP.py']}));print('E998 owned full-cache/original-equation/frame/CRC/refusal qualification PASS; actual fixed sources closed.')
