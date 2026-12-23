from fractions import Fraction as F
from math import gcd
from tools.E1028_io import Unsupported
def pair(v):return [v.numerator,v.denominator]
def calculate(trajectories,images):
 if not trajectories or len(trajectories)!=len(images) or len(images)%2:raise Unsupported('pair_count')
 normalized=[]
 for points in trajectories:
  if not 1<=len(points)<=4096:raise Unsupported('point_count')
  for p in points:
   assert type(p)is list and len(p)==2
   for v in p:assert type(v)is list and len(v)==2 and all(type(x)is int for x in v) and v[1]>0 and gcd(abs(v[0]),v[1])==1
  columns=[[F(*p[j]) for p in points] for j in range(2)];lo=[min(c) for c in columns];hi=[max(c) for c in columns];d=max(hi[j]-lo[j] for j in range(2))
  if not d:raise Unsupported('point_cloud_zero_extent')
  mid=[(lo[j]+hi[j])/2 for j in range(2)];normalized.append([(F(1,2)+(x-mid[0])/d,F(1,2)-(y-mid[1])/d) for x,y in zip(*columns)])
 counts=[]
 for w,h,plane in images:
  if type(w)is not int or type(h)is not int or not 2<=w==h<=128 or type(plane)is not bytes or len(plane)!=w*h or not set(plane)<={0,1}:raise Unsupported('square_image_contract')
  k=plane.count(0)
  if not 0<k<w*h:raise Unsupported('empty_or_full_zero')
  counts.append(k)
 cells=[];groups=[];all_recorded=[];margins=[]
 for g in range(len(images)//2):
  values=[]
  for t in [2*g,2*g+1]:
   for i in [2*g,2*g+1]:
    w,h,plane=images[i];mapped=[];hits=0
    for u,v in normalized[t]:
     x=(w-1)*u;y=(h-1)*v;xx=(2*x.numerator+x.denominator)//(2*x.denominator);yy=(2*y.numerator+y.denominator)//(2*y.denominator)
     if not 0<=xx<w or not 0<=yy<h:raise Unsupported('out_of_canvas')
     mapped.append([xx,yy]);hits+=plane[yy*w+xx]==0
    n=len(mapped);k=counts[i];score=F(hits*w*h-n*k,n*(w*h-k));values.append(score);cells.append(dict(group=g,trajectory=t,image=i,n=n,hits=hits,k=k,area=w*h,canvas=[0,w-1,0,h-1],mapped=mapped,score=pair(score)))
  a,b,c,d=values;delta=(a+d-b-c)/2;recorded=[a,d];all_recorded+=recorded;margins.append(delta);groups.append(dict(group=g,recorded=[pair(v) for v in recorded],swapped=[pair(b),pair(c)],margin=pair(delta)))
 return dict(primary=all(m>0 for m in margins),secondary=all(s>0 for s in all_recorded),cells=cells,groups=groups,positive_margins=sum(m>0 for m in margins),nonpositive_margins=sum(m<=0 for m in margins),positive_recorded=sum(s>0 for s in all_recorded),nonpositive_recorded=sum(s<=0 for s in all_recorded),minimum_margin=pair(min(margins)),minimum_recorded=pair(min(all_recorded)))
