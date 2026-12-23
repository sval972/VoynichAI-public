from collections import defaultdict
from tools.E997_language_A import closure,move

def count(left,right,labels,length,budget,emit):
 if type(labels)is not int or labels<1 or type(length)is not int or length<0:raise ValueError('integer alphabet/length')
 a,ae,_=left;b,be,_=right;initial=(closure(1,ae),closure(1,be));frontier={initial:1};seen={initial};volume=initial[0].bit_count()+initial[1].bit_count();last=None
 budget.bound('product_state_cap',1);budget.bound('subset_volume_cap',volume)
 for depth in range(length+1):
  budget.time();bins=[0,0,0,0]
  for(x,y),multiplicity in frontier.items():
   code=0 if x&1 and y&1 else 1 if x&1 else 2 if y&1 else 3;bins[code]+=multiplicity
  row=dict(depth=depth,both=bins[0],reference_only=bins[1],alternative_only=bins[2],neither=bins[3],universe=labels**depth);assert sum(bins)==row['universe'];emit(row);last=row
  if depth==length:break
  next_frontier=defaultdict(int)
  for(x,y),multiplicity in frontier.items():
   for label in range(labels):
    budget.tick('subset_move_cap');pair=(move(x,label,a,ae),move(y,label,b,be))
    if pair not in seen:
     budget.bound('product_state_cap',len(seen)+1);v=volume+pair[0].bit_count()+pair[1].bit_count();budget.bound('subset_volume_cap',v);volume=v;seen.add(pair)
    next_frontier[pair]+=multiplicity
  frontier=next_frontier
 return dict(final_counts=last,distinct_product_states=len(seen),subset_membership_volume=volume)
