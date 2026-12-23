"""Secondary diagnostic: same frozen mask distance, now with independently addressed mark centers."""
import hashlib
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from tools.suriano_mark_test import distance, load_page

ROOT=Path('results/exploratory')
SIDES={'letter':('209r','209v','209v','212r','268v','271r'),
       'decoding':('210r','210r','210r','210v','269r','269r')}
def extract(img,point):
    if point is None:
        return None
    x,y=point
    roi=img[y-65:y+66,x-72:x+73]
    if roi.shape!=(131,145):
        return None
    n,labels,stats,cents=cv2.connectedComponentsWithStats((roi<148).astype('uint8'),8)
    # Same dimension and ink requirements as the margin locator. Aim at center of the
    # bounding rectangle, never choose a component by appearance in another image.
    options=[]
    for i in range(1,n):
        xx,yy,w,h,area=map(int,stats[i])
        if xx==0 or yy==0 or xx+w>=145 or yy+h>=131:
            continue
        r2=(xx+(w-1)/2-72)**2+(yy+(h-1)/2-65)**2
        if 13<=w<=100 and 10<=h<=70 and area>=58 and .55<=w/h<=6 and r2<=20**2:
            options.append((r2,(labels[yy:yy+h,xx:xx+w]==i).astype('uint8')))
    if len(options)!=1:
        return None
    return options[0][1]

def build(side):
    p=ROOT/f'20261202_suriano_centers_{side}.json'
    centers=json.loads(p.read_bytes())
    assert len(centers)==6
    marks=[]
    for face,point in zip(SIDES[side],centers,strict=True):
        im,_=load_page('04',face)
        marks.append(extract(im,point))
    return marks

def score():
    left,right=build('letter'),build('decoding')
    results=[]
    for i,a in enumerate(left):
        for pool in ('same_dispatch','all'):
            for absent in (False,True):
                opts=[j for j in range(6) if (i<4)==(j<4) or pool=='all']
                if absent:
                    opts.remove(i)
                # Hash-order presentation; storage ordering carries no information for the distance function.
                opts.sort(key=lambda j:hashlib.sha256(f'filza4-present-{j}'.encode()).digest())
                values=[]
                pick=None
                if a is not None and all(right[j] is not None for j in opts):
                    values=sorted((distance(a,right[j]),j) for j in opts)
                    if values[0][0]<=2.4 and (len(values)==1 or values[1][0]-values[0][0]>=.8):
                        pick=values[0][1]
                results.append({'query':i+1,'pool':pool,'absent':absent,'pick':pick+1 if pick is not None else None,'distances':values})
    return {'sides':SIDES,'extractable':[[m is not None for m in side] for side in (left,right)],'results':results}

if __name__=='__main__':
    if sys.argv[1]=='score':
        report=score()
        (ROOT/'20261202_suriano_located_result.json').write_text(json.dumps(report,indent=2)+'\n')
        print(report['extractable'],[(r['query'],r['pick']) for r in report['results'] if r['pool']=='same_dispatch' and not r['absent']])
    else:
        print([x is not None for x in build(sys.argv[1])])

