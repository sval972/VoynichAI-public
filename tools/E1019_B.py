from math import gcd
def ratio(n,d):
 assert type(n)is int and type(d)is int and d!=0
 if d<0:n,d=-n,-d
 g=gcd(abs(n),d);return [n//g,d//g]
def less(a,b):return a[0]*b[1]<b[0]*a[1]
def subtract(a,b):return ratio(a[0]*b[1]-b[0]*a[1],a[1]*b[1])
def multiply(a,b):return ratio(a[0]*b[0],a[1]*b[1])
def divide(a,b):return ratio(a[0]*b[1],a[1]*b[0])
def calculate(epsilon,q):
 assert epsilon==ratio(*epsilon) and q==ratio(*q) and less([0,1],epsilon) and not less(q,[0,1]) and not less([1,1],q)
 points=[[[0,1],[0,1]],[multiply(q,epsilon),[1,1]],[epsilon,[2,1]]];bounds=[]
 for axis in range(2):
  lo=hi=points[0][axis]
  for p in points:
   if less(p[axis],lo):lo=p[axis]
   if less(hi,p[axis]):hi=p[axis]
  bounds.append([lo,subtract(hi,lo)]);assert less([0,1],bounds[-1][1])
 normalized=[]
 for p in points:normalized.append([divide(subtract(p[0],bounds[0][0]),bounds[0][1]),subtract([1,1],divide(subtract(p[1],bounds[1][0]),bounds[1][1]))])
 limit=[[[0,1],[i,1]] for i in range(3)];distance=[0,1]
 for p,l in zip(points,limit):
  for axis in range(2):
   n,d=subtract(p[axis],l[axis]);v=[abs(n),d]
   if less(distance,v):distance=v
 return dict(epsilon=epsilon,q=q,source=points,normalized=normalized,spans=[b[1] for b in bounds],collapsed_input=limit,max_coordinate_distance=distance,analytic_identity=normalized==[[[0,1],[1,1]],[q,[1,2]],[[1,1],[0,1]]] and not less(epsilon,distance))
