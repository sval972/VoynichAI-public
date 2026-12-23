"""First cipher row only. The margin is inaccessible to the matching functions."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import cv2
import numpy as np
from PIL import Image
from tools.simancas_masked_cells import BASES,VOWELS,GROUPS,thumb,tight,encode

ROOT=Path('cache/dec04-source')


def ink(im):
    gray=np.asarray(im)
    return tight(gray<min(137,np.median(gray)-56))


def training():
    page=Image.open(next(ROOT.glob('ags-*-f1r.jpg'))).convert('L')
    chart=page.crop((375,1800,2700,3780)).resize((1470,1252))
    complete=[];bases=[]
    for name,(xx,y) in zip(BASES,GROUPS):
        for vowel,x in zip(VOWELS,xx):
            bitmap=ink(chart.crop((x-31,y-30,x+31,y+31)))
            complete.append((name.lower()+vowel,thumb(bitmap)))
            feature=encode(bitmap)
            if feature:bases.append((name.lower(),feature[0]))
    page.thumbnail((900,1220))
    for labels,xx,y in [('?bcdefghiklm',[146,207,262,332,394,453,510,575,635,696,751,811],133),
                       ('nopqrstuxyzz',[173,243,308,363,426,483,546,603,673,722,752,805],251)]:
        for value,x in zip(labels,xx,strict=True):
            complete.append((value,thumb(ink(page.crop((x-18,y-17,x+18,y+18))))))
    for value,x,y in [('i',634,158),('e',394,157),('o',242,277),('u',611,278),
                      ('et',236,373),('?',151,376)]:
        complete.append((value,thumb(ink(page.crop((x-16,y-9,x+17,y+10))))))
    for val,x,y in zip('bb cc dd ee ff gg ii ll mm nn pp rr ss tt vv'.split(),
                       [412,448,477,507,542,573,606,641,681,722,759,794,829,431,475],
                       [378]*13+[444,444]):
        complete.append((val,thumb(ink(page.crop((x-13,y-11,x+14,y+12))))))
    return complete,bases


def body_crops():
    src=np.asarray(Image.open(ROOT/'besancon-147.jpg').convert('L'))
    assert src.shape==(3615,2502)
    roi=np.stack([src[(y:=int(326-.025*(x-680)))-31:y+32,x] for x in range(670,2350)],axis=1)
    binary=roi<117;columns=np.flatnonzero(binary.sum(axis=0)>2)
    groups=np.split(columns,np.flatnonzero(np.diff(columns)>18)+1)
    return [(int(g[0]+670),int(g[-1]+670),tight(binary[:,max(0,g[0]-2):g[-1]+3])) for g in groups]


def decision(scores):
    ordered=sorted((min(v),name) for name,v in scores.items())
    (first,name),(second,_)=ordered[:2]
    return name if name!='?' and first<=.16 and second>first*1.08 else None


def classify(crops):
    whole,bases=training();rows=[]
    for left,right,im in crops:
        observed=thumb(im);scores=defaultdict(list)
        for name,v in whole:scores[name].append(float(np.mean((v-observed)**2)))
        atomic=decision(scores)
        h,w=im.shape
        scaled=cv2.resize(im.astype(np.uint8),(max(1,round(.66*w)),max(1,round(.66*h))),interpolation=cv2.INTER_NEAREST)
        feature=encode(scaled)
        if feature and feature[1]:
            for name,v in bases:scores[name+feature[1]].append(float(np.mean((v-feature[0])**2)))
        rows.append(dict(x=[left,right],bitmap=sha256(im.tobytes()).hexdigest(),atomic=atomic,composed=decision(scores)))
    return rows


def main():
    rows=classify(body_crops())
    dest=Path('results/preparation/besancon_body_calls.json')
    content=(json.dumps(rows,indent=2)+'\n').encode()
    if dest.exists():assert dest.read_bytes()==content
    else:dest.write_bytes(content)
    print('committed cipher calls',len(rows),sha256(content).hexdigest())

if __name__=='__main__':main()
