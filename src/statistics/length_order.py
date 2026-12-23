"""E093 within-segment permutations conditional on every slot length."""
from collections import defaultdict

def conditioned_order(lengths,rng):
 bins=defaultdict(list)
 for i,n in enumerate(lengths):
  if n<0:raise ValueError('Negative length')
  bins[n].append(i)
 order=list(range(len(lengths)))
 for n in sorted(bins):
  destinations=bins[n];sources=destinations.copy();rng.shuffle(sources)
  for d,s in zip(destinations,sources):order[d]=s
 return order

def movement(order,candidates):
 return dict(identity_moved=sum(i!=j for i,j in enumerate(order)),candidate_values_changed=sum(candidates[i]!=candidates[j] for i,j in enumerate(order)))
