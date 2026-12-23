"""General-alphabet exact recursive path oracle; E342 lineage.

No production imports, no pooled/natural inputs; STOP may ignore input tail.
"""
from fractions import Fraction as F
from collections import Counter
def enumerate_posterior(rows,previous,target,cap=100000):
 total=F();weighted={r:{k:F() for k in labels} for r,labels in rows.items()};positions={i:F() for i in range(len(previous)+1)};paths=0
 def visit(i,j,mass,events):
  nonlocal total,paths
  r='END' if i==len(previous) else 'INTERIOR'
  if j==len(target):
   paths+=1
   if paths>cap:raise RuntimeError('independent enumerated path cap')
   q=mass*rows[r]['STOP'];total+=q;positions[i]+=q
   c=Counter(events+[(r,'STOP')])
   for (row,k),n in c.items():weighted[row][k]+=q*n
  if i<len(previous):visit(i+1,j,mass*rows[r]['DELETE'],events+[(r,'DELETE')])
  if j<len(target):
   char=target[j]
   visit(i,j+1,mass*rows[r]['INSERT']*rows['INSERT'][char],events+[(r,'INSERT'),('INSERT',char)])
   if i<len(previous):
    visit(i+1,j+1,mass*rows[r]['SUBSTITUTE']*rows['SUBSTITUTE'][char],events+[(r,'SUBSTITUTE'),('SUBSTITUTE',char)])
    if previous[i]==char:visit(i+1,j+1,mass*rows[r]['COPY'],events+[(r,'COPY')])
 visit(0,0,F(1),[])
 counts={r:{k:q/total for k,q in values.items()} for r,values in weighted.items()};positions={i:q/total for i,q in positions.items()}
 return dict(probability=total,counts=counts,stop_positions=positions,expected_consumed_input=sum((i*q for i,q in positions.items()),F()),enumerated_paths=paths)
