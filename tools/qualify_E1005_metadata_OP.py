from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_metadata_A import project as A
from tools.E1005_metadata_B import project as B
from tools.E1005_owned_packets import defaults,pair
root=io.BASE+'/qualification/metadata';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
def check(name,values=None,primary=True,secondary=True,expected=None,**kwargs):
 values=defaults()if values is None else values;paths=pair(root+'/'+name,values=values,**kwargs);wanted=values[0]['sha']if expected is None else expected;a=A(paths,wanted);b=B(paths,wanted);assert a==b,name;p,nodes,certificates,payload=a;assert p['prediction_pass']is primary and p['background_candidate_condition']is secondary,name;good.append(name);return a
a=check('positive metadata not actual ZIPs');assert all(not v['file_format_and_contents_verified']for v in a[0]['inventory']['targets'].values())
v=defaults();v[0]['tree']=list(reversed(v[0]['tree']));a=check('source order changed',v)
v=defaults()
for row in v[0]['tree']:
 if row['type']=='blob':row['size']+=1234
check('size changes do not alter tree hashes',v)
check('expected root mismatch',primary=False,secondary=False,expected='0'*40)
v=defaults();v[0]['sha']='1'*40;v[0]['url']=io.read(io.SOURCE)['git_prefix']+'trees/'+v[0]['sha'];check('reported root digest mismatch',v,False,False)
v=defaults()
for row in v[0]['tree']:
 if row['path']=='python/images_background.zip':row['sha']='2'*40;row['url']=io.read(io.SOURCE)['git_prefix']+'blobs/'+row['sha']
a=check('descendant bad but root still good',v,False,False);assert next(c for c in a[2]if c['path']=='')['matches']is True
v=defaults()
for row in v[0]['tree']:
 if row['path']=='python/images_background.zip':row['size']=0
check('zero reported target size',v,True,False)
q=io.read(io.BASE+'/git_object_qualification.json');empty=q['Git_oracle_calls'][0]['stdout'].strip();v=[dict(sha=empty,url=io.read(io.SOURCE)['git_prefix']+'trees/'+empty,tree=[],truncated=False)];a=check('complete empty inventory',v,True,False);assert a[0]['inventory']['returned_nodes']==0 and a[1]==[]and len(a[2])==1 and a[3]==b''
a=check('source unavailable',primary=None,secondary=None,error_slot=0);assert a[0]['inventory']is None and a[3]is None
def refuse(name,values=None,bodies=None):
 values=defaults()if values is None else values;paths=pair(root+'/'+name,values=values,bodies=bodies);wanted=defaults()[0]['sha']
 for f in [A,B]:
  try:f(paths,wanted)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):pass
  else:raise AssertionError(name)
 bad.append(name)
for name,mutate in [('logical truncation',lambda v:v.update(truncated=True)),('bool truncation misuse',lambda v:v.update(truncated=0)),('duplicate node',lambda v:v['tree'].append(copy.deepcopy(v['tree'][0]))),('missing parent',lambda v:v.update(tree=[r for r in v['tree']if r['path']!='python'])),('root SHA bool',lambda v:v.update(sha=True)),('node mode',lambda v:v['tree'][0].update(mode='40000')),('node path traversal',lambda v:v['tree'][0].update(path='../owned')),('body extra field',lambda v:v.update(unknown='retained but frame refused'))]:
 values=defaults();mutate(values[0]);refuse(name,values)
for name,body in [('duplicateJSON',b'{"sha":"a","sha":"b"}'),('NaN',b'NaN'),('overflow',b'1e9999'),('surrogate',b'"\\ud800"'),('badUTF8',b'"\xff"'),('trailing',b'{}{}'),('null',b'null'),('array',b'[]')]:refuse(name,bodies=[body])
values=defaults();prototype=copy.deepcopy(next(r for r in values[0]['tree']if r['path']=='python/images_background.zip'));rows=[];prefix=io.read(io.SOURCE)['git_prefix']
for i in range(21):
 directory='owned'+str(i);rows.append(dict(path=directory,mode='040000',type='tree',sha='3'*40,url=prefix+'trees/'+'3'*40));leaf=copy.deepcopy(prototype);leaf['path']=directory+'/images_background.zip';rows.append(leaf)
values[0]['tree']=rows;refuse('whole target match cap',values)
io.write(io.BASE+'/metadata_qualification.json',dict(utc=io.now(),status='PASS',positive_negative_unknown_cases=good,refusals=bad,empty_observation_distinguished_from_unavailable=True,size_and_filename_not_content_or_format_verification=True,no_actual_source=True,bindings={p:io.sha(p)for p in ['tools/E1005_metadata_A.py','tools/E1005_metadata_B.py','tools/E1005_packet_A.py','tools/E1005_packet_B.py','tools/E1005_owned_packets.py','tools/qualify_E1005_metadata_OP.py']}));print('E1005 full metadata/certificate/target semantics and strict refusal checks PASS:',len(good),len(bad))
