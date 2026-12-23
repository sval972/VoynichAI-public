"""Species-level, open-set calibration on held physical specimens and paired outline views."""
from collections import Counter,defaultdict
from io import BytesIO
from pathlib import Path
import re
from statistics import mean
from zipfile import ZipFile

import cv2
import numpy as np
from PIL import Image,ImageDraw

from src.statistics.campaign_generators import ROOT,check
from tools.campaign_known_book import save

ARCHIVE=ROOT/"data/raw/E2360_leaf/leaf.zip"


def feature(image):
    rgb=np.asarray(image.convert("RGB").resize(
        tuple(max(1,round(400*n/max(image.size))) for n in image.size),Image.Resampling.BILINEAR))
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(float)
    border=np.concatenate((lab[0],lab[-1],lab[:,0],lab[:,-1]))
    distance=np.minimum(255,np.linalg.norm(lab-np.median(border,axis=0),axis=2)).astype("uint8")
    threshold,_=cv2.threshold(distance,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    mask=(distance>max(16,threshold)).astype("uint8")
    contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    best=max(contours,key=cv2.contourArea)
    area=cv2.contourArea(best)
    if not .01<=area/mask.size<=.85 or area<.6*sum(map(cv2.contourArea,contours)):
        return None
    a,b=cv2.minAreaRect(best)[1]
    hull=cv2.contourArea(cv2.convexHull(best))
    perimeter=cv2.arcLength(best,True)
    hu=-np.log10(np.maximum(1e-30,np.abs(cv2.HuMoments(cv2.moments(best)).flatten())))
    return [*map(float,hu),min(a,b)/max(a,b),area/hull,4*np.pi*area/perimeter**2,area/(a*b)]


def line_drawing(image):
    mask=np.array(image.convert("L"))
    if np.median(np.concatenate((mask[0],mask[-1],mask[:,0],mask[:,-1])))>127:
        mask=255-mask
    contours,_=cv2.findContours((mask>127).astype("uint8"),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    style=np.full(mask.shape,246,dtype="uint8")
    cv2.drawContours(style,contours,-1,30,3)
    return Image.fromarray(style)


class ShapeModel:
    def __init__(self,rows):
        self.ids=np.array([r["class"] for r in rows if r["feature"] is not None])
        f=np.array([r["feature"] for r in rows if r["feature"] is not None])
        self.median=np.median(f,axis=0)
        self.scale=np.maximum(.05,np.percentile(f,75,axis=0)-np.percentile(f,25,axis=0))
        self.training=(f-self.median)/self.scale

    def nearest(self,features):
        if features is None:
            return {}
        vec=(np.array(features)-self.median)/self.scale
        distances=np.minimum(6,np.abs(vec-self.training)).mean(axis=1)
        ranked=sorted((float(np.min(distances[self.ids==id_])),int(id_)) for id_ in set(self.ids))
        return dict(first_class=ranked[0][1],distance=ranked[0][0],gap=ranked[1][0]-ranked[0][0])


def controls():
    for i in range(4):
        im=Image.new("RGB",(250+20*i,300),[(255,255,255),(240,230,205),(218,226,200),(200,150,155)][i])
        yield "blank"+str(i),im.copy()
        d=ImageDraw.Draw(im)
        for k in range(6+i):
            d.text((8,15+k*(30-i)),"folio herbarum radix in aqua",fill=(50,40,35),font_size=13+i)
        yield "text"+str(i),im


def summarize(rows):
    classes=defaultdict(list)
    for r in rows:
        classes[r["class"]].append(r)
    acc=mean(mean(v["decision"]==c for v in recs) for c,recs in classes.items()) if classes else None
    accepted=[r for r in rows if r["decision"] is not None]
    return dict(total=len(rows),classes=len(classes),accepted=len(accepted),refusals=len(rows)-len(accepted),
                macro_correct=acc,conditional_accuracy=mean(r["decision"]==r["class"] for r in accepted) if accepted else None,
                acceptance_fraction=len(accepted)/len(rows) if rows else None,
                confusion={str(c):dict(Counter(str(r["decision"]) for r in recs)) for c,recs in classes.items()})


def main():
    cv2.setNumThreads(1)
    check(ARCHIVE,"9d951760ac7609f5e824b2d996d8f1ab09d06febb67653a2abb84065ee379522")
    records=[]
    with ZipFile(ARCHIVE) as archive:
        for name in sorted(archive.namelist()):
            if not name.lower().endswith((".jpg",".tiff")):
                continue
            m=re.search(r"_C(\d+)_EX(\d+)(?:_B)?\.",name,re.I)
            c,i=map(int,m.groups())
            view="RGB" if name.startswith("RGB/") else "outline"
            absent=c%4==0
            role=("absent" if i%2==0 else "unused") if absent else ("train" if i%2 else "band" if i%4==2 else "test")
            if role=="unused" or view=="outline" and role in {"train","band"}:
                continue
            with Image.open(BytesIO(archive.read(name))) as im:
                vec=feature(im if view=="RGB" else line_drawing(im))
            records.append(dict(file=name,view=view,role=role,**{"class":c},specimen=i,feature=vec))
    identities=[(r["view"],r["class"],r["specimen"]) for r in records]
    if len(identities)!=len(set(identities)):
        raise ValueError("Duplicate specimen/view")
    model=ShapeModel([r for r in records if r["role"]=="train"])
    for r in records:
        if r["role"]!="train":
            r.update(model.nearest(r["feature"]))
    band=[r for r in records if r["role"]=="band" and r.get("first_class")==r["class"]]
    max_distance=float(np.percentile([r["distance"] for r in band],90)) if band else -1
    min_gap=float(np.percentile([r["gap"] for r in band],10)) if band else None
    def decide(r):
        return r["first_class"] if r.get("distance",float("inf"))<=max_distance and r["gap"]>=min_gap else None
    for r in records:
        if r["role"]!="train":
            r["decision"]=decide(r)
    negatives={name:decide(model.nearest(feature(im))) for name,im in controls()}
    metrics={v:{role:summarize([r for r in records if r["role"]==role and r["view"]==v])
                for role in ("absent","test")} for v in ("RGB","outline")}
    passed=all(m["test"]["macro_correct"]>=.75 and m["absent"]["acceptance_fraction"]<=.10
               for m in metrics.values()) and all(v is None for v in negatives.values())
    result=dict(passed=passed,metrics=metrics,negative_controls=negatives,calibration_correct=len(band),
                max_distance=max_distance,min_gap=min_gap,opencv=cv2.__version__,cases=records)
    save(ROOT/"results/E2360/specimen_calibration.json",result)
    for v,tests in metrics.items():
        print(v,{k:(m["total"],m["accepted"],m["macro_correct"],m["acceptance_fraction"]) for k,m in tests.items()})
    print("non-leaf controls",negatives,"passed",passed)


if __name__=="__main__":
    main()
