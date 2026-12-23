import itertools,copy
from tools.E993_bounds_A import analyse as A,prediction as PA
from tools.E993_bounds_B import analyse as B,prediction as PB
from tools.E991_owned_oracle import oracle
def costs(d,upper=None):
 upper=d if upper is None else upper;return dict(global_cost=d,span_cost=upper,cost_complete=True,compatible=d==upper,cost_gap=upper-d)
def qualify():
 strings=[''.join(v)for n in range(5)for v in itertools.product('ab',repeat=n)];pairs=permutations=0
 for a in strings:
  for b in strings:
   d=oracle(a,b)[0];old=costs(d);x=A(a,b,old);assert x==B(a,b,old);assert 0<=x['length_lower']<=x['count_lower']<=d;pairs+=1
   if len(a)<=3 and len(b)<=3:
    left={''.join(p)for p in itertools.permutations(a)};right={''.join(p)for p in itertools.permutations(b)};best=min(oracle(p,q)[0]for p in left for q in right);assert best==x['count_lower'];permutations+=1
 hands=[('a','aa','LENGTH_SUFFICIENT'),('a','b','HISTOGRAM_ONLY_SUFFICIENT'),('ab','ba','NOT_CERTIFIED_BY_THESE_TWO_BOUNDS'),('','', 'LENGTH_SUFFICIENT'),('é\0\r\n','e\u0301\0\r\n',None),('\ue000','x',None)]
 for a,b,kind in hands:
  d=oracle(a,b)[0];x=A(a,b,costs(d));assert x==B(a,b,costs(d))
  if kind is not None:assert x['certificate_kind']==kind
 assert A('abbcx','abbcy',costs(1,3))==B('abbcx','abbcy',costs(1,3))
 for d,span in [(None,None),(None,1),(1,None)]:
  old=dict(global_cost=d,span_cost=span,cost_complete=False,compatible=None,cost_gap=None);x=A('a','b',old);assert x==B('a','b',old)and x['certificate_kind']=='COST_UNASSESSED'
 refusals=0
 for edit in [lambda x:x.update(global_cost=True),lambda x:x.update(span_cost=True),lambda x:x.update(cost_complete=1),lambda x:x.update(compatible=1),lambda x:x.update(cost_gap=False),lambda x:x.update(cost_gap=0.0),lambda x:x.update(cost_gap=1),lambda x:x.update(global_cost=-1),lambda x:x.update(global_cost=0,span_cost=0)]:
  for fn in [A,B]:
   old=costs(1);edit(old)
   try:fn('a','b',old)
   except(ValueError,AssertionError):refusals+=1
   else:raise AssertionError('bad old costs')
 majority=0
 for n in range(21):
  for k in range(n+1):
   for c in range(n-k+1):
    possible={2*(k+t)>n for t in range(c+1)};want=None if n==0 or len(possible)>1 else next(iter(possible));assert PA(n,k,c)is PB(n,k,c)is want;majority+=1
 for fn in [PA,PB]:
  for args in [(True,0,0),(1,2,0),(1,1,1),(-1,0,0),(1,0,-1)]:
   try:fn(*args)
   except ValueError:pass
   else:raise AssertionError('invalid interval')
 return dict(status='PASS',exhaustive_binary_pairs=pairs,explicit_independent_permutation_minima=permutations,hand_cases=len(hands),strict_frozen_cost_refusals=refusals,all_majority_completion_intervals=majority,original_censors_not_backfilled=True,no_actual_DP_or_source=True)
