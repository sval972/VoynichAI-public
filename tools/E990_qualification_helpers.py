import hashlib,json
from html import escape
from collections import Counter
from tools import E990_io as io
from tools.E990_offline import T,X
OTHER='urn:owned:foreign';APPROVED='https://www.menota.org/menota-entities.txt'
def node(name,attrs=None,children=None,text=''):return dict(tag=name if '|'in name else T+'|'+name,attrs=attrs or{},children=children or[],text=text)
def wire(n,root=False):
 def label(k):
  if '|'not in k:return k
  ns,local=k.rsplit('|',1);return(''if ns==T else'xml:'if ns==X else'x:')+local
 name=label(n['tag']);attrs=''.join(' '+label(k)+'="'+escape(v,quote=True)+'"'for k,v in n['attrs'].items())
 if root:attrs=' xmlns="'+T+'" xmlns:x="'+OTHER+'"'+attrs
 return '<'+name+attrs+'>'+escape(n['text'])+''.join(wire(c)for c in n['children'])+'</'+name+'>'
def schema_for(n):
 elements=Counter();attributes=Counter()
 def visit(e):
  elements[e['tag']]+=1
  for k in e['attrs']:attributes[e['tag']+' @'+k]+=1
  for c in e['children']:visit(c)
 visit(n);return dict(element_counts=dict(elements),attribute_counts=dict(attributes))
def make_tree(context='sourceDesc',targets=None,foreign=False):
 targets=['https://owned.example/record?x=1#folio']if targets is None else targets
 refs=[node((OTHER+'|ref')if foreign else'ref',{}if v is None else{'target':v},text='OWNED REF TEXT NOT OUTPUT')for v in targets]
 source=node('sourceDesc',children=refs if context=='sourceDesc'else[])
 header=node('teiHeader',children=[source,node('publicationStmt',children=[node('licence',{'target':'https://license.owned.example/'})])]+(refs if context=='other_header'else[]))
 body=node('body',children=[node('w',text='OWNED BODY TEXT NOT OUTPUT')]+(refs if context=='body'else[]));return node('TEI',children=[header,node('text',children=[body])])
def problem(folder,kind='positive',tree=None,prefix=None,entities=b'<!ENTITY owned "&#x61;">'):
 io.local(folder).mkdir(parents=True,exist_ok=False)
 tree=make_tree('body'if kind=='negative'else'sourceDesc')if tree is None else tree
 raw=((prefix or'<?xml version="1.0" encoding="UTF-8"?>\n')+wire(tree,True)).encode('utf8');schema=json.dumps(schema_for(tree),ensure_ascii=True).encode();rows={}
 for key,name,value in [('xml','source.xml',raw),('entities','entities.txt',entities),('schema','schema.json',schema)]:
  path=folder+'/'+name;io.local(path).open('xb').write(value);rows[key]=dict(path=path,bytes=len(value),sha256=hashlib.sha256(value).hexdigest())
 rows['entities']['approved_external_ID']=APPROVED
 if kind=='refusal':rows['xml']['sha256']='0'*64
 if kind=='nonpass':rows['version']='wrong'
 return dict(version='wrong'if kind=='nonpass'else'E990_CACHED_ONE_XML_REF_V1',**{k:v for k,v in rows.items()if k!='version'},element_cap=1000000,depth_cap=128,target_scalar_cap=2048,projection_scalar_cap=4096,no_source_text_display_or_request=True)
def inputs(folder,kind='positive'):
 s=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,s);io.write(config,dict(version='E990_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest
def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E990.py','--owned',config]+([fault]if fault else[])
 t=io.owned(command,stem,30);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t
def rewrite(s,key,raw):
 io.local(s[key]['path']).write_bytes(raw);s[key].update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
