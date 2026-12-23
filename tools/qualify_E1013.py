from pathlib import Path
import sys,itertools,hashlib,copy
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1013_io as io
from tools.E1013_model_A import calculate as A
from tools.E1013_model_B import calculate as B
from tools.E1013_owned_fixtures import positive,config
from tools.E1013_driver import run
Q=io.BASE+'/qualification/v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);checks=[]
 ts,images=positive();a=A(ts,images);b=B(ts,images);assert a==b and a['primary'] is True and a['secondary'] is True and a['optima'][0]['score']==[1,1];checks.append('positive_eight_distinct_dihedral_orbits')
 swapped=images[:];swapped[0],swapped[1]=swapped[1],swapped[0];s=A(ts,swapped);assert s==B(ts,swapped) and s['primary'] is False and s['optima'][1]['score']==[1,1];checks.append('swapped_identity_negative')
 null=A([ts[0]]*8,[images[0]]*8);assert null==B([ts[0]]*8,[images[0]]*8) and null['primary'] is False and len({tuple(o['score']) for o in null['optima']})==1;checks.append('uninformative_all16ties')
 transformed=[[[[3*x[0]-7*x[1],x[1]],[5*y[0]+11*y[1],y[1]]] for x,y in points] for points in ts];assert A(transformed,images)==a==B(transformed,images);checks.append('negative_translation_positive_scale_invariance')
 duplicated=[[p for p in points for _ in range(2)] for points in ts];d=A(duplicated,images);assert d==B(duplicated,images) and d['optima']==a['optima'] and all(c['n']==16 for c in d['cells']);checks.append('duplicate_rows_counted_not_deduplicated')
 grid=[[[i,4],[j,4]] for j in range(-4,5) for i in range(-4,5)];img=(3,3,bytes([1,0,1,0,1,0,1,0,1]));z=A([grid]*8,[img]*8);assert z==B([grid]*8,[img]*8)
 for cell in z['cells']:
  expected=[];orientation=cell['orientation']
  for p in grid:
   x=F(*p[0])+1;y=F(*p[1])+1
   if orientation&1:x,y=y,x
   if orientation&2:x=2-x
   if orientation&4:y=2-y
   expected.append([min(range(3),key=lambda v:(abs(v-x),-v)),min(range(3),key=lambda v:(abs(v-y),-v))])
  assert cell['bbox']==[0,2,0,2] and cell['mapped']==expected and cell['hits']==sum(img[2][y*3+x]==cell['value'] for x,y in expected)
 checks.append('exhaustive81points8orientations_two_values_nearest_center_oracle')
 # An independent product-of-four-switches oracle covers every assignment and mean.
 table={(c['trajectory'],c['image'],c['orientation'],c['value']):F(*c['score']) for c in a['cells']};means={(r['mask'],r['orientation'],r['value']):F(*r['mean']) for r in a['means']}
 for switches in itertools.product([False,True],repeat=4):
  permutation=[];mask=sum((1<<g) for g,on in enumerate(switches) if on)
  for g,on in enumerate(switches):permutation.extend([2*g+1,2*g] if on else [2*g,2*g+1])
  for orientation,value in itertools.product(range(8),range(2)):
   expected=sum((table[t,image,orientation,value] for t,image in enumerate(permutation)),F(0))/8;assert means[mask,orientation,value]==expected
 checks.append('all256means_product_permutation_oracle')
 for name,points,pictures in [('zero_axis',[[[[0,1],[0,1]],[[0,1],[1,1]]]]*8,images),('empty_value',ts,[(3,3,b'\0'*9)]*8),('zero_box',ts,[(3,3,bytes([0,0,0,0,1,0,0,0,0]))]*8),('bad_sample',ts,[(3,3,bytes([0,1,2,0,1,0,1,0,1]))]*8),('missing_inputs',ts[:-1],images)]:
  for reader in [A,B]:
   try:reader(points,pictures);raise AssertionError('unsupported accepted:'+name)
   except io.Unsupported:pass
  checks.append(name)
 process=[];scenarios=[(None,None)]+[(r,f) for r in ['A','B'] for f in ['failure','missing','deadline','disagreement','ledger_mutation','ledger_truncation','file_missing','file_mutation','input_mutation']]
 for n,(role,fault) in enumerate(scenarios):
  root=Q+'/process/'+str(n);c=config(root);c['faults']={} if role is None else {role:fault};path=root+'/config.json';io.write(path,c);audit=run(path,root+'/run',True);io.write(root+'/audit.json',audit)
  if role is None:assert audit['P0']=='PASS_SCOPED_PROVENANCE' and audit['prediction_pass'] is False and audit['complete_ledgers_identical'] is True
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];process.append(dict(role=role,fault=fault,pass_check=True))
 # field3 is preserved in originals but does not change geometric samples.
 from tools.E1013_input_A import load as LA
 from tools.E1013_input_B import load as LB
 c=io.read(Q+'/process/0/config.json');pa,ia=LA(c['inputs']['A']);pb,ib=LB(c['inputs']['B']);assert pa==pb and ia==ib
 paths=['tools/E1013_io.py','tools/E1013_model_A.py','tools/E1013_model_B.py','tools/E1013_input_A.py','tools/E1013_input_B.py','tools/E1013_worker.py','tools/E1013_driver.py','tools/E1013_audit_ledger.py','tools/E1013_owned_fixtures.py','tools/qualify_E1013.py','tools/E1010_process_tree_v2.py','tools/E1000_frame_B.py']
 io.write('data/metadata/E1013_qualification.json',dict(utc=io.now(),status='PASS',scientific_checks=checks,process_cases=process,positive_fixture_result_SHA256=hashlib.sha256(io.canonical(a)).hexdigest(),actual_source_geometry_measurements=0,bindings={p:io.sha(p) for p in paths}));print('E1013 exact geometry/oracle/process qualifications PASS; no actual geometry measured.')
if __name__=='__main__':main()
