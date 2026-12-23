"""Row-interval connectivity and byte regex; no production OpenCV/component code."""
import re
import numpy as np


def edge_zero_by_intervals(rgb):
    h,w,_=rgb.shape;parents=[];edge=[];rows=[];previous=[]
    def root(k):
        while parents[k]!=k:parents[k]=parents[parents[k]];k=parents[k]
        return k
    def union(a,b):
        ra,rb=root(a),root(b)
        if ra!=rb:parents[rb]=ra;edge[ra]=edge[ra] or edge[rb]
    for y in range(h):
        zero=(rgb[y,:,0]==0)&(rgb[y,:,1]==0)&(rgb[y,:,2]==0)
        intervals=[]
        for match in re.finditer(b'\x01+',zero.tobytes()):
            a,b=match.span();k=len(parents);parents.append(k);edge.append(y in [0,h-1] or a==0 or b==w);intervals.append((a,b,k))
        pi=0
        for a,b,k in intervals:
            while pi<len(previous) and previous[pi][1]<=a:pi+=1
            j=pi
            while j<len(previous) and previous[j][0]<b:
                if previous[j][1]>a:union(k,previous[j][2])
                j+=1
        rows.append(intervals);previous=intervals
    result=np.zeros((h,w),bool)
    for y,intervals in enumerate(rows):
        for a,b,k in intervals:
            if edge[root(k)]:result[y,a:b]=True
    return result


def run_regex(mask):
    best=dict(length=0,row=None,start=None,end_exclusive=None)
    for y,row in enumerate(mask):
        for match in re.finditer(b'\x01+',row.tobytes()):
            a,b=match.span()
            if b-a>best['length']:best=dict(length=b-a,row=y,start=a,end_exclusive=b)
    return best
