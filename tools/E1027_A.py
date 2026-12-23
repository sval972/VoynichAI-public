from fractions import Fraction as F

def pair(v):return [v.numerator,v.denominator]
def decode(points):
 assert type(points)is list and 1<=len(points)<=3
 out=[]
 for p in points:
  assert type(p)is list and len(p)==2;row=[]
  for v in p:
   assert type(v)is list and len(v)==2 and all(type(x)is int for x in v) and v[1]>0
   x=F(*v);assert pair(x)==v;row.append(x)
  out.append(row)
 return out
def encode(p):return [[pair(v) for v in row] for row in p]
def norm(p):
 lo=[min(row[j] for row in p) for j in range(2)];hi=[max(row[j] for row in p) for j in range(2)]
 spans=[hi[j]-lo[j] for j in range(2)];d=max(spans)
 if d==0:return dict(status='UNSUPPORTED_POINT_CLOUD',spans=[pair(v) for v in spans],extent=pair(d),normalized=None)
 mid=[(lo[j]+hi[j])/2 for j in range(2)];out=[[F(1,2)+(row[0]-mid[0])/d,F(1,2)-(row[1]-mid[1])/d] for row in p]
 return dict(status='SUPPORTED',spans=[pair(v) for v in spans],extent=pair(d),normalized=encode(out))
def normalize(points):return norm(decode(points))
def calculate(points):
 p=decode(points);base=norm(p);supported=base['normalized'] is not None;transforms=[]
 for shift in [(0,0),(7,-3)]:
  for scale in [F(1),F(2),F(1,3)]:
   t=[[scale*v+shift[j] for j,v in enumerate(row)] for row in p];z=norm(t)
   transforms.append(dict(shift=list(shift),scale=pair(scale),source=encode(t),mapped=z,pass_invariance=z['normalized']==base['normalized'] and z['status']==base['status']))
 reflected=norm([[-row[0],row[1]] for row in p]);swapped=norm([[row[1],row[0]] for row in p]);reverse=norm(list(reversed(p)))
 if not supported:
  checks=dict(invariance=all(t['pass_invariance'] for t in transforms),reflection=reflected['normalized'] is None,swap=swapped['normalized'] is None,order=reverse['normalized'] is None,bounds=True,collapsed_center=True,stability=None)
  return dict(source=points,mapped=base,transforms=transforms,reflected=reflected,swapped=swapped,reversed=reverse,perturbation=None,checks=checks)
 u=[[F(*v) for v in row] for row in base['normalized']]
 want_r=encode([[1-row[0],row[1]] for row in u]);want_s=encode([[1-row[1],1-row[0]] for row in u])
 q=[row[:] for row in p];q[0]=[q[0][0]+F(1,7),q[0][1]-F(1,11)];qmap=norm(q);assert qmap['normalized'] is not None
 d=F(*base['extent']);e=F(*qmap['extent']);difference=max(abs(u[i][j]-F(*qmap['normalized'][i][j])) for i in range(len(p)) for j in range(2));bound=3*F(1,7)/min(d,e)
 checks=dict(invariance=all(t['pass_invariance'] for t in transforms),reflection=reflected['normalized']==want_r,swap=swapped['normalized']==want_s,order=reverse['normalized']==list(reversed(base['normalized'])),bounds=all(0<=v<=1 for row in u for v in row),collapsed_center=all(all(row[j]==F(1,2) for row in u) for j in range(2) if base['spans'][j]==[0,1]),stability=difference<=bound)
 return dict(source=points,mapped=base,transforms=transforms,reflected=reflected,swapped=swapped,reversed=reverse,perturbation=dict(source=encode(q),mapped=qmap,delta=[1,7],difference=pair(difference),bound=pair(bound)),checks=checks)
