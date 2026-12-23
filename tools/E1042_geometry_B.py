from fractions import Fraction
from bisect import bisect_right

def on(q,a,b):
 vector=[b[k]-a[k]for k in (0,1)]
 if vector==[0,0]:return q==a
 axis=0 if vector[0]else 1;t=Fraction(q[axis]-a[axis],vector[axis]);return 0<=t<=1 and all(a[k]+t*vector[k]==q[k]for k in (0,1))

def segments(groups):
 result=[]
 for g in groups:
  edges=[]
  for k in range(1,len(g)):edges.append((g[k-1],g[k]))
  if not edges:edges.append((g[0],g[0]))
  result.append(edges)
 return result

def describe(groups):
 seg=segments(groups);total=zero=single=potential=0;sizes=[]
 for g,s in zip(groups,seg):
  sizes.append(len(s));total+=len(s);single+=len(g)==1
  for u,v in s:zero+=u==v
 for i,g in enumerate(groups):
  for j,s in enumerate(seg):
   if i!=j:potential+=len(g)*len(s)
 return dict(group_count=len(groups),segment_counts=sizes,model_segments=total,model_zero_length_segments=zero,singleton_groups=single,logical_pairs=potential)

def incidence(groups):
 seg=segments(groups);pairs=[];first=None
 for i,g in enumerate(groups):
  for j,s in enumerate(seg):
   if i==j:continue
   ordered=sorted((min(a[0],b[0]),k,max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]))for k,(a,b)in enumerate(s));starts=[v[0]for v in ordered];witness=None
   for a,q in enumerate(g):
    candidates=sorted(v[1]for v in ordered[:bisect_right(starts,q[0])]if v[2]>=q[0]and v[3]<=q[1]<=v[4])
    for b in candidates:
     if on(q,*s[b]):witness=[a,b];break
    if witness is not None:break
   pairs.append(dict(owner_group=i,target_group=j,incident=witness is not None,witness_indices=witness))
   if witness is not None and first is None:first=[i,j,witness[0],witness[1]]
 return dict(group_count=len(groups),pairs=pairs,first_witness=first)
