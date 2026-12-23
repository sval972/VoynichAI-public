from tools.E1040_geometry_A import intersects
SIDE=16

def segment_cell(a,b,x,y,d):
 lo=(x*d,y*d);hi=((x+1)*d,(y+1)*d)
 if any(lo[0]<=p[0]<=hi[0]and lo[1]<=p[1]<=hi[1]for p in[a,b]):return True
 corners=[lo,(hi[0],lo[1]),hi,(lo[0],hi[1])]
 return any(intersects(a,b,corners[k],corners[(k+1)%4])for k in range(4))

def feature(groups):
 points=[p for g in groups for p in g];xmin=min(x for x,y in points);xmax=max(x for x,y in points);ymin=min(y for x,y in points);ymax=max(y for x,y in points);d=max(xmax-xmin,ymax-ymin)
 if d==0:return None
 scaled=[[(8*(2*x-xmin-xmax+d),8*(2*y-ymin-ymax+d))for x,y in g]for g in groups];plane=0
 for g in scaled:
  edges=list(zip(g,g[1:]))if len(g)>1 else[(g[0],g[0])]
  for a,b in edges:
   x0=max(0,(min(a[0],b[0])+d-1)//d-1);x1=min(15,max(a[0],b[0])//d);y0=max(0,(min(a[1],b[1])+d-1)//d-1);y1=min(15,max(a[1],b[1])//d)
   for y in range(y0,y1+1):
    for x in range(x0,x1+1):
     bit=1<<(16*y+x)
     if not plane&bit and segment_cell(a,b,x,y,d):plane|=bit
 return plane.to_bytes(32,'little').hex()

def distance(left,right):return(left^right).bit_count()

def prediction(index,features,cycle):
 q=features[index];n=len(features);width=(n+7)//8;empty='00'*width
 if q['bits']is None:return dict(ordinal=index,minimum_distance=None,minimum_mask_hex=empty,eligible_candidates=0,recorded_prediction=None,wrong_prediction=None,recorded_correct=False,wrong_correct=False,abstention_reason='UNSUPPORTED_ZERO_EXTENT')
 qbits=int.from_bytes(bytes.fromhex(q['bits']),'little');best=257;mask=0;eligible=0;labels=set()
 for j,target in enumerate(features):
  if target['bits']is None or target['header'][2]==q['header'][2]:continue
  eligible+=1;d=distance(qbits,target['_integer'])
  if d<best:best=d;mask=1<<j;labels={target['header'][0]}
  elif d==best:mask|=1<<j;labels.add(target['header'][0])
 label=next(iter(labels))if len(labels)==1 else None;wrong=None if label is None else cycle[label]
 return dict(ordinal=index,minimum_distance=best if eligible else None,minimum_mask_hex=mask.to_bytes(width,'little').hex(),eligible_candidates=eligible,recorded_prediction=label,wrong_prediction=wrong,recorded_correct=label==q['header'][0],wrong_correct=wrong==q['header'][0],abstention_reason='NO_ELIGIBLE_CANDIDATE'if not eligible else'MIXED_MINIMUM_LABELS'if label is None else None)

def describe(groups):return dict(group_count=len(groups),model_segments=sum(max(1,len(g)-1)for g in groups),logical_cells=256*sum(max(1,len(g)-1)for g in groups))
