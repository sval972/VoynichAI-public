"""Independent DOM, rational ray-mask, and scalar-feature audit of frozen source qualification."""
from pathlib import Path
from fractions import Fraction as F
from xml.dom import minidom
import math
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,sha

def parse(s):
 parts=s.split()
 if all(',' not in p for p in parts):
  v=list(map(F,parts));assert len(v)%2==0;return list(zip(v[::2],v[1::2]))
 assert all(p.count(',')==1 for p in parts);return [tuple(map(F,p.split(','))) for p in parts]
def det(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on(p,a,b):return det(a,b,p)==0 and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
def inside(p,poly):
 if any(on(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1])):return True
 n=0;x,y=p
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y):n+=x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])
 return bool(n%2)
def simple(poly):
 n=len(poly);edges=list(zip(poly,poly[1:]+poly[:1]));area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in edges))/2
 if n<3 or area==0:return False
 for i,(a,b) in enumerate(edges):
  c=poly[(i+2)%n]
  if det(a,b,c)==0 and sum((b[k]-a[k])*(c[k]-b[k]) for k in (0,1))<0:return False
  for j in range(i+1,n):
   if j==i+1 or (i==0 and j==n-1):continue
   c,d=edges[j];q=[det(a,b,c),det(a,b,d),det(c,d,a),det(c,d,b)];cross=q[0]*q[1]<0 and q[2]*q[3]<0;touch=on(c,a,b) or on(d,a,b) or on(a,c,d) or on(b,c,d)
   if cross or touch:return False
 return True

