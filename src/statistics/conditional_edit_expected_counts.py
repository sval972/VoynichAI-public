"""Exact posterior path counts for a conditional, early-stopping edit law.

This learns an operational string model, not physical strokes or plaintext.
One MAP-EM step uses fixed positive pseudo-counts, not unregularized ML.
"""
from fractions import Fraction as F

INTERIOR=('COPY','DELETE','SUBSTITUTE','INSERT','STOP')
END=('INSERT','STOP')
class ExpectedCountLimit(RuntimeError):pass

def exact(x):
 if isinstance(x,bool) or not isinstance(x,(int,F)):raise ValueError('exact rational parameter required')
 return F(x)

class ConditionalEditParameters:
 def __init__(self,rows,alphabet='ab'):
  if not isinstance(alphabet,str) or not alphabet or len(set(alphabet))!=len(alphabet) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in alphabet):raise ValueError('distinct lowercase alphabet')
  self.alphabet=''.join(sorted(alphabet));self.labels={'INTERIOR':INTERIOR,'END':END,'INSERT':tuple(self.alphabet),'SUBSTITUTE':tuple(self.alphabet)}
  if not isinstance(rows,dict) or set(rows)!=set(self.labels):raise ValueError('four parameter rows required')
  self.rows={}
  for name,labels in self.labels.items():
   if not isinstance(rows[name],dict) or set(rows[name])!=set(labels):raise ValueError('complete parameter row')
   row={label:exact(rows[name][label]) for label in labels}
   if any(v<=0 for v in row.values()) or sum(row.values(),F())!=1:raise ValueError('positive normalized row')
   self.rows[name]=row
 def counts(self):return {r:{k:F() for k in labels} for r,labels in self.labels.items()}
 def validate_pair(self,previous,target,max_cells):
  if isinstance(max_cells,bool) or not isinstance(max_cells,int) or max_cells<1:raise ValueError('positive cell cap')
  for word in (previous,target):
   if not isinstance(word,str) or len(word)>4096 or any(c not in self.alphabet for c in word):raise ValueError('bounded supported string')
  if (len(previous)+1)*(len(target)+1)>max_cells:raise ExpectedCountLimit('conditional edit grid cap')
 def edges(self,previous,target,i,j):
  n=len(previous);m=len(target);row='END' if i==n else 'INTERIOR';action=self.rows[row];out=[]
  if j==m:out.append((None,None,action['STOP'],((row,'STOP'),)))
  if i<n:out.append((i+1,j,action['DELETE'],((row,'DELETE'),)))
  if j<m:
   c=target[j];out.append((i,j+1,action['INSERT']*self.rows['INSERT'][c],((row,'INSERT'),('INSERT',c))))
   if i<n:
    out.append((i+1,j+1,action['SUBSTITUTE']*self.rows['SUBSTITUTE'][c],((row,'SUBSTITUTE'),('SUBSTITUTE',c))))
    if previous[i]==c:out.append((i+1,j+1,action['COPY'],((row,'COPY'),)))
  return tuple(out)
 def posterior(self,previous,target,max_cells=100000):
  self.validate_pair(previous,target,max_cells);n=len(previous);m=len(target)
  forward=[[F() for j in range(m+1)] for i in range(n+1)];forward[0][0]=F(1);z=F()
  for i in range(n+1):
   for j in range(m+1):
    for ni,nj,p,events in self.edges(previous,target,i,j):
     if ni is None:z+=forward[i][j]*p
     else:forward[ni][nj]+=forward[i][j]*p
  backward=[[F() for j in range(m+1)] for i in range(n+1)]
  for i in range(n,-1,-1):
   for j in range(m,-1,-1):
    backward[i][j]=sum((p if ni is None else p*backward[ni][nj] for ni,nj,p,events in self.edges(previous,target,i,j)),F())
  if z<=0 or z!=backward[0][0]:raise ArithmeticError('conditional partition mismatch')
  counts=self.counts();consumed=F();stop_positions={i:F() for i in range(n+1)}
  for i in range(n+1):
   for j in range(m+1):
    for ni,nj,p,events in self.edges(previous,target,i,j):
     q=forward[i][j]*p*(F(1) if ni is None else backward[ni][nj])/z
     for row,label in events:counts[row][label]+=q
     if ni is None:stop_positions[i]+=q;consumed+=i*q
  return dict(probability=z,counts=counts,expected_consumed_input=consumed,stop_positions=stop_positions,grid_cells=(n+1)*(m+1))
 def probability(self,previous,target,max_cells=100000):return self.posterior(previous,target,max_cells)['probability']
 def stop_lower_bound(self):return min(self.rows['INTERIOR']['STOP'],self.rows['END']['STOP'])
 def mixture_records(self,records,weight,background_values):
  records=tuple(records);weight=exact(weight)
  if not records or any(not isinstance(r,(tuple,list)) or len(r)!=2 for r in records):raise ValueError('nonempty paired records')
  if not 0<=weight<=1:raise ValueError('mixture weight in [0,1]')
  if background_values is None:
   if weight!=1:raise ValueError('fixed background probabilities required')
   background_values=[F()]*len(records)
  background_values=tuple(exact(v) for v in background_values)
  if len(background_values)!=len(records) or any(v<0 or v>1 for v in background_values):raise ValueError('one valid background probability per record')
  return records,weight,background_values
 def map_step(self,records,weight=F(1),background_values=None,max_cells=100000):
  records,weight,background_values=self.mixture_records(records,weight,background_values)
  counts=self.counts();details=[]
  for (previous,target),background in zip(records,background_values):
   post=self.posterior(previous,target,max_cells);p=weight*post['probability']+(1-weight)*background
   if p<=0:raise ValueError('positive observed mixture support required')
   responsibility=weight*post['probability']/p
   for row,labels in self.labels.items():
    for label in labels:counts[row][label]+=responsibility*post['counts'][row][label]
   details.append(dict(previous=previous,target=target,edit_probability=post['probability'],background_probability=background,mixture_probability=p,edit_responsibility=responsibility))
  rows={}
  for row,labels in self.labels.items():
   alpha=F(1,2) if row in ('INTERIOR','END') else F(1,10);den=sum(counts[row].values(),F())+alpha*len(labels);rows[row]={k:(counts[row][k]+alpha)/den for k in labels}
  return ConditionalEditParameters(rows,self.alphabet),dict(expected_counts=counts,records=details,weight=weight,action_pseudocount=F(1,2),emission_pseudocount=F(1,10),objective='conditional_MAP_Dirichlet_shape_1_plus_pseudocount',iterations=1)
 def objective_power(self,records,weight=F(1),background_values=None,max_cells=100000):
  records,weight,background_values=self.mixture_records(records,weight,background_values);value=F(1)
  for (previous,target),background in zip(records,background_values):
   p=weight*self.probability(previous,target,max_cells)+(1-weight)*background
   if p<=0:raise ValueError('positive observed mixture support required')
   value*=p**10
  for row,values in self.rows.items():
   power=5 if row in ('INTERIOR','END') else 1
   for p in values.values():value*=p**power
  return value
