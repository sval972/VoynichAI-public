"""Edge-labelled Euler rearrangements preserve a feasible first-order path score."""
from collections import Counter,defaultdict
from fractions import Fraction
BOS='<BOS>'
def edges(words):
 if not words or BOS in words:raise ValueError('Nonempty path without BOS required')
 return list(zip([BOS]+list(words[:-1]),words))
def euler_order(words,rng):
 ee=edges(words);out=defaultdict(list)
 for i,(a,b) in enumerate(ee):out[a].append(i)
 for node in sorted(out):rng.shuffle(out[node])
 stack=[(BOS,None)];reverse=[]
 while stack:
  node,incoming=stack[-1]
  if out[node]:
   idx=out[node].pop();stack.append((ee[idx][1],idx))
  else:
   stack.pop()
   if incoming is not None:reverse.append(incoming)
 order=list(reversed(reverse))
 if sorted(order)!=list(range(len(words))):raise ValueError('Incomplete trail')
 witness=[words[i] for i in order]
 if Counter(edges(witness))!=Counter(ee):raise ValueError('Transition mismatch')
 return order

def path_probability(model,words):
 result=Fraction(1)
 for a,b in edges(words):result*=model.probability(a,b)
 return result

def movement(words,candidates,order):
 n=len(order);return dict(slots=n,identity_moved=sum(i!=j for i,j in enumerate(order)),candidate_values_changed=sum(candidates[i]!=candidates[j] for i,j in enumerate(order)),witness_values_changed=sum(words[i]!=words[j] for i,j in enumerate(order)),segments=1,identity_segments=int(order==list(range(n))),candidate_changed_segments=int(any(candidates[i]!=candidates[j] for i,j in enumerate(order))),witness_changed_segments=int(any(words[i]!=words[j] for i,j in enumerate(order))),adjacent_pairs=n-1,retained_adjacent_pairs=sum(b==a+1 for a,b in zip(order,order[1:])))
