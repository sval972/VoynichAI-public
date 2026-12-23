"""Exact ideal-uniform finite respacing/space-loss accounting; no semantic inference."""
from fractions import Fraction as F
from math import comb
def rational(p):
 if isinstance(p,bool) or not isinstance(p,(int,F)) or not 0<=p<=1:raise ValueError('exact probability in[0,1]')
 return F(p)
def length(n):
 if type(n)is not int or not 0<=n<=512:raise ValueError('integer length0..512')
 return n
def ordinary_distribution(n,q):
 length(n);q=rational(q);b=1-q;rows=[{0:F(1)}]
 if n:rows.append({1:F(1)})
 for i in range(2,n+1):
  row={}
  for t,p in rows[i-1].items():row[t+1]=row.get(t+1,F(0))+q*p
  for t,p in rows[i-2].items():row[t+1]=row.get(t+1,F(0))+b*p
  rows.append({t:p for t,p in row.items() if p})
 assert sum(rows[n].values())==1
 return rows[n]
def visible_distribution(n,q,r):
 length(n);q=rational(q);r=rational(r);out={}
 for t,p in ordinary_distribution(n,q).items():
  if not t:out[0]=p;continue
  for m in range(1,t+1):
   prob=p*comb(t-1,m-1)*(1-r)**(m-1)*r**(t-m)
   if prob:out[m]=out.get(m,F(0))+prob
 assert sum(out.values())==1
 return dict(sorted(out.items()))
def moment_accounting(n,q,r):
 length(n);q=rational(q);r=rational(r);b=1-q
 mu=[F(0),F(1)];second=[F(0),F(1)]
 for i in range(2,n+1):
  previous=q*mu[i-1]+b*mu[i-2];mu.append(1+previous);second.append(1+2*previous+q*second[i-1]+b*second[i-2])
 mt=mu[n];vt=second[n]-mt*mt
 mm=F(0) if n==0 else (1-r)*mt+r
 vm=F(0) if n==0 else (1-r)*r*(mt-1)+(1-r)**2*vt
 return dict(ordinary_mean=mt,ordinary_variance=vt,visible_mean=mm,visible_variance=vm)
def single_visible_probability(n,q,r):
 length(n);q=rational(q);r=rational(r);b=1-q
 if n==0:return F(0)
 if r==0:return F(1) if n==1 else b if n==2 else F(0)
 a=F(1);c=r
 for _ in range(2,n+1):a,c=c,r*(q*c+b*a)
 return c/r
