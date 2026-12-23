from pathlib import Path
import sys,itertools
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1019_io as io
from tools.E1019_A import calculate as A
from tools.E1019_B import calculate as B,ratio,subtract,multiply,divide,less
from tools.E1019_driver import run
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[];count=0
 vals=[F(-10**64,3),F(-1,7),F(0),F(1,10**164),F(4,3)]
 for a,b in itertools.product(vals,repeat=2):
  p=[a.numerator,a.denominator];q=[b.numerator,b.denominator]
  for op,expected in [(subtract,a-b),(multiply,a*b)]:
   v=op(p,q);assert F(*v)==expected and v==ratio(*v);count+=1
  assert less(p,q)==(a<b)
  if b!=0:assert F(*divide(p,q))==a/b;count+=1
 checks.append(dict(integer_arithmetic_oracle_checks=count))
 for e,q in itertools.product([[2,9],[3,7],[1,10**164]],[[0,1],[1,2],[1,1]]):
  a=A(e,q);assert a==B(e,q) and a['analytic_identity'] is True and a['normalized'][1][0]==q
 checks.append('owned_endpoint_interior_tiny_epsilon_exact_identities')
 for e,q in [([0,1],[0,1]),([-1,3],[0,1]),([1,0],[0,1]),([2,2],[0,1]),([1,3],[2,2]),([1,3],[-1,1]),([1,3],[2,1])]:
  for calc in [A,B]:
   try:calc(e,q);raise RuntimeError('invalid rational/domain accepted')
   except (AssertionError,ZeroDivisionError):pass
 checks.append('invalid_ratios_and_domain_refused')
 base=dict(epsilons=[[2,9],[3,7]],qs=[[0,1],[1,1]])
 for variant,qs,expected in [('two',[[0,1],[1,1]],False),('one',[[1,2]],True)]:
  c=dict(base,qs=qs);cp=root+'/'+variant+'.json';io.write(cp,c);a=run(cp,root+'/'+variant,True);io.write(root+'/'+variant+'_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass']==expected and a['secondary_prediction_pass']==(not expected);checks.append(variant+'_full_certificate')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation']:
   stem=root+'/'+role+'_'+fault;cp=stem+'.json';io.write(cp,dict(base,faults={role:fault}));a=run(cp,stem,True);io.write(stem+'_audit.json',a);assert a['prediction_pass'] is None and a['secondary_prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1019*.py')];io.write('data/metadata/E1019_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_family_run=False,bindings={p:io.sha(p) for p in paths}));print('E1019 qualification PASS:exact arithmetic/owned endpoint-interior limits/negative certificates/both-position process controls; actual family run absent.')
if __name__=='__main__':main()
