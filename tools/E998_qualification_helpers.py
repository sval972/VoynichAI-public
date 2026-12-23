import json,gzip,hashlib
from tools import E998_io as io
from tools import E997_language_A as A,E997_language_B as B
from tools.E997_budget import Budget,defaults
from tools.E998_input_contract import CAPS
from tools.E997_direct_membership import member
from tools.E991_ledger_io import canonical

def encode(rows):return b''.join(canonical(r)for r in rows)

def problem(folder,kind='positive'):
 io.local(folder).mkdir(parents=True,exist_ok=False);words=['a','c']if kind=='negative'else['a','bb','ccc'];model=dict(plaintext_alphabet=list('abc'),words=words,rules=[],ciphertext=[0]);keys=[[0,1],[0,2]];entries=[dict(mapping=key,witness=dict(words=['a'],rule_ids=['ID'],emissions=['a'],cipher_spans=[[0,1]],output='a'))for key in keys];pending,ar=A.compile(model,keys,Budget(defaults()));bp,br=B.compile(model,keys,Budget(defaults()));assert pending==bp and ar==br
 prior=[1]if kind=='negative'else[1,1,1];assert not member(model,keys[0],prior,Budget(defaults()))['accepted']and member(model,keys[1],prior,Budget(defaults()))['accepted']
 caches=[]
 for rows in [ar,br]:caches.append([dict(key=k,pending=p,word=w,rule=r,next_pending=q,emitted_labels=list(letters))for k,p,w,r,q,letters in rows])
 packets=dict(model=model,reference=entries[0],alternative=entries[1],macro_A=caches[0],macro_B=caches[1]);descriptors={}
 for key,value in packets.items():
  body=encode(value)if key.startswith('macro_')else canonical(value);raw=body if key=='model'else gzip.compress(body,mtime=0);path=folder+'/'+key+('.json'if key=='model'else'.jsonl.gz');io.local(path).open('xb').write(raw);descriptors[key]=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 counts=[sum(row[0]==k for row in ar)for k in [0,1]];spec=dict(version='E998_REFERENCE_ONLY_LANGUAGE_V1',inputs=descriptors,expected=dict(words=len(words),rules=0,alphabet=3,labels=2,ciphertext=1,macro_rows=len(ar),pending_states=len(pending),macro_edges_by_key=counts),no_native_input=True,no_new_key_search=True,**CAPS)
 if kind=='refusal':spec['inputs']['reference']['sha256']='0'*64
 if kind=='nonpass':spec['version']='WRONG_OWNED_VERSION'
 return spec

def values(spec):
 out={}
 for key,d in spec['inputs'].items():
  raw=io.local(d['path']).read_bytes();body=raw if key=='model'else gzip.decompress(raw);out[key]=[json.loads(line)for line in body.splitlines()]if key.startswith('macro_')else json.loads(body)
 return out

def rewrite(spec,key,value,raw=False,both=True):
 if not raw:
  body=encode(value)if key.startswith('macro_')else canonical(value);value=body if key=='model'else gzip.compress(body,mtime=0)
 names=['macro_A','macro_B']if both and key.startswith('macro_')else[key]
 for name in names:
  d=spec['inputs'][name];io.local(d['path']).write_bytes(value);d.update(bytes=len(value),sha256=hashlib.sha256(value).hexdigest())

def inputs(folder,kind='positive'):
 spec=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,spec);io.write(config,dict(version='E998_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest

def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E998.py','--owned',config]+([fault]if fault else[]);t=io.owned(command,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
