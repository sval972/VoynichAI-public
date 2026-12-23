from collections import deque
from tools.E997_language_B import epsilon,step

# Directional implication only; opposite mismatches do not stop traversal.
def reference_only(first,second,alphabet_size,budget,emit=lambda row:None):
 trans1,eps1,_=first;trans2,eps2,_=second;initial=(epsilon({0},eps1),epsilon({0},eps2));seen={initial:0};queue=deque([initial]);predecessor={initial:None};index=0
 budget.bound('product_state_cap',1)
 while queue:
  x,y=queue.popleft();at=seen[(x,y)]
  if(0 in x and 0 not in y):
   q=(x,y);w=[]
   while predecessor[q]is not None:q,c=predecessor[q];w.append(c)
   return dict(reference_only=True,witness=list(reversed(w)),reference_accept=0 in x,alternative_accept=0 in y,exhausted=False)
  nexts=[]
  for c in range(alphabet_size):
   budget.tick('subset_move_cap');pair=(step(x,c,trans1,eps1),step(y,c,trans2,eps2))
   if pair not in seen:
    budget.bound('product_state_cap',len(seen)+1);seen[pair]=len(seen);predecessor[pair]=((x,y),c);queue.append(pair)
   nexts.append(seen[pair])
  def bits(states):return hex(sum(1<<q for q in states))
  emit(dict(state=at,left=bits(x),right=bits(y),successors=nexts,status='FULLY_EXPANDED'));index+=1
 return dict(reference_only=False,witness=None,reference_accept=None,alternative_accept=None,exhausted=True)
