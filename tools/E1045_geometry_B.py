from fractions import Fraction as F
SIDE=16

def segment_cell(a,b,x,y):
 low=F(0);high=F(1)
 for k,cell in enumerate([x,y]):
  v=b[k]-a[k];lo=F(cell);hi=F(cell+1)
  if v==0:
   if not lo<=a[k]<=hi:return False
  else:
   u=(lo-a[k])/v;w=(hi-a[k])/v;low=max(low,min(u,w));high=min(high,max(u,w))
   if low>high:return False
 return True

def feature(groups):
 coordinates=[[],[]]
 for g in groups:
  for p in g:
   coordinates[0].append(p[0]);coordinates[1].append(p[1])
 lower=[min(c)for c in coordinates];upper=[max(c)for c in coordinates];extent=max(upper[k]-lower[k]for k in[0,1])
 if not extent:return None
 paths=[]
 for g in groups:paths.append([tuple(16*(F(p[k])-F(lower[k]+upper[k],2))/extent+8 for k in[0,1])for p in g])
 bits=bytearray(32)
 for path in paths:
  edges=[]
  for i in range(1,len(path)):edges.append((path[i-1],path[i]))
  if not edges:edges.append((path[0],path[0]))
  for a,b in edges:
   minima=[min(a[k],b[k])for k in[0,1]];maxima=[max(a[k],b[k])for k in[0,1]]
   starts=[max(0,-(-v.numerator//v.denominator)-1)for v in minima];ends=[min(15,v.numerator//v.denominator)for v in maxima]
   for x in range(starts[0],ends[0]+1):
    for y in range(starts[1],ends[1]+1):
     index=16*y+x
     if not bits[index//8]&(1<<(index%8))and segment_cell(a,b,x,y):bits[index//8]|=1<<(index%8)
 return bytes(bits).hex()

def distance(left,right):return bin(left^right).count('1')

def prediction(index,features,cycle):
 q=features[index];n=len(features);mask=bytearray((n+7)//8);minimum=None;matches=[];eligible=0
 if q['bits']is not None:
  for j,target in enumerate(features):
   if target['header'][2]==q['header'][2]or target['bits']is None:continue
   eligible+=1;d=distance(q['_integer'],target['_integer'])
   if minimum is None or d<minimum:minimum=d;matches=[j]
   elif d==minimum:matches.append(j)
 labels={features[j]['header'][0]for j in matches};label=None
 if len(labels)==1:label=sorted(labels)[0]
 for j in matches:mask[j//8]|=1<<(j%8)
 wrong=cycle[label]if label is not None else None
 reason='UNSUPPORTED_ZERO_EXTENT'if q['bits']is None else'NO_ELIGIBLE_CANDIDATE'if not eligible else'MIXED_MINIMUM_LABELS'if label is None else None
 return dict(ordinal=index,minimum_distance=minimum,minimum_mask_hex=bytes(mask).hex(),eligible_candidates=eligible,recorded_prediction=label,wrong_prediction=wrong,recorded_correct=label==q['header'][0],wrong_correct=wrong==q['header'][0],abstention_reason=reason)

def describe(groups):
 count=0
 for g in groups:count+=len(g)-1 if len(g)>1 else 1
 return dict(group_count=len(groups),model_segments=count,logical_cells=count*256)
