from pathlib import Path
import sys,random,itertools,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now,local
from tools.E997_budget import Budget,Censored
from tools.E1001_count_A import count as A
from tools.E1001_count_B import count as B
from tools.E991_ledger_io import Writer
caps=dict(product_state_cap=10000,subset_volume_cap=1000000,subset_move_cap=1000000,actor_seconds=30)
def forms(graph):
 trans,eps=graph;n=len(eps);a=([{c:sum(1<<v for v in dest)for c,dest in trans[u].items()}for u in range(n)],[sum(1<<v for v in eps[u])for u in range(n)],0);b=({u:{c:set(v)for c,v in trans[u].items()}for u in range(n)},{u:set(eps[u])for u in range(n)},0);return a,b
def accepts(graph,word):
 trans,eps=graph
 def close(q):
  changed=True
  while changed:
   old=set(q)
   for s in old:q.update(eps[s])
   changed=q!=old
  return q
 states=close({0})
 for c in word:
  next_states=set()
  for s in states:
   for t in trans[s].get(c,[]):next_states.add(t)
  states=close(next_states)
 return 0 in states
def truth(g,h,labels,length):
 rows=[]
 for n in range(length+1):
  values=[0]*4
  for word in itertools.product(range(labels),repeat=n):
   a,b=accepts(g,word),accepts(h,word);values[0 if a and b else 1 if a else 2 if b else 3]+=1
  rows.append(dict(depth=n,both=values[0],reference_only=values[1],alternative_only=values[2],neither=values[3],universe=labels**n))
 return rows
def run(g,h,labels,length):
 ga,gb=forms(g);ha,hb=forms(h);ar=[];br=[];A(ga,ha,labels,length,Budget(caps),ar.append);B(gb,hb,labels,length,Budget(caps),br.append);assert ar==br==truth(g,h,labels,length);return ar
rng=random.Random(1001);models=0;memberships=0
for _ in range(240):
 graphs=[]
 for which in range(2):
  n=rng.randrange(1,5);graphs.append(([{c:[v for v in range(n)if rng.random()<.3]for c in range(2)}for u in range(n)],[[v for v in range(n)if rng.random()<.12]for u in range(n)]))
 rows=run(*graphs,2,5);models+=1;memberships+=126
 # Fixed label permutation must preserve the distinct-string partition.
 swapped=[([{1-c:list(v)for c,v in t.items()}for t in g[0]],g[1])for g in graphs];assert run(*swapped,2,5)==rows
all_words=([{0:[0],1:[0]}],[[]]);empty=([{}],[[]]);duplicate=([{0:[1,2]},{1:[0]},{1:[0]}],[[],[],[]]);epsilon_cycle=([{0:[1]},{1:[0]}],[[1],[0]])
for g,h in [(all_words,all_words),(all_words,empty),(empty,all_words),(duplicate,empty),(epsilon_cycle,duplicate)]:run(g,h,2,6);models+=1
# Large integers and exact universe, without enumerating or materializing strings.
all_seventeen=([{c:[0]for c in range(17)}],[[]])
for fn,forms_index in [(A,0),(B,1)]:
 rows=[];fn(forms(all_seventeen)[forms_index],forms(all_seventeen)[forms_index],17,41,Budget(caps),rows.append);assert rows[-1]['both']==17**41 and rows[-1]['reference_only']==rows[-1]['alternative_only']==rows[-1]['neither']==0
censors=[]
for name,patch,seconds in [('state',{'product_state_cap':0},1),('move',{'subset_move_cap':0},1),('volume',{'subset_volume_cap':0},1),('time',{},0)]:
 for index,fn in enumerate([A,B]):
  try:fn(forms(all_words)[index],forms(empty)[index],2,2,Budget(dict(caps,**patch),seconds=seconds),lambda row:None)
  except Censored:censors.append(name+str(index))
  else:raise AssertionError(name)
folder='results/E1001/v1/qualification';local(folder).mkdir(parents=True,exist_ok=True)
for index,fn in enumerate([A,B]):
 writer=Writer(local(folder+'/owned_tiny_cap_v2_'+str(index)+'.jsonl.gz'),1)
 def emit(row):
  try:writer.add(row)
  except ValueError as e:raise Censored('COUNT_LEDGER')from e
 try:fn(forms(all_words)[index],forms(empty)[index],2,2,Budget(caps),emit)
 except Censored:censors.append('ledger'+str(index))
 else:raise AssertionError('ledger')
 finally:writer.close()
for bad in [True,-1]:
 for index,fn in enumerate([A,B]):
  try:fn(forms(all_words)[index],forms(empty)[index],bad,2,Budget(caps),lambda row:None)
  except ValueError:pass
  else:raise AssertionError('alphabet type')
write('results/E1001/v1/math_qualification_v2.json',dict(utc=now(),status='PASS',random_and_explicit_models=models,exhaustive_membership_evaluations_at_least=memberships,label_permutation_cases=240,large_integer_17_power_41=True,explicit_censors=censors,duplicate_derivation_epsilon_cycles_dead_states=True,no_actual_source_read=True,bindings={p:sha(p)for p in ['tools/E1001_count_A.py','tools/E1001_count_B.py','tools/qualify_E1001_math_v2_OP.py','tools/E997_language_A.py','tools/E997_language_B.py','tools/E997_budget.py','tools/E991_ledger_io.py']}))
print('E1001 exact distinct-string partition/third-method enumeration/metamorphic/large-integer/censor checks PASS.')
