from fractions import Fraction as F
from tools.E1017_io import Unsupported
def calculate(trajectories,images):
 if not trajectories or len(trajectories)!=len(images) or len(images)%2:raise Unsupported('pair_count')
 normalized=[]
 for points in trajectories:
  if not 1<=len(points)<=4096:raise Unsupported('point_count')
  xs=[F(*p[0]) for p in points];ys=[F(*p[1]) for p in points];xmin,xmax=min(xs),max(xs);ymin,ymax=min(ys),max(ys)
  if xmin==xmax or ymin==ymax:raise Unsupported('zero_axis')
  normalized.append([((x-xmin)/(xmax-xmin),1-(y-ymin)/(ymax-ymin)) for x,y in zip(xs,ys)])
 boxes=[]
 for w,h,plane in images:
  if not 1<=w<=128 or not 1<=h<=128 or len(plane)!=w*h or not set(plane)<={0,1}:raise Unsupported('image_contract')
  coords=[(j%w,j//w) for j,v in enumerate(plane) if v==0]
  if not coords or len(coords)==w*h:raise Unsupported('empty_or_full_zero')
  xmin=min(x for x,y in coords);xmax=max(x for x,y in coords);ymin=min(y for x,y in coords);ymax=max(y for x,y in coords)
  if xmin==xmax or ymin==ymax:raise Unsupported('zero_box')
  boxes.append(([xmin,xmax,ymin,ymax],len(coords)))
 cells=[];group_rows=[];all_correct=[]
 for group in range(len(images)//2):
  scores={}
  for t in [2*group,2*group+1]:
   for i in [2*group,2*group+1]:
    w,h,plane=images[i];box,k=boxes[i];xmin,xmax,ymin,ymax=box;mapped=[];hits=0
    for u,v in normalized[t]:
     x=xmin+(xmax-xmin)*u;y=ymin+(ymax-ymin)*v;x=(2*x.numerator+x.denominator)//(2*x.denominator);y=(2*y.numerator+y.denominator)//(2*y.denominator);mapped.append([x,y]);hits+=plane[y*w+x]==0
    n=len(mapped);score=F(hits*w*h-n*k,n*(w*h-k));scores[t,i]=score;cells.append(dict(group=group,trajectory=t,image=i,n=n,hits=hits,k=k,area=w*h,bbox=box,mapped=mapped,score=[score.numerator,score.denominator]))
  a,b=2*group,2*group+1;correct=[scores[a,a],scores[b,b]];swapped=[scores[a,b],scores[b,a]];margin=(sum(correct)-sum(swapped))/2;all_correct.extend(correct);group_rows.append(dict(group=group,recorded=[[s.numerator,s.denominator] for s in correct],swapped=[[s.numerator,s.denominator] for s in swapped],margin=[margin.numerator,margin.denominator]))
 margins=[F(*r['margin']) for r in group_rows];lowest_margin=min(margins);lowest_recorded=min(all_correct)
 return dict(primary=all(m>0 for m in margins),secondary=all(s>0 for s in all_correct),cells=cells,groups=group_rows,positive_margins=sum(m>0 for m in margins),nonpositive_margins=sum(m<=0 for m in margins),positive_recorded=sum(s>0 for s in all_correct),nonpositive_recorded=sum(s<=0 for s in all_correct),minimum_margin=[lowest_margin.numerator,lowest_margin.denominator],minimum_recorded=[lowest_recorded.numerator,lowest_recorded.denominator])
