"""Separate recursive path oracle; no production edit or backoff imports."""
from fractions import Fraction as F
from collections import Counter
from math import comb
LABELS={'INTERIOR':('COPY','DELETE','SUBSTITUTE','INSERT','STOP'),'END':('INSERT','STOP'),'INSERT':('a','b'),'SUBSTITUTE':('a','b')}
def enumerate_posterior(rows,previous,target,cap=100000):
 total=F();weighted={r:{k:F() for k in labels} for r,labels in LABELS.items()};positions={i:F() for i in range(len(previous)+1)};paths=0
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
def bg(previous,target):
 if not target:return F(1,2)
 if previous:
  first=F(2,5) if target[0]==previous[-1] else F(1,10)
 else:first=F(3,10) if target[0]=='a' else F(1,5)
 return first*F(1,2)*F(3,10)**target[1:].count('a')*F(1,5)**target[1:].count('b')
def map_reference(rows,records,weight):
 counts={r:{k:F() for k in labels} for r,labels in LABELS.items()};details=[];paths=0
 for x,y in records:
  result=enumerate_posterior(rows,x,y);paths+=result['enumerated_paths'];ep=result['probability'];b=bg(x,y);p=weight*ep+(1-weight)*b;rho=weight*ep/p
  for r,values in counts.items():
   for k in values:values[k]+=rho*result['counts'][r][k]
  details.append(dict(previous=x,target=y,edit_probability=ep,background_probability=b,mixture_probability=p,edit_responsibility=rho))
 new={}
 for r,values in counts.items():
  alpha=F(1,2) if r in ('INTERIOR','END') else F(1,10);den=sum(values.values(),F())+len(values)*alpha;new[r]={k:(q+alpha)/den for k,q in values.items()}
 return dict(rows=new,counts=counts,details=details,enumerated_paths=paths)
def objective(rows,records,weight):
 result=F(1)
 for x,y in records:result*=(weight*enumerate_posterior(rows,x,y)['probability']+(1-weight)*bg(x,y))**10
 for r,values in rows.items():
  for q in values.values():result*=q**(5 if r in ('INTERIOR','END') else 1)
 return result
def simplex_derivative(rows,previous,target,row):
 # Exact polynomial interpolation, distinct from forward/backward differentiation.
 degree=len(previous)+len(target)+1;left,right=LABELS[row][:2];delta=min(rows[row][left],rows[row][right])/ (2*degree);values=[]
 for k in range(degree+1):
  shifted={r:dict(v) for r,v in rows.items()};shifted[row][left]+=k*delta;shifted[row][right]-=k*delta
  values.append(enumerate_posterior(shifted,previous,target)['probability'])
 derivative=-sum((F(1,k) for k in range(1,degree+1)),F())*values[0]
 for k in range(1,degree+1):derivative+=(-1)**(k+1)*F(comb(degree,k),k)*values[k]
 return derivative/delta,left,right,degree+1
