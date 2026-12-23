from fractions import Fraction as F
from math import isfinite
def dec(v):
 if isinstance(v,list) and len(v)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in v):return F(*v)
 if isinstance(v,list):return [dec(x) for x in v]
 if isinstance(v,dict):return {k:dec(x) for k,x in v.items()}
 return v
class Comparator:
 def __init__(self):self.n=0;self.maximum=0.0
 def close(self,a,b,atol=5e-11,rtol=5e-10):
  a=float(a);b=float(b);assert isfinite(a) and isfinite(b);e=abs(a-b);assert e<=max(atol,rtol*max(abs(a),abs(b))),(a,b,e);self.n+=1;self.maximum=max(self.maximum,e)
 def tree(self,a,b):
  assert set(a)==set(b)
  for k,v in a.items():
   if isinstance(v,dict):self.tree(v,b[k])
   else:self.close(v,b[k])
