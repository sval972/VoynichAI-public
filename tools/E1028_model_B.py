"""Manual integer-ratio arithmetic and extrema, no Fraction/A imports."""
from math import gcd
from tools.E1028_io import Unsupported
from tools.E1027_B import rat,add,sub,mul,div,lt,maximum
def calculate(trajectories,images):
 if len(trajectories)!=len(images) or not images or len(images)%2:raise Unsupported('pair_count')
 normalized=[]
 for points in trajectories:
  if len(points)<1 or len(points)>4096:raise Unsupported('point_count')
  for p in points:
   assert type(p)is list and len(p)==2
   for a in p:assert type(a)is list and len(a)==2 and all(type(x)is int for x in a) and a[1]>0 and rat(*a)==a
  bounds=[]
  for j in range(2):
   lo=hi=points[0][j]
   for p in points[1:]:
    if lt(p[j],lo):lo=p[j]
    if lt(hi,p[j]):hi=p[j]
   bounds.append((lo,hi))
  d=maximum([sub(hi,lo) for lo,hi in bounds])
  if d[0]==0:raise Unsupported('point_cloud_zero_extent')
  mid=[div(add(lo,hi),[2,1]) for lo,hi in bounds];u=[]
  for p in points:u.append([add([1,2],div(sub(p[0],mid[0]),d)),sub([1,2],div(sub(p[1],mid[1]),d))])
  normalized.append(u)
 counts=[]
 for width,height,plane in images:
  if type(width)is not int or type(height)is not int or width!=height or width<2 or width>128 or type(plane)is not bytes or len(plane)!=width*height or any(v not in (0,1) for v in plane):raise Unsupported('square_image_contract')
  k=sum(1 for v in plane if v==0)
  if k==0 or k==width*height:raise Unsupported('empty_or_full_zero')
  counts.append(k)
 cells=[];groups=[];margins=[];recorded=[]
 for g in range(len(images)//2):
  values=[]
  for t in range(2*g,2*g+2):
   for i in range(2*g,2*g+2):
    w,h,plane=images[i];mapped=[];hits=0
    for p in normalized[t]:
     xy=[]
     for j in range(2):
      n,d=p[j];n*=w-1;xy.append((2*n+d)//(2*d))
     x,y=xy
     if x<0 or x>=w or y<0 or y>=h:raise Unsupported('out_of_canvas')
     mapped.append(xy)
     if plane[y*w+x]==0:hits+=1
    n=len(mapped);k=counts[i];score=rat(hits*w*h-n*k,n*(w*h-k));values.append(score);cells.append(dict(group=g,trajectory=t,image=i,n=n,hits=hits,k=k,area=w*h,canvas=[0,w-1,0,h-1],mapped=mapped,score=score))
  a,b,c,d=values;delta=div(sub(add(a,d),add(b,c)),[2,1]);groups.append(dict(group=g,recorded=[a,d],swapped=[b,c],margin=delta));margins.append(delta);recorded.extend([a,d])
 def minimum(v):
  ans=v[0]
  for x in v[1:]:
   if lt(x,ans):ans=x
  return ans
 return dict(primary=all(v[0]>0 for v in margins),secondary=all(v[0]>0 for v in recorded),cells=cells,groups=groups,positive_margins=sum(v[0]>0 for v in margins),nonpositive_margins=sum(v[0]<=0 for v in margins),positive_recorded=sum(v[0]>0 for v in recorded),nonpositive_recorded=sum(v[0]<=0 for v in recorded),minimum_margin=minimum(margins),minimum_recorded=minimum(recorded))
