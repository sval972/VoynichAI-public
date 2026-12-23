from tools.E997_language_B import epsilon,step

def count(first,second,alphabet_size,max_length,budget,emit):
 if type(alphabet_size)!=int or alphabet_size<=0 or type(max_length)!=int or max_length<0:raise ValueError('alphabet/length')
 t1,e1,_=first;t2,e2,_=second;start=(epsilon({0},e1),epsilon({0},e2));current={start:1};visited=set([start]);members=len(start[0])+len(start[1]);answer=None
 budget.bound('product_state_cap',len(visited));budget.bound('subset_volume_cap',members)
 for position in range(max_length+1):
  budget.time();counts={'both':0,'reference_only':0,'alternative_only':0,'neither':0}
  for state,ways in current.items():
   l,r=(0 in state[0]),(0 in state[1]);name='both'if l and r else'reference_only'if l else'alternative_only'if r else'neither';counts[name]+=ways
  answer=dict(depth=position,**counts,universe=pow(alphabet_size,position));assert sum(counts.values())==answer['universe'];emit(answer)
  if position==max_length:return dict(final_counts=answer,distinct_product_states=len(visited),subset_membership_volume=members)
  following={}
  for states,weight in current.items():
   for character in range(alphabet_size):
    budget.tick('subset_move_cap');next_states=(step(states[0],character,t1,e1),step(states[1],character,t2,e2))
    if next_states not in visited:
     budget.bound('product_state_cap',len(visited)+1);new_members=members+sum(map(len,next_states));budget.bound('subset_volume_cap',new_members);visited.add(next_states);members=new_members
    following[next_states]=following.get(next_states,0)+weight
  current=following
