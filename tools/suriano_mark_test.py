"""Mask all writing outside the sequestered margin mark boxes and compare raster shapes."""
from pathlib import Path
from itertools import product
from collections import Counter
import json
import hashlib
import urllib.request

import cv2
import numpy as np
from PIL import Image

ROOT=Path('literature/raw/SURIANO_NOTES')
STAGES={
    'july':(('098v','099r','106r','106v','108r','109r'), ('100r','100r','104r','104r','104v','105v')),
    'held':(('034v','034v','080r','081r','081r','084r'), ('038r','038r','082r','082v','082v','083r'))}

def load_page(volume,page):
    name=f'{volume}_{page}'
    path=ROOT/(f'page_{page}.jpg' if volume=='02' else f'page_{name}.jpg')
    url=f'https://data.suriano.huygens.knaw.nl/iiif/3/pages%2F{name}.jpg/full/1200,/0/default.jpg'
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url,timeout=20).read())
    return np.asarray(Image.open(path).convert('L')), hashlib.sha256(path.read_bytes()).hexdigest()

def silhouettes(img, number):
    h,w=img.shape
    # Long bands of writing locate the left text column. Gutter ink is excluded.
    binary=(img<148).astype('uint8')
    line_density=cv2.blur(binary.astype('float32'),(49,1))
    region=line_density[int(.22*h):int(.84*h)]
    occupied=(region>.10).mean(axis=0)
    start=next((x for x in range(round(.105*w),round(.40*w)) if
                np.min(occupied[x:x+20])>.13),None)
    if start is None:
        return [], 'column unknown'
    # Isolate ink outside the writing, leaving a small clearance at each edge.
    left=max(round(.047*w),start-round(.14*w))
    right=start-4
    margin=np.zeros_like(binary)
    y0,y1=round(.10*h),round(.91*h)
    margin[y0:y1,left:right]=binary[y0:y1,left:right]
    n,labels,stats,_=cv2.connectedComponentsWithStats(margin,8)
    marks=[]
    for i in range(1,n):
        x,y,bw,bh,area=stats[i]
        if x<=left or x+bw>=right or y<=y0 or y+bh>=y1:
            continue
        if 13<=bw<=100 and 10<=bh<=70 and area>=58 and .55<=bw/bh<=6:
            mark=(labels[y:y+bh,x:x+bw]==i).astype('uint8')
            marks.append((int(y),mark))
    marks.sort(key=lambda a:a[0])
    if len(marks)!=number:
        return [],f'{len(marks)} silhouettes for {number} beginnings'
    return [m for _,m in marks],'complete'

def distance(a,b):
    def norm(m):
        h,w=m.shape
        s=52/max(h,w)
        r=cv2.resize(m, (max(1,round(w*s)),max(1,round(h*s))),interpolation=cv2.INTER_NEAREST)
        out=np.zeros((64,64),'uint8')
        y=(64-r.shape[0])//2
        x=(64-r.shape[1])//2
        out[y:y+r.shape[0],x:x+r.shape[1]]=r
        return out
    a,b=norm(a),norm(b)
    def directed(x,y):
        return float(cv2.distanceTransform(1-y,cv2.DIST_L2,5)[x>0].mean())
    return (directed(a,b)+directed(b,a))/2

def run(stage):
    sides=STAGES[stage]
    volume='02' if stage=='july' else '03'
    kept=[]
    records={}
    for pages in sides:
        here={}
        for p,count in Counter(pages).items():
            im,digest=load_page(volume,p)
            marks,status=silhouettes(im,count)
            records[p]=[digest,status]
            for j in range(count):
                here[(p,j)] = marks[j] if marks else None
        kept.append([here[(p,pages[:i].count(p))] for i,p in enumerate(pages)])
    outcomes=[]
    for i,q in enumerate(kept[0]):
        for pool,exclude in product(('dispatch','both'),(False,True)):
            candidates=[j for j in range(6) if (pool=='both' or (i<2)==(j<2)) and (not exclude or j!=i)]
            # Missing images remain unknown competitors; never promote the sole surviving crop.
            scores=[]
            decision=None
            if q is not None and all(kept[1][j] is not None for j in candidates):
                scores=sorted((distance(q,kept[1][j]),j) for j in candidates)
                if scores[0][0]<=2.4 and (len(scores)==1 or scores[1][0]-scores[0][0]>=.8):
                    decision=scores[0][1]
            outcomes.append(dict(query=i+1,pool=pool,absent=exclude,decision=None if decision is None else decision+1,
                                 scores=scores,correct=decision==i if decision is not None else None))
    return dict(stage=stage,volume=volume,pages=sides,coverage=records,outcomes=outcomes)

if __name__=='__main__':
    import sys
    stage=sys.argv[1]
    result=run(stage)
    Path(f'results/exploratory/20261202_suriano_{stage}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['coverage'])
    print([(r['query'],r['decision']) for r in result['outcomes'] if r['pool']=='dispatch' and not r['absent']])

