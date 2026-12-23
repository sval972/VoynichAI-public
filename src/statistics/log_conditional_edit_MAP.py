"""Binary64 log-domain conditional edit MAP, with explicit numerical guards."""
from math import log,log1p,exp,isfinite
from fractions import Fraction

INTERIOR=('COPY','DELETE','SUBSTITUTE','INSERT','STOP');END=('INSERT','STOP');NEG=-float('inf')
class NumericalFitError(RuntimeError):pass
class NumericalEditLimit(RuntimeError):pass
def logadd(a,b):
 if a==NEG:return b
 if b==NEG:return a
 if a<b:a,b=b,a
 return a+log1p(exp(b-a))
def objective_change(before,after):
 if not isfinite(before) or not isfinite(after):raise NumericalFitError('nonfinite MAP objective')
 delta=after-before;tol=1e-10*max(1,abs(before))
 if delta < -tol:raise NumericalFitError('MAP objective decreases beyond fixed numerical tolerance')
 return dict(change=delta,tolerance=tol,tolerated_negative_change=delta<0)
class LogConditionalEditModel:
 def __init__(self,rows,alphabet='ab'):
  if not isinstance(alphabet,str) or not alphabet or len(set(alphabet))!=len(alphabet) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in alphabet):raise ValueError('distinct lowercase alphabet')
  self.alphabet=''.join(sorted(alphabet));self.labels={'INTERIOR':INTERIOR,'END':END,'INSERT':tuple(self.alphabet),'SUBSTITUTE':tuple(self.alphabet)}
  if not isinstance(rows,dict) or set(rows)!=set(self.labels):raise ValueError('four parameter rows required')
  self.rows={};self.logs={}
  for r,labels in self.labels.items():
   if not isinstance(rows[r],dict) or set(rows[r])!=set(labels):raise ValueError('complete row required')
   if any(isinstance(rows[r][k],bool) or not isinstance(rows[r][k],(int,float,Fraction)) for k in labels):raise ValueError('real numerical parameter')
   row={k:float(rows[r][k]) for k in labels}
   if any(not isfinite(q) or q<=0 or q>1 for q in row.values()) or abs(sum(row.values())-1)>1e-12:raise ValueError('positive normalized numerical row')
   self.rows[r]=row;self.logs[r]={k:log(q) for k,q in row.items()}
 def zero_counts(self):return {r:{k:0.0 for k in keys} for r,keys in self.labels.items()}
 def pair(self,x,y,max_cells):
  if isinstance(max_cells,bool) or not isinstance(max_cells,int) or not 1<=max_cells<=100000:raise ValueError('cell cap in [1,100000]')
  if any(not isinstance(v,str) or len(v)>4096 or any(c not in self.alphabet for c in v) for v in (x,y)):raise ValueError('bounded supported strings')
  if (len(x)+1)*(len(y)+1)>max_cells:raise NumericalEditLimit('log conditional edit grid cap')
 def edges(self,x,y,i,j):
  n=len(x);m=len(y);r='END' if i==n else 'INTERIOR';a=self.logs[r];out=[]
  if j==m:out.append((None,None,a['STOP'],((r,'STOP'),)))
  if i<n:out.append((i+1,j,a['DELETE'],((r,'DELETE'),)))
  if j<m:
   c=y[j];out.append((i,j+1,a['INSERT']+self.logs['INSERT'][c],((r,'INSERT'),('INSERT',c))))
   if i<n:
    out.append((i+1,j+1,a['SUBSTITUTE']+self.logs['SUBSTITUTE'][c],((r,'SUBSTITUTE'),('SUBSTITUTE',c))))
    if x[i]==c:out.append((i+1,j+1,a['COPY'],((r,'COPY'),)))
  return out
 def forward(self,x,y,max_cells):
  self.pair(x,y,max_cells);n=len(x);m=len(y);f=[[NEG]*(m+1) for i in range(n+1)];f[0][0]=0.0;z=NEG
  for i in range(n+1):
   for j in range(m+1):
    for ni,nj,p,events in self.edges(x,y,i,j):
     if ni is None:z=logadd(z,f[i][j]+p)
     else:f[ni][nj]=logadd(f[ni][nj],f[i][j]+p)
  if not isfinite(z):raise NumericalFitError('nonfinite log conditional probability')
  return f,z
 def log_probability(self,x,y,max_cells=100000):return self.forward(x,y,max_cells)[1]
 def posterior(self,x,y,max_cells=100000):
  f,z=self.forward(x,y,max_cells);n=len(x);m=len(y);b=[[NEG]*(m+1) for i in range(n+1)]
  for i in range(n,-1,-1):
   for j in range(m,-1,-1):
    for ni,nj,p,events in self.edges(x,y,i,j):b[i][j]=logadd(b[i][j],p if ni is None else p+b[ni][nj])
  if abs(z-b[0][0])>5e-9*max(1,abs(z)):raise NumericalFitError('log forward/backward mismatch')
  counts=self.zero_counts();positions={i:0.0 for i in range(n+1)};underflow=0
  for i in range(n+1):
   for j in range(m+1):
    for ni,nj,p,events in self.edges(x,y,i,j):
     value=f[i][j]+p+(0.0 if ni is None else b[ni][nj])-z
     q=0.0 if value==NEG else exp(value)
     if value!=NEG and q==0:underflow+=1
     if not isfinite(q) or q<0:raise NumericalFitError('nonfinite posterior event mass')
     for row,k in events:counts[row][k]+=q
     if ni is None:positions[i]+=q
  consumed=sum(i*q for i,q in positions.items());tol=5e-9*(1+n+m);c=counts
  if abs(sum(positions.values())-1)>tol or abs(c['INTERIOR']['STOP']+c['END']['STOP']-1)>tol or abs(c['INTERIOR']['COPY']+c['INTERIOR']['SUBSTITUTE']+c['INTERIOR']['INSERT']+c['END']['INSERT']-m)>tol or abs(c['INTERIOR']['COPY']+c['INTERIOR']['DELETE']+c['INTERIOR']['SUBSTITUTE']-consumed)>tol or consumed>n+tol:raise NumericalFitError('posterior conservation beyond tolerance')
  return dict(log_probability=z,counts=counts,stop_positions=positions,expected_consumed_input=consumed,underflowed_posterior_edge_contributions=underflow,grid_cells=(n+1)*(m+1))
 def checked_records(self,records,weight,background_logs,max_cells):
  records=tuple(records)
  if not records or len(records)>10000 or any(not isinstance(r,(list,tuple)) or len(r)!=2 for r in records):raise ValueError('1..10000 paired records')
  if isinstance(weight,bool) or not isinstance(weight,(int,float,Fraction)):raise ValueError('real mixture weight')
  weight=float(weight)
  if not isfinite(weight) or not 0<=weight<=1:raise ValueError('mixture weight [0,1]')
  if background_logs is None:
   if weight!=1:raise ValueError('fixed background logs required')
   background_logs=[NEG]*len(records)
  if len(background_logs)!=len(records):raise ValueError('background log count')
  if any(isinstance(v,bool) or not isinstance(v,(int,float)) or v>0 or (not isfinite(v) and v!=NEG) for v in background_logs):raise ValueError('nonpositive valid background log')
  for x,y in records:self.pair(x,y,max_cells)
  return records,weight,tuple(float(v) for v in background_logs)
 def mixture_log(self,edit_log,background_log,weight):return logadd(NEG if weight==0 else log(weight)+edit_log,NEG if weight==1 else log1p(-weight)+background_log)
 def step(self,records,weight=1.0,background_logs=None,max_cells=100000):
  records,weight,background_logs=self.checked_records(records,weight,background_logs,max_cells);counts=self.zero_counts();details=[];underflow=0
  for (x,y),bg in zip(records,background_logs):
   p=self.posterior(x,y,max_cells);lp=self.mixture_log(p['log_probability'],bg,weight)
   if not isfinite(lp):raise NumericalFitError('zero or nonfinite observed mixture support')
   rho=0.0 if weight==0 else exp(log(weight)+p['log_probability']-lp)
   if not isfinite(rho) or rho>1+5e-10:raise NumericalFitError('invalid component responsibility')
   for r,values in counts.items():
    for k in values:values[k]+=rho*p['counts'][r][k]
   details.append(dict(previous=x,target=y,edit_log_probability=p['log_probability'],background_log_probability=bg,mixture_log_probability=lp,edit_responsibility=rho));underflow+=p['underflowed_posterior_edge_contributions']
  rows={}
  for r,values in counts.items():
   alpha=.5 if r in ('INTERIOR','END') else .1;den=sum(values.values())+alpha*len(values);rows[r]={k:(q+alpha)/den for k,q in values.items()}
  return LogConditionalEditModel(rows,self.alphabet),dict(expected_counts=counts,records=details,underflowed_posterior_edge_contributions=underflow)
 def objective(self,records,weight=1.0,background_logs=None,max_cells=100000):
  records,weight,background_logs=self.checked_records(records,weight,background_logs,max_cells)
  value=sum(self.mixture_log(self.log_probability(x,y,max_cells),bg,weight) for (x,y),bg in zip(records,background_logs))
  value+=sum((.5 if r in ('INTERIOR','END') else .1)*sum(v.values()) for r,v in self.logs.items())
  if not isfinite(value):raise NumericalFitError('nonfinite MAP objective')
  return value
 def fit(self,records,iterations=16,weight=1.0,background_logs=None,max_cells=100000):
  if isinstance(iterations,bool) or not isinstance(iterations,int) or not 1<=iterations<=64:raise ValueError('fixed iteration budget [1,64]')
  records,weight,background_logs=self.checked_records(records,weight,background_logs,max_cells);model=self;history=[];before=model.objective(records,weight,background_logs,max_cells)
  for i in range(iterations):
   new,detail=model.step(records,weight,background_logs,max_cells);after=new.objective(records,weight,background_logs,max_cells);change=objective_change(before,after)
   history.append(dict(iteration=i+1,rows=new.rows,objective_before=before,objective_after=after,**change,underflowed_posterior_edge_contributions=detail['underflowed_posterior_edge_contributions']));model=new;before=after
  return model,history
