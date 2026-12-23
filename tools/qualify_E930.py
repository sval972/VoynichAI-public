from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E930_io as io
from tools.E930_energy import solve as A
from tools.E930_energy_reference import solve as B,maxflow
from tools.E930_audit import audit,certificate
from tools.E912_connector import measure as featureA
from tools.E912_connector_reference import measure as featureB
from tools.E918_controller import pack
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False)
for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
io.guard('OP_E930_registration_v1')
for p in (R/'tools').glob('*E930*.py'):ast.parse(p.read_text(encoding='utf8'))
def model(w,h,costs):return dict(width=w,height=h,costs=costs,weights=[0,1,2])
def expect(c,e,masks,counts):return dict(weight=c,energy=e,masks=masks,scores=[0]*len(masks),component_counts=counts)
cases=[('asymmetric_single',model(1,1,[[5,2]]),[expect(c,2,[1],[1])for c in range(3)]),
 ('single_tie',model(1,1,[[0,0]]),[expect(c,0,[0,1],[0,1])for c in range(3)]),
 ('pair_orientation',model(2,1,[[0,3],[3,0]]),[expect(c,c,[2],[1])for c in range(3)]),
 ('pair_ties',model(1,2,[[0,1],[1,0]]),[expect(0,0,[2],[1]),expect(1,1,[0,2,3],[0,1,1]),expect(2,1,[0,3],[0,1])]),
 ('blank_square',model(2,2,[[0,1]]*4),[expect(c,0,[0],[0])for c in range(3)]),
 ('solid_square',model(2,2,[[1,0]]*4),[expect(c,0,[15],[1])for c in range(3)]),
 ('checker_square',model(2,2,[[0,1],[1,0],[1,0],[0,1]]),[expect(0,0,[6],[2]),expect(1,2,[0,15],[0,1]),expect(2,2,[0,15],[0,1])])]
passed=[]
for name,m,e in cases:
 a=A(m);b,certs=B(m);v=audit(m,a,b,certs,e);assert v['prediction_pass'];assert [x['minimum']for x in a['conditions']]==e;passed.append(name)
 # Direct all-label energy checks on tiny hand-known fixtures above, no actual3x3.
 for cond in a['conditions']:
  assert len(cond['rows'])==2**(m['width']*m['height'])
invalid=[];base=cases[2][1]
def rejects(label,m):
 for f in [A,B]:
  try:f(m)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError('invalid accepted '+label)
 invalid.append(label)
for label,key,value in [('bool_width','width',True),('zero_height','height',0),('wide','width',4),('float_width','width',2.0),('unordered','weights',[1,0]),('repeat_weight','weights',[1,1]),('bool_weight','weights',[False]),('float_weight','weights',[0.0]),('high_weight','weights',[3]),('empty_weights','weights',[]),('wrong_count','costs',[]),('negative_cost','costs',[[0,-1],[1,0]]),('bool_cost','costs',[[0,True],[1,0]]),('float_cost','costs',[[0,1.0],[1,0]]),('high_cost','costs',[[0,101],[1,0]]),('short_pair','costs',[[0],[1,0]]),('tuple_costs','costs',((0,1),(1,0)))]:
 m=copy.deepcopy(base);m[key]=value;rejects(label,m)
rejects('extra_key',{**base,'extra':1});rejects('not_dictionary',[])
graphs=[]
for name,picture,score in [('two_bars',[[1,0,1],[1,0,1],[1,0,1]],0),('top_bridge',[[1,1,1],[1,0,1],[1,0,1]],1),('merged_lower',[[1,1,1],[1,1,1],[1,0,1]],0)]:
 a=featureA(picture,2,4);b=featureB(picture,2,4);assert a==b and a[0]==score;graphs.append(name)
flowcases=[]
for n in range(2,6):
 for seed in range(3):
  cap=[[0 if i==j else((i*7+j*3+seed)%5)for j in range(n)]for i in range(n)];s=0;t=n-1
  c=maxflow(cap,s,t);value=certificate(c)
  cuts=[]
  for bits in range(1<<(n-2)):
   side={s}|{i+1 for i in range(n-2)if bits&(1<<i)}
   cuts.append(sum(cap[i][j]for i in side for j in range(n)if j not in side))
  assert value==min(cuts);flowcases.append(dict(nodes=n,seed=seed,value=value,all_cuts=len(cuts)))
for name,cap,known in [('zero',[[0,0],[0,0]],0),('direct',[[0,7],[0,0]],7),('bottleneck',[[0,5,0],[0,0,2],[0,0,0]],2),('parallel',[[0,3,4,0],[0,0,0,3],[0,0,0,4],[0,0,0,0]],7)]:
 assert certificate(maxflow(cap,0,len(cap)-1))==known;flowcases.append(dict(name=name,value=known))
m=cases[3][1];e=cases[3][2];a=A(m);b,certs=B(m);corrupt=[]
def bad(label,aa,bb,cc,ee=e):
 try:audit(m,aa,bb,cc,ee)
 except(ValueError,TypeError,KeyError,IndexError):corrupt.append(label)
 else:raise AssertionError('corruption accepted '+label)
