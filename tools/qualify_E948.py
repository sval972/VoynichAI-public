from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
from tools.E948_components import solve as A,bounds,components
from tools.E948_components_reference import solve as B,interval,parts
from tools.E948_audit import audit,certificate
from tools.E918_controller import pack
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False)
for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
for p in (R/'tools').glob('*E948*.py'):ast.parse(p.read_text(encoding='utf8'))
def model(w,h):return dict(width=w,height=h,connectivity=4,scope='ALL_INTERVALS',expected_intervals=3**(w*h),expected_completion_visits=4**(w*h))
cases=[]
for w,h,L,U,lo,hi in [(1,1,0,0,0,0),(1,1,0,1,0,1),(1,1,1,1,1,1),(1,2,0,3,0,1),(1,2,1,3,1,1),(2,2,0,6,0,2),(2,2,1,15,1,2),(2,2,9,15,1,2),(2,2,3,3,1,1),(2,2,15,15,1,1)]:
 a=bounds(L,U,w,h);b=interval(L,U,w,h);assert (a['minimum'],a['maximum'])==(b['minimum'],b['maximum'])==(lo,hi);assert certificate(a,w,h);cases.append([w,h,L,U,lo,hi])
grids=[]
for w,h in [(1,1),(1,2),(2,1),(2,2)]:
 v=model(w,h);a=A(v);b=B(v);out=audit(v,a,b);assert out['prediction_pass'];grids.append(out)
counts=[]
for mask,expected in [(0,0),(1,1),(3,1),(6,2),(9,2),(15,1)]:assert len(components(mask,2,2))==len(parts(mask,2,2))==expected;counts.append([mask,expected])
invalid=[];base=model(2,2)
def rejects(name,value):
 for fn in [A,B]:
  try:fn(value)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError('invalid accepted '+name)
 invalid.append(name)
for name,key,value in [('boolwidth','width',True),('floatwidth','width',2.0),('zerowidth','width',0),('width4','width',4),('negativeheight','height',-1),('height4','height',4),('eight','connectivity',8),('boolconnect','connectivity',True),('wrongscope','scope','ALL_MASKS'),('boolexpected','expected_intervals',True),('floatexpected','expected_intervals',81.0),('negativeexpected','expected_completion_visits',-1),('hugeexpected','expected_intervals',10**10)]:
 v=copy.deepcopy(base);v[key]=value;rejects(name,v)
rejects('extra',{**base,'extra':1});rejects('missing',{k:v for k,v in base.items()if k!='scope'});rejects('notdict',[])
for name,L,U in [('negative',-1,15),('outside',0,16),('not_subset',2,1),('boolL',True,3),('boolU',0,True),('floatL',0.0,3)]:
 for fn in [bounds,interval]:
  try:fn(L,U,2,2)
  except(ValueError,TypeError):pass
  else:raise AssertionError(name)
 invalid.append(name)
a=A(base);b=B(base);corrupt=[]
target=next(i for i,row in enumerate(a['rows'])if(row['L'],row['U'])==(0,15))
def bad(name,aa,bb):
 try:audit(base,aa,bb)
 except(ValueError,TypeError,KeyError,IndexError):corrupt.append(name)
 else:raise AssertionError('corruption accepted '+name)
for name,change in [('cover',lambda row:row.update(cover=[])),('matching',lambda row:row.update(matching=[[0,1],[0,2]])),('independent',lambda row:row.update(independent=[0,1,2,3])),('H',lambda row:row.update(H=0)),('minwitness',lambda row:row.update(minimum_mask=1)),('maxwitness',lambda row:row.update(maximum_mask=15)),('boolminimum',lambda row:row.update(minimum=False)),('floatmaximum',lambda row:row.update(maximum=2.0)),('edge_not_present',lambda row:row.update(matching=[[0,3],[1,2]]))]:
 aa=copy.deepcopy(a);change(aa['rows'][target]);bad(name,aa,b)
aa=copy.deepcopy(a);aa['rows'].pop();bad('missing_interval',aa,b)
aa=copy.deepcopy(a);aa['rows'].append(copy.deepcopy(aa['rows'][0]));bad('duplicate_interval',aa,b)
aa=copy.deepcopy(a);aa['mask_component_counts'][6]=1;bad('binary_count',aa,b)
bb=copy.deepcopy(b);bb['completion_visits']+=1;bad('total_visits',a,bb)
bb=copy.deepcopy(b);bb['rows'][0]['completion_visits']+=1;bad('interval_visits',a,bb)
bb=copy.deepcopy(b);bb['rows'][-1]['maximum']=99;bad('reference_extremum',a,bb)
aa=copy.deepcopy(a);aa['connectivity']=8;bad('grid_binding',aa,b)
reordered=copy.deepcopy(a);reordered['rows'].reverse();assert audit(base,reordered,b)['prediction_pass']
wrong={**base,'expected_intervals':82};assert audit(wrong,a,b)['prediction_pass']is False
strict=[]
for name,data in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',bytes([255]))]:
 try:io.decode(data)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError('strict JSON '+name)
try:pack([('analysis',{}),('analysis',{})])
except ValueError:strict.append('duplicate_final_key')
else:raise AssertionError('pack')
fresh=[]
def entry(name,v,role='',kind=''):
 source=root+'/'+name+'_spec.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json';io.write(source,v)
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_final_driver.py',source,out,dest,'qualification',role,kind]
 t=io.owned(command,root+'/'+name+'_controller',60);io.write(root+'/'+name+'_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
 result=io.read(dest);assert result['all_owned_children_ended'];return result,dest
for name,v,role,kind,want,stage in [('positive',base,'','',True,'EXACT_COMPONENT_EXTREMA_VERIFIED'),('negative',wrong,'','',False,'EXACT_COMPONENT_EXTREMA_CONTRADICTED'),('refusal',{**base,'width':True},'','',None,'NOT_READY_CONTRACT'),('exception',base,'BOTH','caught_exception',None,'NOT_READY_CONTRACT')]:
 result,dest=entry(name,v,role,kind);assert result['P0']=='PASS_SCOPED_PROVENANCE'and result['prediction_pass']is want and result['P1']==stage
 if name=='exception':assert result['analysis']['actor_reported_exception']
 fresh.append(dict(name=name,final=dest,P0=result['P0'],P1=stage,prediction=want))
partial=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  name=role+'_'+kind;result,dest=entry(name,base,role,kind);assert result['P0']=='PARTIAL_REQUIRED_COMPONENT_ACTOR'and result['prediction_pass']is None and len(result['actors'])==(1 if role=='A'else 2)
  actor=result['actors'][-1];assert not io.local(actor['result']).exists();t=io.read(actor['terminal']);assert t['child_ended']
  assert(t['returncode']==7 if kind=='failure'else t['returncode']==0 if kind=='missing'else t['timeout']);partial.append(dict(name=name,final=dest))
t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/success',5);io.write(root+'/success_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',hand_extrema_cases=cases,small_exhaustive_grids=grids,hand_binary_counts=counts,invalid_cases=invalid,auditor_corruption_refusals=corrupt,order_independence=True,strict_refusals=strict,fresh_full_final_entries=fresh,real_actor_partial_controls=partial,standalone_success=True,all_owned_children_ended=True,no_actual_3x3_exhaustive_run=True,source_free=True))
print('E948 small known answers, certificates, full final and both-position partial controls PASS; main3x3 not run.')
