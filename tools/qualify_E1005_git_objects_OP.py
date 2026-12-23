from pathlib import Path
import sys,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_owned_trees import Oracle,inventory,raw
from tools.E1005_tree_frame_A import normalize as FA
from tools.E1005_tree_frame_B import normalize as FB
from tools.E1005_git_tree_A import verify as A
from tools.E1005_git_tree_B import verify as B
oracle=Oracle();cases=[]
def check(name,value,all_match=True):
 a=FA(raw(value));b=FB(raw(value));assert a==b,name;ac,ap=A(a);bc,bp=B(b);assert ac==bc and ap==bp,name;assert all(r['matches']for r in ac)is all_match,name;assert len(ac)==a['type_counts']['tree']+1
 cases.append(name);return ac,ap
fixtures=[('empty',{},()),('one',{'a':('100644',b'owned')},()),('prefix order',{'foo.bar':('100644',b'x'),'foo/baz':('100755',b'y'),'foo0':('100644',b'z')},()),('unicode distinct',{'é':('100644',b'a'),'e\u0301':('100644',b'b'),'n/漢':('100644',b'c')},()),('duplicate IDs',{'a':('100644',b'same'),'b':('100644',b'same')},()),('special modes',{'symbolic':('120000',b'../owned'),'submodule':('160000',b'owned commit')},()),('nested',{'a/b/c.dat':('100644',b'leaf'),'python/images_background.zip':('100644',b'not a zip'),'python/strokes_background.zip':('100644',b'also not a zip')},()),('empty directories',{},('foo','foo.bar','foo./a'))]
for name,leaves,empty in fixtures:check(name,inventory(oracle,leaves,empty,seed=len(cases)))
for n in range(12):
 leaves={('d'+str(i%3)+'/'if i%2 else'')+'file'+str(i):('100755'if i%4==0 else'100644',('owned'+str(i%5)).encode())for i in range(n+1)};check('generated '+str(n),inventory(oracle,leaves,seed=n+37))
original=inventory(oracle,{'a/b/c.dat':('100644',b'leaf'),'z':('100644',b'other')},seed=400);base_cert,base_payload=check('base deep',original)
changed=copy.deepcopy(original);changed['tree']=list(reversed(changed['tree']));c,p=check('source order shuffle',changed);assert c==base_cert and p==base_payload
changed=copy.deepcopy(original)
for row in changed['tree']:
 if row['path']=='a/b/c.dat':row['sha']='1'*40;row['url']=io.read(io.SOURCE)['git_prefix']+'blobs/'+row['sha']
c,p=check('deep mismatch root still matches',changed,False);assert next(r for r in c if r['path']=='')['matches']is True and any(not r['matches']for r in c if r['path'])
changed=copy.deepcopy(original);changed['sha']='2'*40;changed['url']=io.read(io.SOURCE)['git_prefix']+'trees/'+changed['sha'];check('root report mismatch',changed,False)
changed=copy.deepcopy(original)
for row in changed['tree']:
 if row['type']=='blob':row['size']+=1000
c,p=check('size metadata unbound',changed);assert c==base_cert and p==base_payload
refusals=[]
for name,mutate in [('missing parent',lambda v:v.update(tree=[n for n in v['tree']if n['path']!='a'])),('duplicate path',lambda v:v['tree'].append(copy.deepcopy(v['tree'][0]))),('wrong mode',lambda v:v['tree'][0].update(mode='40000')),('bool size',lambda v:next(n for n in v['tree']if n['type']=='blob').update(size=True)),('path traversal',lambda v:v['tree'][0].update(path='../owned'))]:
 changed=copy.deepcopy(original);mutate(changed)
 for f in [FA,FB]:
  try:f(raw(changed))
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError(name)
 refusals.append(name)
changed=copy.deepcopy(original);changed['truncated']=True
for f,v in [(FA,A),(FB,B)]:
 try:v(f(raw(changed)))
 except ValueError:pass
 else:raise AssertionError('truncated')
refusals.append('logical truncation')
files=list(oracle.root.rglob('*'));cache=sum(p.stat().st_size for p in files if p.is_file())+oracle.config.stat().st_size
io.write(io.BASE+'/git_object_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,refusals=refusals,Git_oracle_calls=oracle.calls,Git_init=oracle.init,Git_executable=oracle.git,Git_executable_SHA256=hashlib.sha256(Path(oracle.git).read_bytes()).hexdigest(),oracle_repo='tmp/E1005_git_oracle_v1',oracle_empty_config='tmp/E1005_git_oracle_global_empty_v1.config',oracle_cache_bytes=cache,main_repository_objects_refs_untouched=True,no_external_requests_or_provider_objects=True,size_not_Git_tree_bound=True,deep_mismatch_not_detectable_from_root_alone=True,bindings={p:io.sha(p)for p in ['tools/E1005_owned_trees.py','tools/E1005_tree_frame_A.py','tools/E1005_tree_frame_B.py','tools/E1005_git_tree_A.py','tools/E1005_git_tree_B.py','tools/qualify_E1005_git_objects_OP.py']}));print('E1005 two serializers agree with project-local Git mktree oracle; source-order/UTF8/modes/deep mismatch/size-unbound cases PASS:',len(cases),len(refusals))
