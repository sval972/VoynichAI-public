"""E094 exact weighted support bounds under preserved-final/count constraints."""
from itertools import combinations
from collections import Counter

def bounds(graph,ordinary=22,finals=5,cap=100000):
 n=len(graph['alphabet']);required=max(0,n-ordinary)
 if n>ordinary+finals:return dict(inventory_feasible=False,required_observed_finals=required,candidate_combinations=0,compatible_subsets=[],mechanisms={m:dict(feasible=False,reason='inventory_capacity',feasible_subsets=0,by_cardinality={},minimum_support=None,maximum_support=None,maximum_sets=[]) for m in ['MISSING_ALLOWED','OBSERVED_FIVE']})
 forbidden={tuple(sorted((a,b))) for a,b,_ in graph['edges']};subsets=[];visited=0
 for k in range(finals+1):
  for chosen in combinations(graph['eligible'],k):
   visited+=1
   if visited>cap:raise RuntimeError('Candidate combination cap exceeded')
   if any((a,b) in forbidden for a,b in combinations(chosen,2)):continue
   subsets.append(dict(indices=list(chosen),cardinality=k,support=sum(graph['frequency'][i] for i in chosen)))
 mechanisms={}
 for mode in ['MISSING_ALLOWED','OBSERVED_FIVE']:
  rr=[r for r in subsets if (r['cardinality']>=required if mode=='MISSING_ALLOWED' else r['cardinality']==finals)];best=max((r['support'] for r in rr),default=None);mechanisms[mode]=dict(feasible=bool(rr),reason=None if rr else 'no_compatible_subset',feasible_subsets=len(rr),by_cardinality=dict(sorted(Counter(str(r['cardinality']) for r in rr).items())),minimum_support=min((r['support'] for r in rr),default=None),maximum_support=best,maximum_sets=[r['indices'] for r in rr if r['support']==best])
 return dict(inventory_feasible=True,required_observed_finals=required,candidate_combinations=visited,compatible_subsets=subsets,mechanisms=mechanisms)

FINALS=set('ךםןףץ')
def final_audit(rows):
 out=[]
 for r in rows:
  positions=[dict(index=i,unit=c) for i,c in enumerate(r['target']) if c in FINALS];out.append(dict(**r,final_positions=positions,final_count=len(positions),contains_final=bool(positions),multiple_finals=len(positions)>1,nonterminal_final=any(p['index']!=len(r['target'])-1 for p in positions)))
 return out
