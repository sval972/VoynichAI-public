"""Verify attaining witnesses and ratio aggregation; no DP kernel imports."""
from fractions import Fraction

def require(v,label):
 if not v:raise ValueError(label)
def witness(c,K,k,S):
 n=len(c['scores']);require(type(K)is int and 0<=K<1<<n and K&c['L']==c['L']and K|c['U']==c['U'],'mask inclusion');ends=[i+1 for i in range(n)if K>>i&1];require(len(ends)==k and ends and ends[-1]==n,'role count/last');previous=0
 for end in ends:require(c['min_len']<=end-previous<=c['max_len'],'segment length');previous=end
 require(sum(c['scores'][e-1]for e in ends)==S,'attaining sum');return True
def check(c,r):
 require(type(r)is dict and set(r)=={'status','admissible_count','defined_count','undefined_count','per_k','minimum','maximum','robust_sign'},'result schema');n=len(c['scores']);T=sum(c['scores']);total=defined=undef=0;low=[];high=[];last=0
 for x in r['per_k']:
  require(type(x)is dict and set(x)=={'k','count','min_sum','max_sum','min_mask','max_mask'}and all(type(v)is int for v in x.values()),'k schema');k=x['k'];require(last<k<=n and x['count']>0 and x['min_sum']<=x['max_sum'],'k/count order');last=k;total+=x['count'];witness(c,x['min_mask'],k,x['min_sum']);witness(c,x['max_mask'],k,x['max_sum'])
  if k==n:undef+=x['count'];require(x['count']==1,'singleton uniqueness')
  else:defined+=x['count'];low.append((Fraction(n*x['min_sum']-k*T,k*(n-k)),x['min_mask']));high.append((Fraction(n*x['max_sum']-k*T,k*(n-k)),x['max_mask']))
 require(all(type(r[k])is int for k in ['admissible_count','defined_count','undefined_count'])and[r['admissible_count'],r['defined_count'],r['undefined_count']]==[total,defined,undef],'counts')
 minimum=min(low)if low else None;maximum=min(high,key=lambda z:(-z[0],z[1]))if high else None
 for name,v in [('minimum',minimum),('maximum',maximum)]:
  if v is None:require(r[name]is None,'null extrema')
  else:require(type(r[name])is dict and set(r[name])=={'ratio','mask'}and type(r[name]['ratio'])is list and all(type(z)is int for z in r[name]['ratio'])and type(r[name]['mask'])is int and r[name]==dict(ratio=[v[0].numerator,v[0].denominator],mask=v[1]),'exact bound and tie witness')
 state='INFEASIBLE'if total==0 else'UNDEFINED_ONLY'if defined==0 else'PARTIALLY_DEFINED'if undef else'DEFINED';sign=None
 if state=='DEFINED':sign='POSITIVE'if minimum[0]>0 else'NEGATIVE'if maximum[0]<0 else'ZERO'if minimum[0]==maximum[0]==0 else'SIGN_NOT_IDENTIFIED'
 require(r['status']==state and r['robust_sign']==sign,'status/sign');return True
