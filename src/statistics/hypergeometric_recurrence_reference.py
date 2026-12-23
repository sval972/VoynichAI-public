"""Independent exact-rational consecutive hypergeometric mass reference."""
import math
from fractions import Fraction

def recurrence_weights(N,K,n):
 if any(type(v) is not int for v in (N,K,n)) or not 0<=K<=N<=100000 or not 0<=n<=N:raise ValueError('Bounded integer counts required')
 lo=max(0,n-N+K);hi=min(K,n);current=Fraction(math.comb(K,lo)*math.comb(N-K,n-lo),math.comb(N,n));result=[]
 for m in range(lo,hi+1):
  result.append((m,current))
  if m<hi:current*=Fraction((K-m)*(n-m),(m+1)*(N-K-n+m+1))
 assert sum((p for m,p in result),Fraction(0))==1
 assert sum((m*p for m,p in result),Fraction(0))==(Fraction(n*K,N) if N else 0)
 return result
