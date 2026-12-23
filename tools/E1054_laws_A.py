"""Direct adjacent outer products; exact rational population arithmetic."""
from fractions import Fraction as F
def row(k):
 if type(k)is not list or not 2<=len(k)<=6 or any(type(x)is not int or not 0<=x<=4 for x in k):raise ValueError('law vector')
 q=[F(0)for _ in range(4)];m=len(k)-1
 for a,b in zip(k,k[1:]):
  for j,v in enumerate([(4-a)*(4-b),(4-a)*b,a*(4-b),a*b]):q[j]+=F(v,16*m)
 r=[q[0]+q[1],q[2]+q[3]];c=[q[0]+q[2],q[1]+q[3]]
 delta=q[3]-r[1]*c[1];tv=sum(abs(q[2*x+y]-r[x]*c[y])for x in range(2)for y in range(2))/2
 pack=lambda a:[a.numerator,a.denominator]
 return dict(profile=k,joint=[pack(x)for x in q],rows=[pack(x)for x in r],columns=[pack(x)for x in c],delta=pack(delta),TV=pack(tv),independent=all(q[2*x+y]==r[x]*c[y]for x in range(2)for y in range(2)))
