"""Full sequence enumeration; integer probability weights and gcd reduction."""
from itertools import product
from math import gcd
def rat(a,b):
 g=gcd(a,b);return[a//g,b//g]
def row(k):
 if type(k)!=list or len(k)<2 or len(k)>6:raise ValueError('law vector')
 for x in k:
  if x.__class__ is not int or x<0 or x>4:raise ValueError('law numerator')
 n=len(k);counts=[0,0,0,0];rt=[0,0];ct=[0,0];mass=0
 for bits in product((0,1),repeat=n):
  w=1
  for i in range(n):w*=k[i]if bits[i]else 4-k[i]
  mass+=w
  for i in range(n-1):
   x,y=bits[i:i+2];counts[2*x+y]+=w;rt[x]+=w;ct[y]+=w
 assert mass==4**n
 D=(n-1)*mass;delta=counts[0]*counts[3]-counts[1]*counts[2]
 errors=[counts[2*x+y]*D-rt[x]*ct[y]for x,y in product((0,1),repeat=2)]
 return dict(profile=k,joint=[rat(x,D)for x in counts],rows=[rat(x,D)for x in rt],columns=[rat(x,D)for x in ct],delta=rat(delta,D*D),TV=rat(sum(abs(x)for x in errors),2*D*D),independent=all(x==0 for x in errors))
