"""Exact source polygon geometry and pixel-center masks, with no character semantics."""
from fractions import Fraction as F
from math import ceil
import numpy as np

def parse_points(raw):
 if not isinstance(raw,str) or not raw.strip():raise ValueError('missing source point string')
 tokens=raw.split()
 if any(',' in t for t in tokens):
  if any(t.count(',')!=1 for t in tokens):raise ValueError('mixed/invalid pair syntax')
  points=[tuple(F(v) for v in t.split(',')) for t in tokens];syntax='whitespace x,y pairs'
 else:
  if len(tokens)%2:raise ValueError('odd alternating coordinate count')
  nums=[F(t) for t in tokens];points=list(zip(nums[::2],nums[1::2]));syntax='whitespace alternating x y'
 return points,syntax

def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on_segment(p,a,b):return cross(a,b,p)==0 and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
def segments_intersect(a,b,c,d):
 ca=cross(a,b,c);da=cross(a,b,d);ac=cross(c,d,a);bc=cross(c,d,b)
 if ((ca>0 and da<0) or (ca<0 and da>0)) and ((ac>0 and bc<0) or (ac<0 and bc>0)):return True
 return (ca==0 and on_segment(c,a,b)) or (da==0 and on_segment(d,a,b)) or (ac==0 and on_segment(a,c,d)) or (bc==0 and on_segment(b,c,d))

def polygon_area(points):
 return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1])))/2

def validate_polygon(points):
 if len(points)>1000:raise ValueError('source vertex cap1000 exceeded')
 clean=[];indices=[];removed=[]
 for i,p in enumerate(points):
  if clean and p==clean[-1]:removed.append(i)
  else:clean.append(p);indices.append(i)
 while len(clean)>1 and clean[-1]==clean[0]:clean.pop();removed.append(indices.pop())
 if len(clean)<3 or polygon_area(clean)==0:raise ValueError('degenerate source polygon')
 n=len(clean);edges=list(zip(clean,clean[1:]+clean[:1]))
 for i,(a,b) in enumerate(edges):
  c=clean[(i+2)%n]
  if cross(a,b,c)==0 and (b[0]-a[0])*(c[0]-b[0])+(b[1]-a[1])*(c[1]-b[1])<0:raise ValueError('adjacent backtracking edge')
  for j in range(i+1,n):
   if j==i+1 or (i==0 and j==n-1):continue
   if segments_intersect(a,b,*edges[j]):raise ValueError('self-crossing/touching source polygon')
 xs=[p[0] for p in clean];ys=[p[1] for p in clean]
 return clean,dict(raw_vertices=len(points),computational_vertices=n,zero_or_closing_vertex_indices_omitted_for_geometry=sorted(removed),area_fraction=str(polygon_area(clean)),bbox_fraction=[str(min(xs)),str(min(ys)),str(max(xs)),str(max(ys))])

def closed_point_inside(point,polygon):
 inside=False;x,y=point
 for a,b in zip(polygon,polygon[1:]+polygon[:1]):
  if on_segment(point,a,b):return True
  if (a[1]<=y<b[1]) or (b[1]<=y<a[1]):
   crossing=a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])
   if x<crossing:inside=not inside
 return inside

def polygon_mask(polygon,box):
 x0,y0,x1,y1=box
 if x1<=x0 or y1<=y0:raise ValueError('empty raster box')
 mask=np.zeros((y1-y0,x1-x0),dtype=bool);edges=list(zip(polygon,polygon[1:]+polygon[:1]))
 for y in range(y0,y1):
  center=F(2*y+1,2);crossings=[]
  for a,b in edges:
   if (a[1]<=center<b[1]) or (b[1]<=center<a[1]):crossings.append(a[0]+(center-a[1])*(b[0]-a[0])/(b[1]-a[1]))
  crossings.sort()
  if len(crossings)%2:raise ValueError('odd scanline crossings')
  for left,right in zip(crossings[::2],crossings[1::2]):
   start=max(x0,ceil(left-F(1,2)));end=min(x1,ceil(right-F(1,2)))
   if end>start:mask[y-y0,start-x0:end-x0]=True
 return mask

def overlap_pixels(mask_a,box_a,mask_b,box_b):
 x0=max(box_a[0],box_b[0]);y0=max(box_a[1],box_b[1]);x1=min(box_a[2],box_b[2]);y1=min(box_a[3],box_b[3])
 if x1<=x0 or y1<=y0:return 0
 aa=mask_a[y0-box_a[1]:y1-box_a[1],x0-box_a[0]:x1-box_a[0]];bb=mask_b[y0-box_b[1]:y1-box_b[1],x0-box_b[0]:x1-box_b[0]]
 return int(np.logical_and(aa,bb).sum())

def within_box(points,box):return all(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y in points)
def work_estimate(polygons,boxes):
 return dict(edge_checks=sum(len(p)*(b[3]-b[1]) for p,b in zip(polygons,boxes)),bbox_pixels=sum((b[3]-b[1])*(b[2]-b[0]) for b in boxes),pair_checks=sum(len(p)*(len(p)-1)//2 for p in polygons))