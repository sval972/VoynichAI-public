"""Minimum bottleneck pixel paths; graph connectivity is not pigment truth."""
import heapq
import numpy as np
from src.imaging.exact_tiff_crop import validate_box

def validate_cost(cost):
    a=np.asarray(cost)
    if a.ndim!=2 or not np.issubdtype(a.dtype,np.integer) or min(a.shape)<1 or a.size>262144 or a.min()<0 or a.max()>65535:raise ValueError('Bounded nonempty integer cost plane in0..65535 required')
    return a

def darkest_seed(cost,box):
    a=validate_cost(cost);h,w=a.shape;x0,y0,x1,y1=validate_box(box,w,h);crop=a[y0:y1,x0:x1];index=int(np.argmin(crop));dy,dx=divmod(index,x1-x0)
    return dict(point=[x0+dx,y0+dy],cost=int(a[y0+dy,x0+dx]),tie_rule='FIRST_ROW_MAJOR_MINIMUM',selection_box=list(box))

def minimax_path(cost,start,end,connectivity=4):
    a=validate_cost(cost);h,w=a.shape
    if connectivity not in [4,8]:raise ValueError('Literal four/eight adjacency required')
    for p in [start,end]:
        if len(p)!=2 or any(type(v) is not int for v in p) or not (0<=p[0]<w and 0<=p[1]<h):raise ValueError('Integer in-frame pixel points required')
    values=a.ravel().tolist();origin=start[1]*w+start[0];target=end[1]*w+end[0];distance=[65536]*len(values);parents=[-1]*len(values);distance[origin]=values[origin];heap=[(distance[origin],origin)];settled=set()
    offsets=sorted((dx,dy) for dy in [-1,0,1] for dx in [-1,0,1] if (dx or dy) and (connectivity==8 or abs(dx)+abs(dy)==1))
    while heap:
        value,node=heapq.heappop(heap)
        if node in settled or value!=distance[node]:continue
        settled.add(node)
        if node==target:break
        y,x=divmod(node,w)
        for dx,dy in offsets:
            nx,ny=x+dx,y+dy
            if not (0<=nx<w and 0<=ny<h):continue
            other=ny*w+nx;candidate=max(value,values[other])
            if candidate<distance[other]:distance[other]=candidate;parents[other]=node;heapq.heappush(heap,(candidate,other))
    assert target in settled;path=[];node=target
    while node!=-1:
        y,x=divmod(node,w);path.append([x,y]);node=parents[node]
        if len(path)>len(values):raise AssertionError('Parent cycle')
    path.reverse();assert path[0]==list(start) and path[-1]==list(end)
    return dict(bottleneck=distance[target],path=path,connectivity=connectivity,settled_pixels=len(settled),tie_rule='STRICT_IMPROVEMENT_WITH_COST_THEN_ROW_MAJOR_HEAP; NO_SHORTEST_PATH_CLAIM',not_a_traced_stroke_or_pigment_classification=True)