def check(xml,image,O):
 O=Path(O);raw=Path(xml).read_bytes();assert b'<!DOCTYPE' not in raw;dom=minidom.parseString(raw);nodes=dom.getElementsByTagNameNS('*','TextLine');records=load(O/'line_contract.json');im=Image.open(image);size=im.size;assert len(nodes)==len(records);arrays=np.load(O/'features.npz');coverage=np.zeros((size[1],size[0]),dtype=np.uint16);masks={};ready=[];pixels=0;maxdiff=0;pairwork=0;edgework=0;rects={}
 for i,(node,rec) in enumerate(zip(nodes,records)):
  assert rec['index']==i and rec['line_id']==node.getAttribute('ID');strings=node.getElementsByTagNameNS('*','String');values=[s.getAttribute('CONTENT') for s in strings];assert values==[s['content'] for s in rec['source_strings']]
  for source,s in zip(strings,rec['source_strings']):
   assert raw[s['content_byte_start']:s['content_byte_end']].decode('utf-8')==s['raw_content_utf8'];q=s['quote'];decoded=minidom.parseString(('<x CONTENT='+q+s['raw_content_utf8']+q+'/>').encode('utf-8')).documentElement.getAttribute('CONTENT');assert decoded==s['content']
  eligible=len(values)==1 and any(0x5d0<=ord(c)<=0x5ea or ord(c)==0xfb4f for c in values[0]) and all(0x5d0<=ord(c)<=0x5ea or ord(c) in (0xfb4f,32) for c in values[0]);assert eligible==rec['eligibility']['eligible']
  for k,v in rec['raw_attributes'].items():assert node.getAttribute(k)==v
  expected=False;poly=[];box=None
  try:
   x,y,w,h=[F(node.getAttribute(k)) for k in ('HPOS','VPOS','WIDTH','HEIGHT')];
   if w>0 and h>0:rects[i]=(x,y,x+w,y+h)
   box=[math.floor(x),math.floor(y),math.ceil(x+w),math.ceil(y+h)];positive_contained=w>0 and h>0 and x>=0 and y>=0 and x+w<=size[0] and y+h<=size[1];shapes=[c for c in node.childNodes if c.nodeType==c.ELEMENT_NODE and c.localName=='Shape'];ps=[c for sh in shapes for c in sh.childNodes if c.nodeType==c.ELEMENT_NODE and c.localName=='Polygon'];source=[p.getAttribute('POINTS') for p in ps];assert source==rec['source_polygon_strings']
   if positive_contained and len(source)==1:
    points=parse(source[0]);pairwork+=len(points)*(len(points)-1)//2;assert len(points)<=1000
    for p in points:
     if not poly or p!=poly[-1]:poly.append(p)
    while len(poly)>1 and poly[-1]==poly[0]:poly.pop()
    expected=simple(poly) and all(x<=a<=x+w and y<=b<=y+h for a,b in poly)
  except (ValueError,ZeroDivisionError):expected=False
  assert expected==rec['geometry_ready']
  if not expected:assert not rec['evaluation_ready'];continue
  assert rec['source_raster_box']==box and rec['canonical_point_fractions']==[[str(a),str(b)] for a,b in poly];x0,y0,x1,y1=box;mask=np.zeros((y1-y0,x1-x0),dtype=bool);centers=2*np.arange(x0,x1,dtype=np.int64)+1
  for yy in range(y0,y1):
   cy=F(2*yy+1,2)
   for a,b in zip(poly,poly[1:]+poly[:1]):
    if (a[1]>cy)!=(b[1]>cy):
     cross=a[0]+(cy-a[1])*(b[0]-a[0])/(b[1]-a[1]);assert max(abs(int(centers[0])),abs(int(centers[-1])))*cross.denominator<2**63 and abs(2*cross.numerator)<2**63;mask[yy-y0]^=(centers*cross.denominator<2*cross.numerator)
  stored=np.asarray(Image.open(rec['mask_path']));assert np.array_equal(stored,255*mask.astype(np.uint8)) and sha(rec['mask_path'])==rec['mask_sha256'] and rec['mask_area_pixels']==int(mask.sum());masks[i]=mask;coverage[y0:y1,x0:x1]+=mask.astype(np.uint16);pixels+=mask.size;edgework+=len(poly)*(y1-y0)
  try:
   bp=parse(node.getAttribute('BASELINE'));assert rec['baseline_vertices_total']==len(bp) and rec['baseline_vertices_inside']==sum(inside(p,poly) for p in bp)
  except (ValueError,ZeroDivisionError):assert 'baseline_error' in rec
  width=max(1,round((x1-x0)*32/(y1-y0)));T=(width+1)//2;target=list(map(ord,values[0])) if len(values)==1 else [];minimum=len(target)+sum(a==b for a,b in zip(target,target[1:]));usable=eligible and mask.any() and width<=1024 and T>=minimum;assert bool(usable)==rec['evaluation_ready']
  if not usable:continue
  gray=np.asarray(im.crop(box).convert('L')).copy();gray[~mask]=255;view=np.asarray(Image.fromarray(gray).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
  if width%2:ink=np.pad(ink,((0,0),(0,1)))
  base=np.zeros((T,8))
  for t in range(T):
   for band in range(8):base[t,band]=ink[4*band:4*band+4,2*t:2*t+2].mean()
  X=np.ones((T,41));X[:,:40]=0
  for t in range(T):
   for j,offset in enumerate(range(-2,3)):
    if 0<=t+offset<T:X[t,8*j:8*j+8]=base[t+offset]
  diff=float(np.max(np.abs(arrays[f'line_{i:03d}']-X)));assert diff<=5e-15 and rec['feature_T']==T and rec['target_codepoints']==target;maxdiff=max(maxdiff,diff);ready.append(i)
 assert set(arrays.files)=={f'line_{i:03d}' for i in ready};pairs=load(O/'candidate_pair_intersections.json');geometry=load(O/'geometry.json');expected_edges=[]
 for i in range(len(records)):
  for j in range(i+1,len(records)):
   if i not in rects or j not in rects:continue
   a,b=rects[i],rects[j]
   if min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1]):expected_edges.append([i,j])
 assert geometry['edges']==expected_edges and [[z['i'],z['j']] for z in pairs]==[e for e in expected_edges if e[0] in masks and e[1] in masks]
 for z in pairs:
  i,j=z['i'],z['j'];a=records[i]['source_raster_box'];b=records[j]['source_raster_box'];x0,y0=max(a[0],b[0]),max(a[1],b[1]);x1,y1=min(a[2],b[2]),min(a[3],b[3]);assert z['intersection_pixels']==int((masks[i][y0-a[1]:y1-a[1],x0-a[0]:x1-a[0]]&masks[j][y0-b[1]:y1-b[1],x0-b[0]:x1-b[0]]).sum())
 s=load(O/'summary.json');assert s['ready_rows']==len(ready) and s['lines']==len(nodes) and s['mask_sum_pixels']==int(coverage.sum()) and s['union_pixels']==int((coverage>0).sum()) and s['multiple_mask_pixels']==int((coverage>1).sum()) and s['maximum_coverage']==int(coverage.max()) and s['positive_mask_pairs']==sum(z['intersection_pixels']>0 for z in pairs);pf=load(O/'preflight.json');assert pf['raw_vector_pair_checks']==pairwork and pf['raster_work']['edge_checks']==edgework and pf['raster_work']['bbox_pixels']==pixels;im.close();return dict(lines=len(nodes),masks=len(masks),ready_features=len(ready),pixels=pixels,max_feature_difference=maxdiff)
