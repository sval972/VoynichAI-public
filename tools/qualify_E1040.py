from pathlib import Path
import sys,itertools,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1040_io as io
from tools import E1040_geometry_A as A,E1040_geometry_B as B
from tools.E1040_owned import bind,FIXTURES,row
from tools.E1040_driver import run
from tools.E1040_worker import run as worker
from tools.E1040_lifecycle import runtime,render,exact_return
from tools.E1039_writer import Writer
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];points=list(itertools.product(range(-1,2),repeat=2));segments=list(itertools.product(points,repeat=2));digest=hashlib.sha256();count=0
 for a,b in segments:
  for c,d in segments:
   left=A.intersects(a,b,c,d);right=B.intersects(a,b,c,d);assert type(left)is bool and left==right;digest.update(io.canonical(dict(ordinal=count,points=[a,b,c,d],intersects=left)));count+=1
 assert count==6561;checks.append('6561_exhaustive_closed_integer_segment_pairs')
 known=[(((0,0),(1,1),(0,1),(1,0)),True),(((0,0),(1,0),(1,0),(1,1)),True),(((0,0),(3,0),(1,0),(2,0)),True),(((0,0),(1,0),(2,0),(3,0)),False),(((1,0),(1,0),(0,0),(2,0)),True),(((3,0),(3,0),(0,0),(2,0)),False),(((-2147483648,-2147483648),(2147483647,2147483647),(-2147483648,2147483647),(2147483647,-2147483648)),True)]
 for coords,expected in known:assert A.intersects(*coords)is expected and B.intersects(*coords)is expected
 checks.append('explicit_fractional_crossing_endpoints_parallel_points_and_signed32bit_extremes')
 cases=list(FIXTURES)+[[[(-1,0),(1,0)],[(0,-1),(0,1)],[(-1,-1),(1,1)]],[[(0,0),(2,0)],[(0,0),(2,0)]],[[(0,0),(2,0),(4,0)],[(3,-1),(3,1),(1,1),(1,-1)]]]
 transforms=[lambda x,y:(x,y),lambda x,y:(x+7,y-11),lambda x,y:(2*x,2*y),lambda x,y:(-3*x,-3*y),lambda x,y:(y,x),lambda x,y:(-x,y),lambda x,y:(x+y,y),lambda x,y:(-y,x)]
 for i,groups in enumerate(cases):
  graph=A.graph(groups);assert graph==B.graph(groups)and A.describe(groups)==B.describe(groups)
  if i<4:assert graph['component_count']==[1,2,1,1][i]
  if i==4:assert sum(e['intersects']for e in graph['pairs'])==3 and graph['component_count']==1
  if i==6:assert graph['pairs'][0]['witness_segment_indices']==[0,2]
  for transform in transforms:
   changed=[[transform(x,y)for x,y in group]for group in groups];assert A.graph(changed)==B.graph(changed)==graph
 checks.append('full_graphs_partitions_first_witness_and_all8_affine_controls')
 parallel=[[(0,0),(1,0)],[(0,1),(1,1)]];collapsed=[[(x,0)for x,y in g]for g in parallel];assert A.graph(parallel)==B.graph(parallel)and A.graph(collapsed)==B.graph(collapsed)and A.graph(parallel)!=A.graph(collapsed);checks.append('singular_projection_counterexample')
 io.write(io.BASE+'/source_free_controls.json',dict(utc=io.now(),status='PASS',exhaustive_segment_cases=count,complete_comparison_fingerprint=digest.hexdigest(),graph_cases=len(cases),affine_controls_per_case=8,singular_projection_changes_graph=True,analytic_argument='reports/E1040_SOURCE_FREE_COMPONENT_ARGUMENT.md',analytic_argument_SHA256=io.sha('reports/E1040_SOURCE_FREE_COMPONENT_ARGUMENT.md'),finite_checks_not_universal_or_physical_proof=True,actual_source_geometry_runs=0))
 folder=root+'/censored_poison';p=bind(folder+'/input',cap=0);cp=folder+'/config.json';io.write(cp,dict(problem=p));calls=[]
 def poison(groups):calls.append(True);raise RuntimeError('intersections forbidden before whole-cohort eligibility')
 saved=[A.graph,B.graph]
 try:
  A.graph=B.graph=poison
  for role in ['A','B']:
   dest=folder+'/'+role+'.json';assert worker(role,cp,dest,True)==0;v=io.read(dest);assert v['status']=='CENSORED_LOGICAL_PAIR_BUDGET'and v['graphs']is None and v['geometry_records_evaluated']==0 and v['projection']['geometry']is None
 finally:A.graph,B.graph=saved
 assert calls==[];checks.append('overcap_whole_preflight_zero_geometry_poison')
 variants=[('positive',None,None,True,True),('no_reduction',[[[(0,0)],[(2,2)]]],None,False,True),('all_connected',[[[(0,0),(2,2)],[(0,2),(2,0)]]],None,True,False),('censored',None,0,None,None),('empty',[],None,False,False)]
 for name,fixtures,cap,primary,secondary in variants:
  folder=root+'/pipeline_'+name;p=bind(folder+'/input',fixtures,cap);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is primary and a['secondary_prediction_pass']is secondary and a['all_owned_children_ended'];raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  if name=='positive':assert a['projection']['preflight']==dict(records=4,groups=8,model_segments=9,model_zero_length_segments=3,singleton_groups=2,logical_pairs=5)and a['projection']['geometry']==dict(records=4,multi_group_records=3,reduced_component_records=2,all_groups_disjoint_multi_records=1,intersection_edges=3)
  if name=='censored':assert a['complete_graph_ledgers_identical']is None and a['projection']['geometry']is None
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad whole original aggregate accepted')
   except ValueError:pass
  checks.append(name+'_full_pipeline_original_return')
 for role in ['A','B']:
  faults=['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation','input_mutation','preflight_ledger_missing','preflight_ledger_mutation','preflight_ledger_truncation','preflight_receipt_missing','preflight_receipt_mutation','preflight_receipt_truncation']
  for fault in faults:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 for name,mutator in [('coordinate_bool',lambda r:r['strokes'][0]['points'][0].__setitem__(0,True)),('bad_ordinal',lambda r:r.__setitem__('ordinal',99)),('empty_group',lambda r:r['strokes'][0].update(point_count=0,points=[])),('coordinate_out_of_range',lambda r:r['strokes'][0]['points'][0].__setitem__(0,2147483648))]:
  folder=root+'/'+name;p=bind(folder+'/input',fixtures=FIXTURES[:1]);bad=row(0,FIXTURES[0]);mutator(bad)
  for role in ['A','B']:
   path=folder+'/'+role+'_invalid.gz';writer=Writer(path,p['container_limits']);writer.add(bad);r=writer.receipt();rp=folder+'/'+role+'_invalid_receipt.json';io.write(rp,r);p['inputs'][role]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp),rows=1,decoded_SHA256=r['decoded_SHA256'])
  cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['all_owned_children_ended'];checks.append(name+'_source_contract_refusal')
 p=bind(root+'/strict/input');p['logical_pair_cap']=True
 try:io.validate(p,True);raise RuntimeError('bool pair cap accepted')
 except AssertionError:pass
 checks.append('strict_budget_integer')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({d['path']for d in r})==len(r);paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1040*.py')]+['tools/E1039_container.py','tools/E1039_writer.py','tools/E1010_process_tree_v2.py','reports/E1040_SOURCE_FREE_COMPONENT_ARGUMENT.md',io.BASE+'/source_free_controls.json'];io.write('data/metadata/E1040_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_geometry_runs=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1040 owned exact intersections/graphs/affine/budget/ledger/receipt/source/process/original-return qualification PASS; no actual geometry.')
if __name__=='__main__':main()