for label,mutate in [
 ('energy',lambda x:x['conditions'][0]['rows'][0].__setitem__(3,99)),
 ('bool_energy',lambda x:x['conditions'][0]['rows'][2].__setitem__(3,False)),
 ('float_energy',lambda x:x['conditions'][0]['rows'][2].__setitem__(3,0.0)),
 ('order',lambda x:x['conditions'][0]['rows'].reverse()),
 ('missing_row',lambda x:x['conditions'][0]['rows'].pop()),
 ('feature',lambda x:x['conditions'][0]['rows'][0].__setitem__(5,1)),
 ('feature_graph',lambda x:x['conditions'][0]['rows'][0].__setitem__(6,[[0,0,3,[]]])),
 ('partition',lambda x:x['conditions'][0]['rows'][0].__setitem__(4,[[0]])),
 ('unary',lambda x:x['conditions'][0]['rows'][0].__setitem__(1,123)),
 ('boundary_factor',lambda x:x['conditions'][0]['rows'][0].__setitem__(2,123)),
 ('minimizers',lambda x:x['conditions'][1]['minimum']['masks'].pop()),
 ('score_summary',lambda x:x['conditions'][0]['minimum']['scores'].__setitem__(0,1)),
 ('component_summary',lambda x:x['conditions'][0]['minimum']['component_counts'].__setitem__(0,2)),
 ('condition_order',lambda x:x['conditions'].reverse())]:
 x=copy.deepcopy(a);mutate(x);bad(label,x,copy.deepcopy(x),certs)
bad('producer_reference_disagreement',{},b,certs);bad('certificate_missing',a,b,certs[:-1])
for label,mutate in [('flow_value',lambda x:x[0].__setitem__('value',99)),('flow_residual',lambda x:x[0]['residual'][0].__setitem__(0,1)),('reachability',lambda x:x[0].__setitem__('reachable',[])),('bool_reachable',lambda x:x[0].__setitem__('reachable',[False])),('capacity_binding',lambda x:x[0]['capacity'][0].__setitem__(1,100)),('source_orientation',lambda x:x[0].__setitem__('source',0))]:
 x=copy.deepcopy(certs);mutate(x);bad(label,a,b,x)
wrong=copy.deepcopy(e);wrong[0]['masks']=[0];assert audit(m,a,b,certs,wrong)['prediction_pass']is False
for label,value in [('bool_expected',True),('float_expected',0.0)]:
 x=copy.deepcopy(e);x[0]['energy']=value;bad(label,a,b,certs,x)
strict=[]
for label,data in [('duplicate',b'{"width":1,"width":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('utf8',bytes([255]))]:
 try:io.decode(data)
 except(ValueError,UnicodeError):strict.append(label)
 else:raise AssertionError('strict JSON')
try:pack([('analysis',{}),('analysis',{})])
except ValueError:strict.append('duplicate_outer_final_key')
else:raise AssertionError('pack duplicate')
fresh=[]
def entry(name,m,e,fault_role='',fault_mode=''):
 source=root+'/'+name+'_model.json';expected=root+'/'+name+'_expected.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json'
 if type(m)==bytes:io.local(source).open('xb').write(m)
 else:io.write(source,m)
 io.write(expected,e)
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E930_final_driver.py',source,expected,out,dest,'qualification',fault_role,fault_mode]
 t=io.owned(command,root+'/'+name+'_controller',45);io.write(root+'/'+name+'_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];v=io.read(dest);assert v['all_owned_children_ended'];fresh.append(dict(name=name,final=dest,P0=v['P0'],P1=v['P1'],prediction=v['prediction_pass']))
 return v
for name,m,e in cases:
 v=entry('positive_'+name,m,e);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['prediction_pass']is True
v=entry('negative_expected',cases[3][1],wrong);assert v['prediction_pass']is False
v=entry('refused_model',{**base,'width':True},cases[2][2]);assert v['P1']=='NOT_READY_MODEL_CONTRACT'and v['prediction_pass']is None
v=entry('strict_duplicate',b'{"width":1,"width":2}',cases[2][2]);assert v['P1']=='NOT_READY_MODEL_CONTRACT'
controls=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  name='control_'+role+'_'+kind;v=entry(name,base,cases[2][2],role,kind);assert v['P0']=='PARTIAL_REQUIRED_MODEL_ACTOR'and v['prediction_pass']is None and len(v['actors'])==(1 if role=='A'else 2)
  target=v['actors'][-1];assert not io.local(target['result']).exists();t=io.read(target['terminal']);assert t['child_ended']
  assert (t['returncode']==7 if kind=='failure'else t['returncode']==0 if kind=='missing'else t['timeout'])
  controls.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',known_models=passed,invalid_model_cases=invalid,feature_only_cases=graphs,flow_cases=flowcases,auditor_corruption_refusals=corrupt,strict_refusals=strict,fresh_full_final_entries=fresh,real_actor_partial_controls=controls,all_owned_children_ended=True,no_actual_3x3_energy_enumeration=True,source_free=True,criteria_unchanged_first_qualification=True))
print('E930 qualification PASS: exact energies/ties/cuts/flow/feature controls, full final writer and real partials; no actual3x3 energy run.')
