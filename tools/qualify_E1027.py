from pathlib import Path
import sys,itertools,copy
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1027_io as io
from tools.E1027_A import calculate as A,normalize as NA
from tools.E1027_B import calculate as B,normalize as NB,rat,add,sub,mul,div,lt
from tools.E1027_driver import run

def points(v):return [[[x,1],[y,1]] for x,y in v]
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];count=0
 vals=[F(-10**64,3),F(-1,7),F(0),F(1,10**164),F(4,3)]
 for a,b in itertools.product(vals,repeat=2):
  p=[a.numerator,a.denominator];q=[b.numerator,b.denominator]
  for op,expected in [(add,a+b),(sub,a-b),(mul,a*b)]:assert F(*op(p,q))==expected;count+=1
  assert lt(p,q)==(a<b)
  if b:assert F(*div(p,q))==a/b;count+=1
 checks.append(dict(reduced_integer_arithmetic_oracle_checks=count))
 owned=[points([(2,3),(2,5),(2,7)]),points([(2,3),(4,3),(6,3)]),points([(2,3),(6,5),(4,7)]),points([(9,8),(9,8),(9,8)])]
 tiny=[[[0,1],[0,1]],[[1,10**164],[0,1]],[[1,10**164],[1,10**164]]];owned.append(tiny)
 for p in owned:assert A(p)==B(p)
 assert NA(owned[0])['normalized']==[[[1,2],[1,1]],[[1,2],[1,2]],[[1,2],[0,1]]]
 assert NA(owned[1])['normalized']==[[[0,1],[1,2]],[[1,2],[1,2]],[[1,1],[1,2]]]
 assert NB(owned[3])['normalized'] is None
 checks.append('known_vertical_horizontal_point_and_tiny_positive_extent_cases')
 for p in [[],None,[[[True,1],[0,1]]],[[[1,0],[0,1]]],[[[1,-1],[0,1]]],[[[2,2],[0,1]]],[[[0,1]]],[[[0,1],[0,1],[0,1]]]]:
  for f in [NA,NB]:
   try:f(p);raise RuntimeError('malformed point accepted')
   except (AssertionError,TypeError,ZeroDivisionError):pass
 checks.append('strict_types_empty_shape_noncanonical_denominator_refusals')
 p=points([(0,0),(4,0),(0,2)]);distorted=points([(0,0),(4,0),(0,4)])
 assert NA(p)['normalized']!=NA(distorted)['normalized'] and NB(p)['normalized']!=NB(distorted)['normalized'];checks.append('anisotropic_scale_is_not_an_invariance')
 base=dict(owned_cases=owned)
 for variant,cases in [('mixed',owned),('supported',owned[:3])]:
  cp=root+'/'+variant+'.json';io.write(cp,dict(owned_cases=cases));a=run(cp,root+'/'+variant,True);io.write(root+'/'+variant+'_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is True and a['secondary_prediction_pass'] is True;checks.append(variant+'_full_ledger')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation']:
   stem=root+'/'+role+'_'+fault;cp=stem+'.json';io.write(cp,dict(base,faults={role:fault}));a=run(cp,stem,True);io.write(stem+'_audit.json',a);assert a['prediction_pass'] is None and a['secondary_prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 paths=[p.relative_to(R).as_posix() for p in(R/'tools').glob('*E1027*.py')];io.write('data/metadata/E1027_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_grid_run=False,bindings={p:io.sha(p) for p in paths}));print('E1027 qualification PASS: owned arithmetic/domain/invariance/stability and both-position process/ledger failures; actual729grid absent.')
if __name__=='__main__':main()
