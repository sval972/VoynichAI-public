"""Exact annotation rectangle geometry, independent of character or word identity."""
from fractions import Fraction
from math import floor,ceil

def annotation_box(attrs):
 values=[]
 for k in ['HPOS','VPOS','WIDTH','HEIGHT']:
  v=attrs[k]
  if not isinstance(v,str):raise ValueError('raw coordinate strings required')
  values.append(Fraction(v))
 x,y,w,h=values
 if w<=0 or h<=0:raise ValueError('nonpositive annotation dimensions')
 return x,y,x+w,y+h

def area(box):
 x0,y0,x1,y1=box
 if x1<=x0 or y1<=y0:raise ValueError('nonpositive box')
 return (x1-x0)*(y1-y0)

def intersection(a,b):
 x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
 return None if x1<=x0 or y1<=y0 else (x0,y0,x1,y1)

def contained(box,size):
 x0,y0,x1,y1=box;w,h=size
 return bool(0<=x0<x1<=w and 0<=y0<y1<=h)

def display_box(box,size):
 x0,y0,x1,y1=box;w,h=size;unclipped=[floor(x0),floor(y0),ceil(x1),ceil(y1)];clipped=[max(0,unclipped[0]),max(0,unclipped[1]),min(w,unclipped[2]),min(h,unclipped[3])];nonempty=clipped[2]>clipped[0] and clipped[3]>clipped[1]
 return dict(unclipped_integer_box=unclipped,clipped_integer_box=clipped if nonempty else None,clipping_applied=clipped!=unclipped,empty_display=not nonempty)

def components(n,edges):
 adj=[set() for _ in range(n)]
 for a,b in edges:
  if not(0<=a<n and 0<=b<n and a!=b):raise ValueError('invalid overlap edge')
  adj[a].add(b);adj[b].add(a)
 result=[];seen=set()
 for start in range(n):
  if start in seen:continue
  todo=[start];seen.add(start);group=[]
  while todo:
   v=todo.pop();group.append(v)
   for u in sorted(adj[v]):
    if u not in seen:seen.add(u);todo.append(u)
  result.append(sorted(group))
 return result

def audit_geometry(records,size):
 boxes=[];items=[]
 for i,r in enumerate(records):
  try:
   b=annotation_box(r['attributes']);boxes.append(b);items.append(dict(index=i,line_id=r['line_id'],raw_attributes=r['attributes'],box_fraction=[str(v) for v in b],area_fraction=str(area(b)),valid=True,contained=contained(b,size),**display_box(b,size)))
  except (ValueError,KeyError,ZeroDivisionError) as e:
   boxes.append(None);items.append(dict(index=i,line_id=r['line_id'],raw_attributes=r['attributes'],valid=False,contained=False,error=type(e).__name__+': '+str(e)))
 pairs=[];edges=[];sums=[Fraction(0) for _ in records];degrees=[0 for _ in records]
 for i in range(len(records)):
  for j in range(i+1,len(records)):
   if boxes[i] is None or boxes[j] is None:pairs.append(dict(i=i,j=j,defined=False,area_fraction=None,box_fraction=None));continue
   b=intersection(boxes[i],boxes[j]);a=Fraction(0) if b is None else area(b);pairs.append(dict(i=i,j=j,defined=True,area_fraction=str(a),box_fraction=None if b is None else [str(v) for v in b]))
   if a>0:edges.append((i,j));sums[i]+=a;sums[j]+=a;degrees[i]+=1;degrees[j]+=1
 for i,row in enumerate(items):row.update(overlap_degree=degrees[i],pairwise_area_sum_fraction=str(sums[i]),pairwise_area_sum_is_not_union=True)
 return dict(lines=items,pairs=pairs,edges=[list(e) for e in edges],components=components(len(records),edges))

def select_geometry_review(audit):
 lines=audit['lines'];first=list(range(min(4,len(lines))));overlaps=[r['index'] for r in sorted(lines,key=lambda r:(-Fraction(r['pairwise_area_sum_fraction']),r['index'])) if Fraction(r['pairwise_area_sum_fraction'])>0][:4];bad=[r['index'] for r in lines if not r['valid'] or not r['contained']][:4]
 return dict(first=first,largest_overlap=overlaps,invalid_or_outside=bad,selected=sorted(set(first+overlaps+bad)))
def alto_geometry_header(data):
 from xml.parsers import expat
 parser=expat.ParserCreate(namespace_separator='|');pages=[];units=[];active=False;chunks=[]
 def forbid(*args):raise ValueError('DTD/entities not allowed')
 parser.StartDoctypeDeclHandler=forbid;parser.ExternalEntityRefHandler=forbid
 def start(name,attrs):
  nonlocal active,chunks
  local=name.rsplit('|',1)[-1]
  if local=='Page':pages.append(dict(attrs))
  if local=='MeasurementUnit':active=True;chunks=[]
 def chars(text):
  if active:chunks.append(text)
 def end(name):
  nonlocal active
  if name.rsplit('|',1)[-1]=='MeasurementUnit':units.append(''.join(chunks));active=False
 parser.StartElementHandler=start;parser.EndElementHandler=end;parser.CharacterDataHandler=chars;parser.Parse(data,True)
 return dict(pages=pages,measurement_units_raw=units)