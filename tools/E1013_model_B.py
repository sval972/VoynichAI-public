from math import gcd
from tools.E1013_io import Unsupported
def rational(n,d=1):
 if not d:raise Unsupported('zero_denominator')
 if d<0:n=-n;d=-d
 g=gcd(n,d);return [n//g,d//g]
def less(a,b):return a[0]*b[1]<b[0]*a[1]
def plus(a,b):return rational(a[0]*b[1]+b[0]*a[1],a[1]*b[1])
def minus(a,b):return plus(a,[-b[0],b[1]])
def divide(a,b):return rational(a[0]*b[1],a[1]*b[0])
def calculate(trajectories,images):
 if len(trajectories)!=8 or len(images)!=8:raise Unsupported('eight_inputs')
 normalized=[]
 for points in trajectories:
  if len(points)<1 or len(points)>4096:raise Unsupported('point_count')
  extremes=[]
  for axis in (0,1):
   low=high=points[0][axis]
   for p in points[1:]:
    if less(p[axis],low):low=p[axis]
    if less(high,p[axis]):high=p[axis]
   if not less(low,high):raise Unsupported('zero_axis')
   extremes.append((low,minus(high,low)))
  normalized.append([[divide(minus(p[a],extremes[a][0]),extremes[a][1]) for a in (0,1)] for p in points])
 boxes=[]
 for w,h,plane in images:
  if w<1 or w>128 or h<1 or h>128 or len(plane)!=w*h or any(v!=0 and v!=1 for v in plane):raise Unsupported('image_contract')
  entries=[]
  for value in [0,1]:
   left=w;right=-1;top=h;bottom=-1;count=0
   for y in range(h):
    for x in range(w):
     if plane[y*w+x]==value:left=min(left,x);right=max(right,x);top=min(top,y);bottom=max(bottom,y);count+=1
   if not count:raise Unsupported('empty_value')
   if left==right or top==bottom:raise Unsupported('zero_box')
   entries.append(([left,right,top,bottom],count))
  boxes.append(entries)
 cells=[];scores={}
 for ti,points in enumerate(normalized):
  for ii,image in enumerate(images):
   width,height,plane=image
   for orientation in range(8):
    for value in [0,1]:
     box,k=boxes[ii][value];hits=0;mapped=[]
     for original in points:
      q=[list(original[0]),list(original[1])]
      if orientation%2:q.reverse()
      if orientation//2%2:q[0]=[q[0][1]-q[0][0],q[0][1]]
      if orientation//4%2:q[1]=[q[1][1]-q[1][0],q[1][1]]
      coords=[]
      for axis in [0,1]:
       lo,hi=box[axis*2:axis*2+2];n,d=q[axis];n=lo*d+(hi-lo)*n;coords.append((2*n+d)//(2*d))
      x,y=coords;mapped.append(coords)
      if plane[y*width+x]==value:hits+=1
     n=len(points);area=width*height;score=rational(hits*area-n*k,n*(area-k));scores[ti,ii,orientation,value]=score;cells.append(dict(trajectory=ti,image=ii,orientation=orientation,value=value,bbox=box,n=n,area=area,k=k,hits=hits,score=score,mapped=mapped))
 means=[];optima=[]
 for mask in range(16):
  best=None;choices=[]
  for orientation in range(8):
   for value in [0,1]:
    total=[0,1]
    for t in range(8):
     target=t
     if (mask//(2**(t//2)))%2:target=t+1 if t%2==0 else t-1
     total=plus(total,scores[t,target,orientation,value])
    mean=rational(total[0],total[1]*8);means.append(dict(mask=mask,orientation=orientation,value=value,mean=mean))
    if best is None or less(best,mean):best=mean;choices=[[orientation,value]]
    elif not less(mean,best):choices.append([orientation,value])
  optima.append(dict(mask=mask,score=best,choices=choices))
 primary=all(less(v['score'],optima[0]['score']) for v in optima[1:]);secondary=all(scores[t,t,d,v][0]>0 for d,v in optima[0]['choices'] for t in range(8))
 return dict(primary=primary,secondary=secondary,cells=cells,means=means,optima=optima)
