"""Reduced integer arithmetic; no Fraction, Decimal or A imports."""
from math import gcd

def rat(n,d=1):
 assert type(n)is int and type(d)is int and d!=0
 if d<0:n,d=-n,-d
 g=gcd(abs(n),d);return [n//g,d//g]
def add(a,b):return rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1])
def sub(a,b):return rat(a[0]*b[1]-b[0]*a[1],a[1]*b[1])
def mul(a,b):return rat(a[0]*b[0],a[1]*b[1])
def div(a,b):return rat(a[0]*b[1],a[1]*b[0])
def lt(a,b):return a[0]*b[1]<b[0]*a[1]
def maximum(values):
 out=values[0]
 for v in values[1:]:
  if lt(out,v):out=v
 return out
def check(points):
 assert type(points)is list and 1<=len(points)<=3
 for p in points:
  assert type(p)is list and len(p)==2
  for v in p:assert type(v)is list and len(v)==2 and all(type(x)is int for x in v) and v[1]>0 and rat(*v)==v
def norm(p):
 bounds=[]
 for j in range(2):
  lo=hi=p[0][j]
  for row in p:
   if lt(row[j],lo):lo=row[j]
   if lt(hi,row[j]):hi=row[j]
  bounds.append((lo,hi))
 spans=[sub(hi,lo) for lo,hi in bounds];d=maximum(spans)
 if d==[0,1]:return dict(status='UNSUPPORTED_POINT_CLOUD',spans=spans,extent=d,normalized=None)
 mids=[div(add(lo,hi),[2,1]) for lo,hi in bounds];out=[]
 for row in p:out.append([add([1,2],div(sub(row[0],mids[0]),d)),sub([1,2],div(sub(row[1],mids[1]),d))])
 return dict(status='SUPPORTED',spans=spans,extent=d,normalized=out)
def normalize(points):check(points);return norm(points)
def calculate(points):
 check(points);base=norm(points);supported=base['normalized'] is not None;transforms=[]
 for shift in [(0,0),(7,-3)]:
  for scale in [[1,1],[2,1],[1,3]]:
   t=[]
   for row in points:t.append([add(mul(row[j],scale),[shift[j],1]) for j in range(2)])
   z=norm(t);transforms.append(dict(shift=list(shift),scale=scale,source=t,mapped=z,pass_invariance=z['normalized']==base['normalized'] and z['status']==base['status']))
 reflected=norm([[[-row[0][0],row[0][1]],row[1]] for row in points]);swapped=norm([[row[1],row[0]] for row in points]);reverse=norm(list(reversed(points)))
 if not supported:
  checks=dict(invariance=all(t['pass_invariance'] for t in transforms),reflection=reflected['normalized'] is None,swap=swapped['normalized'] is None,order=reverse['normalized'] is None,bounds=True,collapsed_center=True,stability=None)
  return dict(source=points,mapped=base,transforms=transforms,reflected=reflected,swapped=swapped,reversed=reverse,perturbation=None,checks=checks)
 u=base['normalized'];want_r=[[sub([1,1],row[0]),row[1]] for row in u];want_s=[[sub([1,1],row[1]),sub([1,1],row[0])] for row in u]
 q=[[v[:] for v in row] for row in points];q[0]=[add(q[0][0],[1,7]),sub(q[0][1],[1,11])];qmap=norm(q);assert qmap['normalized'] is not None
 diffs=[]
 for i in range(len(points)):
  for j in range(2):
   a=sub(u[i][j],qmap['normalized'][i][j]);diffs.append([abs(a[0]),a[1]])
 difference=maximum(diffs);d=base['extent'];e=qmap['extent'];bound=div([3,7],d if lt(d,e) else e)
 checks=dict(invariance=all(t['pass_invariance'] for t in transforms),reflection=reflected['normalized']==want_r,swap=swapped['normalized']==want_s,order=reverse['normalized']==list(reversed(base['normalized'])),bounds=all(not lt(v,[0,1]) and not lt([1,1],v) for row in u for v in row),collapsed_center=all(all(row[j]==[1,2] for row in u) for j in range(2) if base['spans'][j]==[0,1]),stability=not lt(bound,difference))
 return dict(source=points,mapped=base,transforms=transforms,reflected=reflected,swapped=swapped,reversed=reverse,perturbation=dict(source=q,mapped=qmap,delta=[1,7],difference=difference,bound=bound),checks=checks)
