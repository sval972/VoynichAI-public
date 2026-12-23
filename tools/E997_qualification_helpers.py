import json,gzip,copy,hashlib
from tools import E997_io as io
from tools.E997_budget import defaults

def problem(folder,kind='positive'):
 io.local(folder).mkdir(parents=True,exist_ok=False)
 if kind=='negative':
  model=dict(plaintext_alphabet=list('ab'),words=['a','b','ab'],rules=[],ciphertext=[0,1]);left=dict(mapping=[0,1],witness=dict(words=['ab'],rule_ids=['ID'],emissions=['ab'],cipher_spans=[[0,2]],output='ab'));right=dict(mapping=[1,0],witness=dict(words=['b','a'],rule_ids=['ID','ID'],emissions=['b','a'],cipher_spans=[[0,1],[1,2]],output='ba'))
 else:
  model=dict(plaintext_alphabet=list('ab'),words=['a','bb'],rules=[],ciphertext=[0,0]);left=dict(mapping=[0,1],witness=dict(words=['a','a'],rule_ids=['ID','ID'],emissions=['a','a'],cipher_spans=[[0,1],[1,2]],output='aa'));right=dict(mapping=[1,0],witness=dict(words=['bb'],rule_ids=['ID'],emissions=['bb'],cipher_spans=[[0,2]],output='bb'))
 packets=dict(model=model,reference=left,alternative=right);descriptors={}
 for key,value in packets.items():
  raw=(json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n').encode();raw=gzip.compress(raw,mtime=0)if key!='model'else raw;path=folder+'/'+key+('.json'if key=='model'else'.jsonl.gz');io.local(path).open('xb').write(raw);descriptors[key]=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 spec=dict(version='E997_FIXED_PAIR_LANGUAGE_V1',inputs=descriptors,expected=dict(words=len(model['words']),rules=0,alphabet=2,labels=2,ciphertext=2),raw_cap=2**21,decoded_cap=8*2**20,line_cap=2**20,no_native_input=True,no_new_key_search=True,**defaults())
 if kind=='refusal':spec['inputs']['reference']['sha256']='0'*64
 if kind=='nonpass':spec['version']='WRONG_OWNED_VERSION'
 return spec

def values(spec):
 out={}
 for key,d in spec['inputs'].items():
  raw=io.local(d['path']).read_bytes();out[key]=json.loads(raw if key=='model'else gzip.decompress(raw))
 return out

def rewrite(spec,key,value,raw=False):
 d=spec['inputs'][key]
 if not raw:
  value=(json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n').encode();value=value if key=='model'else gzip.compress(value,mtime=0)
 io.local(d['path']).write_bytes(value);d.update(bytes=len(value),sha256=hashlib.sha256(value).hexdigest())

def inputs(folder,kind='positive'):
 spec=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,spec);io.write(config,dict(version='E997_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest

def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E997.py','--owned',config]+([fault]if fault else[]);t=io.owned(command,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
