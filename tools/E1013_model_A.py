from fractions import Fraction as F
from tools.E1013_io import Unsupported
def calculate(trajectories,images):
 if len(trajectories)!=8 or len(images)!=8:raise Unsupported('eight_inputs')
 normalized=[]
 for points in trajectories:
  if not 1<=len(points)<=4096:raise Unsupported('point_count')
  xs=[F(*p[0]) for p in points];ys=[F(*p[1]) for p in points];lo1,hi1=min(xs),max(xs);lo2,hi2=min(ys),max(ys)
  if lo1==hi1 or lo2==hi2:raise Unsupported('zero_axis')
  normalized.append([((x-lo1)/(hi1-lo1),(y-lo2)/(hi2-lo2)) for x,y in zip(xs,ys)])
 boxes={};counts={}
 for image,(w,h,plane) in enumerate(images):
  if not 1<=w<=128 or not 1<=h<=128 or len(plane)!=w*h or not set(plane)<={0,1}:raise Unsupported('image_contract')
  for value in (0,1):
   coords=[(j%w,j//w) for j,v in enumerate(plane) if v==value]
   if not coords:raise Unsupported('empty_value')
   xmin=min(x for x,y in coords);xmax=max(x for x,y in coords);ymin=min(y for x,y in coords);ymax=max(y for x,y in coords)
   if xmin==xmax or ymin==ymax:raise Unsupported('zero_box')
   boxes[image,value]=[xmin,xmax,ymin,ymax];counts[image,value]=len(coords)
 cells=[];scores={}
 for t,points in enumerate(normalized):
  for i,(w,h,plane) in enumerate(images):
   for d in range(8):
    for value in (0,1):
     xmin,xmax,ymin,ymax=boxes[i,value];hits=0;mapped=[]
     for u,v in points:
      if d&1:u,v=v,u
      if d&2:u=1-u
      if d&4:v=1-v
      x=xmin+(xmax-xmin)*u;y=ymin+(ymax-ymin)*v;x=(2*x.numerator+x.denominator)//(2*x.denominator);y=(2*y.numerator+y.denominator)//(2*y.denominator);mapped.append([x,y]);hits+=plane[y*w+x]==value
     n=len(points);area=w*h;k=counts[i,value];score=F(hits*area-n*k,n*(area-k));scores[t,i,d,value]=score;cells.append(dict(trajectory=t,image=i,orientation=d,value=value,bbox=boxes[i,value],n=n,area=area,k=k,hits=hits,score=[score.numerator,score.denominator],mapped=mapped))
 means=[];optima=[]
 for mask in range(16):
  values=[]
  for d in range(8):
   for value in (0,1):
    mean=sum((scores[t,t^(1 if mask>>(t//2)&1 else 0),d,value] for t in range(8)),F(0))/8;values.append((mean,d,value));means.append(dict(mask=mask,orientation=d,value=value,mean=[mean.numerator,mean.denominator]))
  best=max(v[0] for v in values);optima.append(dict(mask=mask,score=[best.numerator,best.denominator],choices=[[d,v] for s,d,v in values if s==best]))
 best=F(*optima[0]['score']);primary=all(best>F(*v['score']) for v in optima[1:]);secondary=all(scores[t,t,d,value]>0 for d,value in optima[0]['choices'] for t in range(8))
 return dict(primary=primary,secondary=secondary,cells=cells,means=means,optima=optima)
