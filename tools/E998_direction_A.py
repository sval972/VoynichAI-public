from collections import deque
from tools.E997_language_A import closure,move

# Directional implication only; opposite mismatches do not stop traversal.
def reference_only(left,right,labels,budget,emit=lambda row:None):
 a,ae,_=left;b,be,_=right;start=(closure(1,ae),closure(1,be));queue=deque([0]);pairs=[start];seen={start:0};parents=[None];moves=0
 budget.bound('product_state_cap',1)
 def word(index):
  result=[]
  while parents[index]is not None:index,label=parents[index];result.append(label)
  return list(reversed(result))
 if bool(start[0]&1) and not bool(start[1]&1):return dict(reference_only=True,witness=[],reference_accept=bool(start[0]&1),alternative_accept=bool(start[1]&1),exhausted=False)
 while queue:
  index=queue.popleft();x,y=pairs[index];successors=[]
  for label in range(labels):
   budget.tick('subset_move_cap');moves+=1;pair=(move(x,label,a,ae),move(y,label,b,be))
   if pair not in seen:
    budget.bound('product_state_cap',len(pairs)+1);target=len(pairs);seen[pair]=target;pairs.append(pair);parents.append((index,label));queue.append(target)
   else:target=seen[pair]
   successors.append(target)
   if bool(pair[0]&1) and not bool(pair[1]&1):
    emit(dict(state=index,left=hex(x),right=hex(y),successors=successors,status='WITNESS_PREFIX'));return dict(reference_only=True,witness=word(index)+[label],reference_accept=bool(pair[0]&1),alternative_accept=bool(pair[1]&1),exhausted=False)
  emit(dict(state=index,left=hex(x),right=hex(y),successors=successors,status='FULLY_EXPANDED'))
 return dict(reference_only=False,witness=None,reference_accept=None,alternative_accept=None,exhausted=True)
