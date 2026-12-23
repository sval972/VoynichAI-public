from pathlib import Path
import sys,copy,random,itertools
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1028_io as io
from tools.E1028_model_A import calculate as A
from tools.E1028_model_B import calculate as B
from tools.E1028_owned import fixture,example
from tools.E1028_driver_v2 import run
def main():
 root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 points=[example(i)[0] for i in range(2)];images=[(7,7,example(i)[1]) for i in range(2)];a=A(points,images);assert a==B(points,images) and a['primary'] and a['secondary'] and all(c['score']==[1,1] for c in [a['cells'][0],a['cells'][3]])
 assert a['cells'][0]['mapped']==[[3,6],[3,3],[3,0]];checks.append('known_vertical_horizontal_full_canvas_mapping_and_scores')
 for sx,sy,scale in [(7,-3,F(1)),(-5,9,F(2)),(0,0,F(1,10**164))]:
  p=[[[[(F(*v)*scale+[sx,sy][j]).numerator,(F(*v)*scale+[sx,sy][j]).denominator] for j,v in enumerate(row)] for row in case] for case in points];assert A(p,images)==B(p,images)==a
 duplicate=[p+[p[1]] for p in points];assert A(duplicate,images)==B(duplicate,images) and A(duplicate,images)['cells'][0]['n']==4;checks.append('signed_translated_uniform_scaled_tiny_and_duplicate_row_controls')
 # Three-pixel span: source midpoint x=1/4 lands at 1/2 and rounds upward.
 p=[[[[0,1],[0,1]],[[1,2],[0,1]],[[2,1],[0,1]]]]*2;im=[(3,3,bytes([1,1,1,0,0,0,1,1,1]))]*2
 assert A(p,im)==B(p,im) and A(p,im)['cells'][0]['mapped']==[[0,1],[1,1],[2,1]];checks.append('exact_half_tie_upward_oracle')
 rng=random.Random(1028)
 for i in range(80):
  p=[[[[rng.randrange(-9,10),1],[rng.randrange(-9,10),1]] for _ in range(5)] for _ in range(2)];im=[(9,9,bytes(rng.randrange(2) for _ in range(81))) for _ in range(2)];assert A(p,im)==B(p,im)
 checks.append('80_owned_random_exact_full_ledger_agreements')
 bad=[];z=copy.deepcopy(points);z[0]=[[[0,1],[0,1]]]*3;bad.append((z,images));z=copy.deepcopy(points);z[0][0][0]=[True,1];bad.append((z,images));z=copy.deepcopy(points);z[0][0][0]=[2,2];bad.append((z,images));z=copy.deepcopy(points);z[0][0][0]=[1,0];bad.append((z,images))
 bad.extend([(points,[(7,7,bytes([1]*49))]*2),(points,[(7,7,bytes(49))]*2),(points,[(7,6,bytes([1]*42))]*2),(points,[(True,True,b'\0')]*2)])
 for p,im in bad:
  for f in [A,B]:
   try:f(p,im);raise RuntimeError('unsupported input accepted')
   except (AssertionError,io.Unsupported,ZeroDivisionError):pass
 checks.append('strict_rational_bool_point_extent_and_square_empty_full_image_refusals')
 for variant,n,primary,secondary in [('positive',2,True,True),('swapped',2,False,True),('tied',2,False,True),('unsupported',2,None,None),('positive52',52,True,True)]:
  stem=root+'/'+variant;c=fixture(stem+'_inputs',n,variant if variant!='positive52' else 'positive');cp=stem+'.json';io.write(cp,c);r=run(cp,stem,True);io.write(stem+'_audit.json',r);assert r['P0']=='PASS_SCOPED_PROVENANCE' and r['prediction_pass'] is primary and r['secondary_prediction_pass'] is secondary;checks.append(variant+'_complete_pipeline')
 for role in ['A','B']:
  faults=['failure','missing','deadline','disagreement','input_mutation']+[name+'_'+kind+'_'+action for name in ['scores','groups'] for kind in ['ledger','receipt'] for action in ['missing','mutation','truncation']]
  for fault in faults:
   stem=root+'/'+role+'_'+fault;c=fixture(stem+'_inputs');c['faults']={role:fault};cp=stem+'.json';io.write(cp,c);r=run(cp,stem,True);io.write(stem+'_audit.json',r);assert r['prediction_pass'] is None and r['secondary_prediction_pass'] is None and r['all_owned_children_ended'];checks.append(role+'_'+fault)
 for role in ['A','B']:
  stem=root+'/'+role+'_bad_plane_metadata';c=fixture(stem+'_inputs');c['inputs'][role]['planes'][0]['SHA256']='0'*64;cp=stem+'.json';io.write(cp,c);r=run(cp,stem,True);io.write(stem+'_audit.json',r);assert r['prediction_pass'] is None;checks.append(role+'_bad_plane_metadata')
 paths=[p.relative_to(R).as_posix() for p in(R/'tools').glob('*E1028*.py')]+['tools/E1027_B.py','tools/E1018_data.py','tools/E1018_io.py','tools/E991_ledger_io.py'];io.write('data/metadata/E1028_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,actual52_scores=False,bindings={p:io.sha(p) for p in paths}));print('E1028 owned exact-model/complete52fixture/negative/process/full-ledger/source tests PASS; no actual source scores.')
if __name__=='__main__':main()
