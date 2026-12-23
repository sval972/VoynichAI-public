from fractions import Fraction
from bisect import bisect_right
def intersects(a,b,c,d):
 r=(b[0]-a[0],b[1]-a[1]);s=(d[0]-c[0],d[1]-c[1]);w=(c[0]-a[0],c[1]-a[1])
 if r==(0,0):
  if s==(0,0):return a==c
  axis=0 if s[0]!=0 else 1;t=Fraction(a[axis]-c[axis],s[axis]);return 0<=t<=1 and all(c[k]+t*s[k]==a[k]for k in (0,1))
 if s==(0,0):
  axis=0 if r[0]!=0 else 1;t=Fraction(c[axis]-a[axis],r[axis]);return 0<=t<=1 and all(a[k]+t*r[k]==c[k]for k in (0,1))
 determinant=r[0]*s[1]-r[1]*s[0]
 if determinant:
  t=Fraction(w[0]*s[1]-w[1]*s[0],determinant);u=Fraction(w[0]*r[1]-w[1]*r[0],determinant);return 0<=t<=1 and 0<=u<=1
 axis=0 if r[0]!=0 else 1;t0=Fraction(c[axis]-a[axis],r[axis])
 if any(a[k]+t0*r[k]!=c[k]for k in (0,1)):return False
 t1=Fraction(d[axis]-a[axis],r[axis]);return max(min(t0,t1),0)<=min(max(t0,t1),1)
def segments(groups):
 result=[]
 for g in groups:
  previous=None;current=[]
  for point in g:
   if previous is not None:current.append((previous,point))
   previous=point
  if not current:current.append((previous,previous))
  result.append(current)
 return result
def describe(groups):
 seg=segments(groups);sizes=[];zero=single=0;total=0
 for g,s in zip(groups,seg):
  sizes.append(len(s));total+=len(s)
  if len(g)==1:single+=1
  for a,b in s:
   if a==b:zero+=1
 potential=0
 for i in range(len(sizes)):
  for j in range(i):potential+=sizes[i]*sizes[j]
 return dict(group_count=len(groups),segment_counts=sizes,model_segments=total,model_zero_length_segments=zero,singleton_groups=single,logical_pairs=potential)
def bounds(p,q):return(min(p[0],q[0]),max(p[0],q[0]),min(p[1],q[1]),max(p[1],q[1]))
def graph(groups):
 n=len(groups);assert n>0;segs=segments(groups);pairs=[];neighbors=[[]for _ in groups]
 for i in range(n):
  for j in range(i+1,n):
   ordered=sorted((bounds(p,q)[0],k,bounds(p,q))for k,(p,q)in enumerate(segs[j]));starts=[x[0]for x in ordered];witness=None
   for a,(p,q)in enumerate(segs[i]):
    box=bounds(p,q);candidates=[]
    for _,b,other in ordered[:bisect_right(starts,box[1])]:
     if other[1]>=box[0]and other[3]>=box[2]and other[2]<=box[3]:candidates.append(b)
    for b in sorted(candidates):
     r,s=segs[j][b]
     if intersects(p,q,r,s):witness=[a,b];break
    if witness is not None:break
   hit=witness is not None;pairs.append(dict(left_group=i,right_group=j,intersects=hit,witness_segment_indices=witness))
   if hit:neighbors[i].append(j);neighbors[j].append(i)
 components=[];seen=set()
 for start in range(n):
  if start in seen:continue
  stack=[start];component=[];seen.add(start)
  while stack:
   v=stack.pop();component.append(v)
   for u in neighbors[v]:
    if u not in seen:seen.add(u);stack.append(u)
  components.append(sorted(component))
 return dict(group_count=n,segment_counts=[len(s)for s in segs],pairs=pairs,components=sorted(components),component_count=len(components))
