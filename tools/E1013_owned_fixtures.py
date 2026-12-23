from itertools import combinations
import hashlib
from tools import E1013_io as io
from tools.E1011_parser_A import parse
def positive():
 corners={(0,0),(0,4),(4,0),(4,4)};inside=[(x,y) for y in range(1,4) for x in range(1,4)];seen=set();masks=[]
 for subset in combinations(inside,4):
  points=corners|set(subset);orbit=[]
  for d in range(8):
   result=[]
   for x,y in points:
    if d&1:x,y=y,x
    if d&2:x=4-x
    if d&4:y=4-y
    result.append((x,y))
   orbit.append(tuple(sorted(result)))
  signature=min(orbit)
  if signature not in seen:seen.add(signature);masks.append(points)
  if len(masks)==8:break
 assert len(masks)==8
 trajectories=[[[[x,1],[y,1]] for x,y in sorted(mask)] for mask in masks];images=[(5,5,bytes(0 if (x,y) in mask else 1 for y in range(5) for x in range(5))) for mask in masks];return trajectories,images
def config(root):
 io.local(root).mkdir(parents=True,exist_ok=False);inputs={};body=b'START\n0,0,0\n2,2,1\nBREAK\n';parsed=parse(body);plane=bytes([0,1,0,1,0,1,0,1,0])
 for role in ['A','B']:
  samples=[];pixels=[];trajectories=[]
  for ordinal in range(8):
   p=root+'/'+role+'_'+str(ordinal)+'_plane.bin';io.local(p).open('xb').write(plane);samples.append(dict(ordinal=ordinal,path=p,bytes=9,SHA256=io.sha(p),width=3,height=3));pixels.append(dict(ordinal=ordinal,condition=True,width=3,height=3,zeros=5,ones=4,plane_SHA256=io.sha(p),plane_bytes=9));trajectories.append(dict(ordinal=ordinal,source_SHA256=hashlib.sha256(body).hexdigest(),source_bytes=len(body),parse=parsed))
  t=root+'/'+role+'_trajectory.jsonl';p=root+'/'+role+'_pixels.jsonl';io.local(t).open('xb').write(b''.join(io.canonical(r) for r in trajectories));io.local(p).open('xb').write(b''.join(io.canonical(r) for r in pixels));inputs[role]=dict(trajectories=dict(path=t,bytes=io.local(t).stat().st_size,SHA256=io.sha(t)),pixel_ledger=dict(path=p,bytes=io.local(p).stat().st_size,SHA256=io.sha(p)),samples=samples)
 return dict(inputs=inputs)
