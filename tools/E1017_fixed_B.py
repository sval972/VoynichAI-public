from tools.E1017_io import Unsupported
from tools.E1013_model_B import rational,less,plus,minus,divide
def calculate(trajectories,images):
 if len(trajectories)!=len(images) or len(images)==0 or len(images)%2!=0:raise Unsupported('pair_count')
 normalized=[]
 for points in trajectories:
  if len(points)<1 or len(points)>4096:raise Unsupported('point_count')
  bounds=[]
  for axis in [0,1]:
   low=high=points[0][axis]
   for point in points:
    if less(point[axis],low):low=point[axis]
    if less(high,point[axis]):high=point[axis]
   if not less(low,high):raise Unsupported('zero_axis')
   bounds.append((low,minus(high,low)))
  result=[]
  for point in points:
   u=divide(minus(point[0],bounds[0][0]),bounds[0][1]);v=divide(minus(point[1],bounds[1][0]),bounds[1][1]);result.append([u,[v[1]-v[0],v[1]]])
  normalized.append(result)
 rectangles=[]
 for width,height,plane in images:
  if width<1 or width>128 or height<1 or height>128 or len(plane)!=width*height or any(v not in (0,1) for v in plane):raise Unsupported('image_contract')
  left=width;right=-1;top=height;bottom=-1;count=0
  for y in range(height):
   for x in range(width):
    if plane[y*width+x]==0:left=min(left,x);right=max(right,x);top=min(top,y);bottom=max(bottom,y);count+=1
  if not count or count==width*height:raise Unsupported('empty_or_full_zero')
  if left==right or top==bottom:raise Unsupported('zero_box')
  rectangles.append(([left,right,top,bottom],count))
 cells=[];groups=[];margins=[];recorded=[]
 for group in range(len(images)//2):
  values=[]
  for t in range(2*group,2*group+2):
   for target in range(2*group,2*group+2):
    width,height,plane=images[target];box,k=rectangles[target];mapped=[];hits=0
    for point in normalized[t]:
     coords=[]
     for axis in [0,1]:
      lo,hi=box[2*axis:2*axis+2];n,d=point[axis];n=lo*d+(hi-lo)*n;coords.append((2*n+d)//(2*d))
     x,y=coords;mapped.append(coords)
     if plane[y*width+x]==0:hits+=1
    n=len(mapped);score=rational(hits*width*height-n*k,n*(width*height-k));values.append(score);cells.append(dict(group=group,trajectory=t,image=target,n=n,hits=hits,k=k,area=width*height,bbox=box,mapped=mapped,score=score))
  correct=[values[0],values[3]];swapped=[values[1],values[2]];delta=minus(plus(correct[0],correct[1]),plus(swapped[0],swapped[1]));margin=rational(delta[0],2*delta[1]);groups.append(dict(group=group,recorded=correct,swapped=swapped,margin=margin));margins.append(margin);recorded.extend(correct)
 low_margin=margins[0];low_recorded=recorded[0]
 for v in margins:
  if less(v,low_margin):low_margin=v
 for v in recorded:
  if less(v,low_recorded):low_recorded=v
 return dict(primary=all(v[0]>0 for v in margins),secondary=all(v[0]>0 for v in recorded),cells=cells,groups=groups,positive_margins=sum(v[0]>0 for v in margins),nonpositive_margins=sum(v[0]<=0 for v in margins),positive_recorded=sum(v[0]>0 for v in recorded),nonpositive_recorded=sum(v[0]<=0 for v in recorded),minimum_margin=low_margin,minimum_recorded=low_recorded)
