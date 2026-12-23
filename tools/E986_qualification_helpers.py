from pathlib import Path
import sys,hashlib,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E986_io as io
API='https://api.github.com/repos/chirila/Voynich-public'
def make_tree(leaves):
 # Owned fixture serializer uses explicit nested namespaces and wire-sort tokens.
 namespace={};records=[]
 for path,mode,body in leaves:
  parts=path.split('/');current=namespace
  for part in parts[:-1]:current=current.setdefault(part,{})
  if parts[-1]in current:raise ValueError('owned fixture duplicate')
  current[parts[-1]]={}if mode=='040000'and body is None else(mode,body)
 def build(folder,prefix):
  objects=[]
  for name,item in folder.items():
   full=prefix+name
   if isinstance(item,dict):sha=build(item,full+'/');mode='040000';kind='tree';size=None
   else:
    mode,body=item;kind='commit'if mode=='160000'else'blob';sha=hashlib.sha1((kind+' '+str(len(body))).encode()+b'\0'+body).hexdigest();size=None if kind=='commit'else len(body)
   record=dict(path=full,mode=mode,type=kind,sha=sha,url=API+'/git/'+{'tree':'trees','blob':'blobs','commit':'commits'}[kind]+'/'+sha)
   if size is not None:record['size']=size
   records.append(record);objects.append((name+('/'if kind=='tree'else''),mode,sha,name))
  body=b''
  for _,mode,sha,name in sorted(objects,key=lambda x:x[0].encode('utf8')):body+=('40000'if mode=='040000'else mode).encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha)
  return hashlib.sha1(b'tree '+str(len(body)).encode()+b'\0'+body).hexdigest()
 root=build(namespace,'');return dict(sha=root,url=API+'/git/trees/'+root,tree=records,truncated=False)
def baseline(negative=False):
 leaves=[('Corpora/Historical_texts/Casebook_diplomatic','100644',b'owned cleaned diplomatic'),('Corpora/Historical_texts/Casebook_norm','100644',b'owned cleaned norm'),('R code/3_Create_Historical_Corpus.Rmd','100644',b'owned inert code'),('Inputs/Casebook_norm','100644',b'owned raw norm')]
 if not negative:leaves.append(('Inputs/Casebook_dip','100644',b'owned raw diplomatic'))
 return leaves
def problem(folder,tree=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);tree=make_tree(baseline())if tree is None else tree;raw=json.dumps(tree,ensure_ascii=False,separators=(',',':')).encode();path=folder+'/owned_tree.json';io.local(path).open('xb').write(raw);p=copy.deepcopy(io.read(io.SOURCE));p.update(source=dict(path=path,url=API+'/git/trees/'+tree['sha']+'?recursive=1',sha256=hashlib.sha256(raw).hexdigest()),expected_source_bytes=len(raw),root_tree_SHA1=tree['sha']);anchors=[]
 for original in p['anchors']:
  found=[r for r in tree['tree']if r['path']==original['path']]
  anchors.append(dict(path=original['path'],Git_blob_SHA1=found[0]['sha']if len(found)==1 else'0'*40,bytes=found[0].get('size',0)if len(found)==1 else 0))
 p['anchors']=anchors;return p
def inputs(stem,kind='positive'):
 tree=make_tree(baseline(kind=='negative'));p=problem(stem,tree)
 if kind=='refusal':p['extra']=True
 if kind=='nonpass':p['source']['sha256']='0'*64
 source=stem+'/source.json';io.write(source,p);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E986_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest
def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E986.py','--owned',config]+([fault]if fault else[]);t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
