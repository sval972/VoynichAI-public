def on(q,a,b):
 return (b[0]-a[0])*(q[1]-a[1])==(b[1]-a[1])*(q[0]-a[0]) and min(a[0],b[0])<=q[0]<=max(a[0],b[0]) and min(a[1],b[1])<=q[1]<=max(a[1],b[1])

def segments(groups):return [list(zip(g,g[1:]))if len(g)>1 else[(g[0],g[0])]for g in groups]

def describe(groups):
 seg=segments(groups);counts=[len(s)for s in seg];return dict(group_count=len(groups),segment_counts=counts,model_segments=sum(counts),model_zero_length_segments=sum(a==b for s in seg for a,b in s),singleton_groups=sum(len(g)==1 for g in groups),logical_pairs=sum(len(groups[i])*counts[j]for i in range(len(groups))for j in range(len(groups))if i!=j))

def incidence(groups):
 seg=segments(groups);pairs=[];first=None
 for i,g in enumerate(groups):
  for j,target in enumerate(seg):
   if i==j:continue
   witness=None
   for a,q in enumerate(g):
    for b,(u,v)in enumerate(target):
     if on(q,u,v):witness=[a,b];break
    if witness is not None:break
   hit=witness is not None;pairs.append(dict(owner_group=i,target_group=j,incident=hit,witness_indices=witness))
   if hit and first is None:first=[i,j,*witness]
 return dict(group_count=len(groups),pairs=pairs,first_witness=first)
