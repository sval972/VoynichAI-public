from pathlib import Path
import sys,copy,json
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
from tools.E959_bounds_A import solve as A,cases as CA
from tools.E959_bounds_B import solve as B,cases as CB
from tools.E959_certificate import check
from tools.E959_qualification_helpers import hand_cases,hand_expected,inputs,fresh,spec
from tools.E959_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);hand=[]
for i,(c,e)in enumerate(zip(hand_cases(),hand_expected())):
 r=A(c);assert r==B(c)and check(c,r)and all(r[k]==v for k,v in e.items()),i;hand.append(dict(input=c,expected=e,pass_check=True))
grid=dict(version='E959_GRID_V1',max_n=3,policies=[[1,6],[2,6],[1,2],[2,3]],expected_questions=344,expected_reference_mask_visits=1256);xs=list(CA(grid));ys=list(CB(grid));assert xs==ys and len(xs)==344;visits=0
for c in xs:r=A(c);assert r==B(c)and check(c,r);visits+=1<<(len(c['scores'])-1)
assert visits==1256
transforms=[];base=hand_cases()[1];r=A(base)
for name,values in [('offset',[v+7 for v in base['scores']]),('scale',[v*3 for v in base['scores']]),('negation',[-v for v in base['scores']]),('negative integer',[-3,2,-1,0]),('reversal',list(reversed(base['scores'])))]:
 c={**base,'scores':values};v=A(c);assert v==B(c)and check(c,v)
 def rat(w,k):return Fraction(*w[k]['ratio'])
 if name=='offset':assert rat(v,'minimum')==rat(r,'minimum')and rat(v,'maximum')==rat(r,'maximum')
 if name=='scale':assert rat(v,'minimum')==3*rat(r,'minimum')and rat(v,'maximum')==3*rat(r,'maximum')
 if name=='negation':assert rat(v,'minimum')==-rat(r,'maximum')and rat(v,'maximum')==-rat(r,'minimum')
 transforms.append(dict(name=name,input=c,output=v))
c={**hand_cases()[2],'scores':[2,0,4,0]};v=A(c);assert v==B(c)and v['minimum']['ratio']==[-2,1];transforms.append(dict(name='reversal not assumed invariant',input=c,output=v))
invalid=[]
for name,mut in [('bool score',lambda c:c['scores'].__setitem__(0,True)),('float score',lambda c:c['scores'].__setitem__(0,0.0)),('empty',lambda c:c.update(scores=[])),('overcap',lambda c:c.update(scores=[0]*7)),('tuple',lambda c:c.update(scores=tuple(c['scores']))),('null score',lambda c:c.update(scores=None)),('extra',lambda c:c.update(extra=True)),('missing',lambda c:c.pop('U')),('negative mask',lambda c:c.update(L=-1)),('mask overflow',lambda c:c.update(U=16)),('inclusion',lambda c:c.update(L=10,U=8)),('lastmissing',lambda c:c.update(L=0)),('possible lastmissing',lambda c:c.update(L=0,U=7)),('bool L',lambda c:c.update(L=True)),('float U',lambda c:c.update(U=15.0)),('zero min',lambda c:c.update(min_len=0)),('max cap',lambda c:c.update(max_len=7)),('inverted lengths',lambda c:c.update(min_len=5)),('bool min',lambda c:c.update(min_len=True))]:
 c=copy.deepcopy(hand_cases()[0]);mut(c)
 for fn in [A,B]:
  try:fn(c)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError(name)
 invalid.append(name)
for name,mut in [('bool n',lambda s:s.update(max_n=True)),('large n',lambda s:s.update(max_n=7)),('bad policy',lambda s:s.update(policies=[[True,6],[2,6],[1,2],[2,3]])),('wrong policy',lambda s:s.update(policies=[[1,5],[2,6],[1,2],[2,3]])),('negative expected',lambda s:s.update(expected_questions=-1)),('bool expected',lambda s:s.update(expected_reference_mask_visits=True)),('unknown spec',lambda s:s.update(version='UNKNOWN'))]:
 s=copy.deepcopy(grid);mut(s)
 for fn in [CA,CB]:
  try:list(fn(s))
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError(name)
 invalid.append(name)
corrupt=[];c=hand_cases()[0];r=A(c)
for name,mut in [('total',lambda v:v.update(admissible_count=9)),('defined',lambda v:v.update(defined_count=8)),('undefined',lambda v:v.update(undefined_count=0)),('status',lambda v:v.update(status='DEFINED')),('sign',lambda v:v.update(robust_sign='POSITIVE')),('ratio',lambda v:v['minimum'].update(ratio=[-11,3])),('nonreduced',lambda v:v['minimum'].update(ratio=[-20,6])),('bool ratio',lambda v:v['minimum'].update(ratio=[True,1])),('witness',lambda v:v['minimum'].update(mask=15)),('bad sum',lambda v:v['per_k'][0].update(min_sum=99)),('k count',lambda v:v['per_k'][0].update(count=99)),('bool k',lambda v:v['per_k'][0].update(k=True)),('bound null',lambda v:v.update(minimum=None)),('extra key',lambda v:v.update(extra=True)),('missing krow',lambda v:v['per_k'].pop()),('order',lambda v:v['per_k'].reverse())]:
 v=copy.deepcopy(r);mut(v)
 try:check(c,v)
 except(ValueError,TypeError,KeyError,IndexError):corrupt.append(name)
 else:raise AssertionError(name)
full=[]
for name,kind,P1,want,fault in [('positive','positive','EXACT_TERMINAL_ROLE_RANGES_VERIFIED',True,[]),('negative','negative','EXACT_TERMINAL_ROLE_RANGES_CONTRADICTED',False,[]),('refusal','refusal','NOT_READY_CONTRACT',None,[]),('caught_exception','positive','NOT_READY_CONTRACT',None,['BOTH','caught_exception'])]:
 stem=root+'/full_'+name;source,config,out,dest=inputs(stem,kind);fresh('E959_driver.py',[source,out,dest,'qualification',*fault],stem+'/entry');v=io.read(dest);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['P1']==P1 and v['prediction_pass']is want and v['all_owned_children_ended'];full.append(dict(name=name,final=dest,P1=P1,prediction_pass=want))
partial=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  stem=root+'/partial_'+role+'_'+kind;source,config,out,dest=inputs(stem);v=run(source,out,dest,'qualification',role,kind);assert v['P0']=='PARTIAL_REQUIRED_TERMINAL_ROLE_ACTOR'and v['prediction_pass']is None and v['all_owned_children_ended'];partial.append(dict(role=role,kind=kind,final=dest))
t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/success',5);io.write(root+'/success_terminal.json',t);assert t['child_ended']and t['returncode']==0 and not t['timeout']
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
io.write(io.BASE+'/qualification.json',dict(status='PASS',owned_sourcefree_only=True,no_main_grid_before_freeze=True,hand_cases=hand,small_grid_questions=len(xs),small_grid_reference_mask_visits=visits,transformation_controls=transforms,invalid_refusals=invalid,corrupted_certificate_refusals=corrupt,fresh_full_final_flows=full,real_actor_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_key_refused=duplicate,standalone_success=True,all_owned_children_ended=True));print('E959 bounded owned scientific qualification passed; main grid not executed.')
