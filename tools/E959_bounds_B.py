"""Direct mask enumeration; no producer dynamic-program or validation imports."""
from fractions import Fraction

def valid(c):
 if type(c)!=dict or sorted(c)!=['L','U','max_len','min_len','scores']:raise ValueError('schema')
 if type(c['scores'])!=list or len(c['scores'])not in range(1,7):raise ValueError('size')
 for v in c['scores']:
  if type(v)!=int:raise ValueError('integer score')
 n=len(c['scores'])
 for name in ['L','U','min_len','max_len']:
  if type(c[name])!=int:raise ValueError('typed bounds')
 if not 1<=c['min_len']<=c['max_len']<=6:raise ValueError('length bounds')
 if not 0<=c['L']<1<<n or not 0<=c['U']<1<<n:raise ValueError('masks')
 for i in range(n):
  if(c['L']>>i)&1 and not(c['U']>>i)&1:raise ValueError('inclusion')
 if not(c['L']>>(n-1))&1 or not(c['U']>>(n-1))&1:raise ValueError('last')
 return n

def solve(c):
 n=valid(c);bins={};finite=[];count=0;undef=0
 for internal in range(1<<(n-1)):
  K=internal|(1<<(n-1))
  if K&c['L']!=c['L']or K|c['U']!=c['U']:continue
  ends=[i+1 for i in range(n)if K>>i&1];previous=0;ok=True
  for end in ends:
   if not c['min_len']<=end-previous<=c['max_len']:ok=False;break
   previous=end
  if not ok:continue
  k=len(ends);S=sum(c['scores'][i-1]for i in ends);count+=1;bins.setdefault(k,[]).append((S,K))
  other=[c['scores'][i]for i in range(n)if not K>>i&1]
  if not other:undef+=1
  else:finite.append((Fraction(S,k)-Fraction(sum(other),len(other)),K))
 rows=[]
 for k,values in sorted(bins.items()):
  lo,lm=min(values);hi,hm=min(values,key=lambda x:(-x[0],x[1]));rows.append(dict(k=k,count=len(values),min_sum=lo,max_sum=hi,min_mask=lm,max_mask=hm))
 low=min(finite)if finite else None;high=min(finite,key=lambda x:(-x[0],x[1]))if finite else None
 if count==0:state='INFEASIBLE'
 elif len(finite)==0:state='UNDEFINED_ONLY'
 elif undef:state='PARTIALLY_DEFINED'
 else:state='DEFINED'
 sign=None
 if state=='DEFINED':
  if low[0]>0:sign='POSITIVE'
  elif high[0]<0:sign='NEGATIVE'
  elif low[0]==high[0]==0:sign='ZERO'
  else:sign='SIGN_NOT_IDENTIFIED'
 def output(v):return None if v is None else{'ratio':[v[0].numerator,v[0].denominator],'mask':v[1]}
 return dict(status=state,admissible_count=count,defined_count=len(finite),undefined_count=undef,per_k=rows,minimum=output(low),maximum=output(high),robust_sign=sign)

def cases(s):
 if type(s)!=dict:raise ValueError('spec dict')
 for name in ['expected_questions','expected_reference_mask_visits']:
  if type(s.get(name))!=int or s[name]<0:raise ValueError('expected')
 if s.get('version')=='E959_FIXTURES_V1':
  if set(s)!={'version','cases','expected_questions','expected_reference_mask_visits'}or type(s['cases'])!=list or len(s['cases'])not in range(1,65):raise ValueError('fixtures')
  for x in s['cases']:valid(x)
  for x in s['cases']:yield dict(x)
  return
 if sorted(s)!=['expected_questions','expected_reference_mask_visits','max_n','policies','version']or s['version']!='E959_GRID_V1'or type(s['max_n'])!=int or s['max_n']not in range(1,7)or s['policies']!=[[1,6],[2,6],[1,2],[2,3]]or any(type(v)!=int for pair in s['policies']for v in pair):raise ValueError('grid')
 for name in ['expected_questions','expected_reference_mask_visits']:
  if type(s[name])!=int or s[name]<0:raise ValueError('expected')
 for n in range(1,s['max_n']+1):
  for xcode in range(1<<n):
   x=[(xcode>>(n-j-1))&1 for j in range(n)]
   for scode in range(3**(n-1)):
    L=U=1<<(n-1)
    for j in range(n-1):
     digit=(scode//(3**(n-j-2)))%3
     if digit in [1,2]:U+=1<<j
     if digit==2:L+=1<<j
    for lengths in [[1,6],[2,6],[1,2],[2,3]]:yield dict(scores=x[:],L=L,U=U,min_len=lengths[0],max_len=lengths[1])
