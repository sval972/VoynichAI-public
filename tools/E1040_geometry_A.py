def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def between(p,a,b):return min(a[0],b[0])<=p[0]<=max(a[0],b[0])and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
def intersects(a,b,c,d):
 if max(min(a[0],b[0]),min(c[0],d[0]))>min(max(a[0],b[0]),max(c[0],d[0]))or max(min(a[1],b[1]),min(c[1],d[1]))>min(max(a[1],b[1]),max(c[1],d[1])):return False
 x=cross(a,b,c);y=cross(a,b,d);u=cross(c,d,a);v=cross(c,d,b)
 if x==0 and between(c,a,b)or y==0 and between(d,a,b)or u==0 and between(a,c,d)or v==0 and between(b,c,d):return True
 return (x<0<y or y<0<x)and(u<0<v or v<0<u)
def segments(groups):return [list(zip(g,g[1:]))if len(g)>1 else[(g[0],g[0])]for g in groups]
def describe(groups):
 seg=segments(groups);counts=[len(s)for s in seg];singleton=sum(len(g)==1 for g in groups);zeros=sum(a==b for s in seg for a,b in s);return dict(group_count=len(groups),segment_counts=counts,model_segments=sum(counts),model_zero_length_segments=zeros,singleton_groups=singleton,logical_pairs=sum(counts[i]*counts[j]for i in range(len(counts))for j in range(i+1,len(counts))))
def bbox(g):return(min(p[0]for p in g),max(p[0]for p in g),min(p[1]for p in g),max(p[1]for p in g))
def graph(groups):
 n=len(groups);assert n>=1;seg=segments(groups);boxes=[bbox(g)for g in groups];pairs=[];parent=list(range(n))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for i in range(n):
  for j in range(i+1,n):
   x,y=boxes[i],boxes[j];witness=None
   if not(x[1]<y[0]or y[1]<x[0]or x[3]<y[2]or y[3]<x[2]):
    for a,(p,q)in enumerate(seg[i]):
     for b,(r,s)in enumerate(seg[j]):
      if intersects(p,q,r,s):witness=[a,b];break
     if witness is not None:break
   hit=witness is not None;pairs.append(dict(left_group=i,right_group=j,intersects=hit,witness_segment_indices=witness))
   if hit:
    a,b=root(i),root(j);parent[max(a,b)]=min(a,b)
 components={}
 for i in range(n):components.setdefault(root(i),[]).append(i)
 return dict(group_count=n,segment_counts=[len(s)for s in seg],pairs=pairs,components=sorted(components.values()),component_count=len(components))
