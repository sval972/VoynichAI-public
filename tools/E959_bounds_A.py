"""Prefix/count dynamic program. No subset enumeration or reference imports."""
from fractions import Fraction
from itertools import product

def validate(c):
 if type(c)is not dict or set(c)!={'scores','L','U','min_len','max_len'}:raise ValueError('case schema')
 x=c['scores']
 if type(x)is not list or not 1<=len(x)<=6 or any(type(v)is not int for v in x):raise ValueError('scores')
 n=len(x);L,U,a,b=[c[k]for k in ['L','U','min_len','max_len']]
 if any(type(v)is not int for v in [L,U,a,b])or not(0<=L<2**n and 0<=U<2**n and L&U==L and L>>(n-1)&1 and U>>(n-1)&1 and 1<=a<=b<=6):raise ValueError('bounds')
 return x,n,L,U,a,b

def solve(c):
 x,n,L,U,a,b=validate(c);dp={(0,0):(1,0,0,0,0)}
 for j in range(1,n+1):
  if not U>>(j-1)&1:continue
  for i in range(max(0,j-b),j-a+1):
   if any(L>>(t-1)&1 for t in range(i+1,j)):continue
   for k in range(1,j+1):
    if(i,k-1)not in dp:continue
    count,lo,hi,lm,hm=dp[i,k-1];bit=1<<(j-1);lo+=x[j-1];hi+=x[j-1];lm|=bit;hm|=bit
    if(j,k)not in dp:dp[j,k]=(count,lo,hi,lm,hm)
    else:
     q,l,h,ml,mh=dp[j,k];bestlo=min((lo,lm),(l,ml));besthi=min((-hi,hm),(-h,mh));dp[j,k]=(q+count,bestlo[0],-besthi[0],bestlo[1],besthi[1])
 rows=[];low=[];high=[];total=defined=undefined=0;T=sum(x)
 for k in range(1,n+1):
  if(n,k)not in dp:continue
  count,lo,hi,lm,hm=dp[n,k];rows.append(dict(k=k,count=count,min_sum=lo,max_sum=hi,min_mask=lm,max_mask=hm));total+=count
  if k==n:undefined+=count
  else:
   defined+=count;low.append((Fraction(n*lo-k*T,k*(n-k)),lm));high.append((Fraction(n*hi-k*T,k*(n-k)),hm))
 minimum=min(low)if low else None;maximum=min(high,key=lambda z:(-z[0],z[1]))if high else None
 status='INFEASIBLE'if not total else'UNDEFINED_ONLY'if not defined else'PARTIALLY_DEFINED'if undefined else'DEFINED';sign=None
 if status=='DEFINED':sign='POSITIVE'if minimum[0]>0 else'NEGATIVE'if maximum[0]<0 else'ZERO'if minimum[0]==maximum[0]==0 else'SIGN_NOT_IDENTIFIED'
 def bound(v):return None if v is None else dict(ratio=[v[0].numerator,v[0].denominator],mask=v[1])
 return dict(status=status,admissible_count=total,defined_count=defined,undefined_count=undefined,per_k=rows,minimum=bound(minimum),maximum=bound(maximum),robust_sign=sign)

def cases(spec):
 if type(spec)is not dict:raise ValueError('spec')
 for k in ['expected_questions','expected_reference_mask_visits']:
  if type(spec.get(k))is not int or spec[k]<0:raise ValueError('expected count')
 if spec.get('version')=='E959_FIXTURES_V1':
  if set(spec)!={'version','cases','expected_questions','expected_reference_mask_visits'}or type(spec['cases'])is not list or not 1<=len(spec['cases'])<=64:raise ValueError('fixtures')
  for c in spec['cases']:validate(c)
  yield from spec['cases'];return
 if set(spec)!={'version','max_n','policies','expected_questions','expected_reference_mask_visits'}or spec['version']!='E959_GRID_V1'or type(spec['max_n'])is not int or not 1<=spec['max_n']<=6 or spec['policies']!=[[1,6],[2,6],[1,2],[2,3]]or any(type(v)is not int for pair in spec['policies']for v in pair):raise ValueError('grid')
 for k in ['expected_questions','expected_reference_mask_visits']:
  if type(spec[k])is not int or spec[k]<0:raise ValueError('expected count')
 for n in range(1,spec['max_n']+1):
  for scores in product([0,1],repeat=n):
   for status in product([0,1,2],repeat=n-1):
    L=1<<(n-1);U=L
    for i,v in enumerate(status):
     if v:U|=1<<i
     if v==2:L|=1<<i
    for a,b in spec['policies']:yield dict(scores=list(scores),L=L,U=U,min_len=a,max_len=b)
