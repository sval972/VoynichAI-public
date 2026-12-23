"""Independent direct inclusion; does not read the ownership certificate."""
from fractions import Fraction as F
from tools.E1042_geometry_B import segments,on

def covers(edge,other):
 a,b=edge
 if a==b:return any(on(a,c,d)for c,d in other)
 v=[b[k]-a[k]for k in(0,1)];axis=0 if v[0]else 1;intervals=[]
 for c,d in other:
  tc=F(c[axis]-a[axis],v[axis]);td=F(d[axis]-a[axis],v[axis])
  if all(a[k]+tc*v[k]==c[k]and a[k]+td*v[k]==d[k]for k in(0,1)):
   lo=max(F(0),min(tc,td));hi=min(F(1),max(tc,td))
   if lo<=hi:intervals.append((lo,hi))
 position=F(0)
 for lo,hi in sorted(intervals):
  if lo>position:return False
  position=max(position,hi)
  if position==1:return True
 return False

def equal(left,right):return all(covers(e,right)for e in left)and all(covers(e,left)for e in right)

def verify(groups,c):
 from tools.E1042_construct import structural
 i,j,walk=structural(groups,c);source=segments([groups[i],groups[j]]);merged=segments([[tuple(q)for q in walk]])[0]
 assert equal(source[0]+source[1],merged);return True
