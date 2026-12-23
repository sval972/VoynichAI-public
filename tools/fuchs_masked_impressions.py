"""Prepare opaque discovery art crops; match using image bytes only."""
import argparse
import hashlib
import json
import secrets
from pathlib import Path

import cv2
import numpy as np

from fuchs_discovery_layout import FILES

ROOT = Path("results/preparation/20261203_fuchs_caption")
LATIN = [710,711,715,716,719,721,724,727,728,730,731,732,734,735,736,739,741,742,743,744,746,747,750]
GERMAN = [443,444,447,448,450,452,454,456,457,459,460,461,462,464,465,466,468,470,471,472,473,475,476,477,479]


def prepare():
    keys = {}
    for base, pages, side in [(543000,LATIN,"a"),(529000,GERMAN,"b")]:
        folder = FILES / "opaque" / side
        folder.mkdir(parents=True, exist_ok=True)
        for tail in pages:
            number = base + tail
            opaque = secrets.token_hex(10)
            raw = cv2.imread(str(FILES / f"{number}.jpg"), cv2.IMREAD_GRAYSCALE)
            h, w = raw.shape
            # Interior canopy only, above every caption and below running headers.
            crop = raw[int(h*.17):int(h*.46), int(w*.26):int(w*.71)]
            local = cv2.GaussianBlur(crop,(0,0),6)
            ink = (local.astype(int)-crop > 27)
            image = np.where(ink,0,255).astype(np.uint8)
            dest = folder / (opaque+".png")
            cv2.imwrite(str(dest), image)
            keys[opaque] = {"canvas":number, "sha256":hashlib.sha256(dest.read_bytes()).hexdigest()}
    (FILES/"custody.json").write_text(json.dumps(keys,sort_keys=True,indent=2))


def calculate(folder):
    # Never read the map, source scans, chapters or printed words here.
    cv2.setNumThreads(1)
    cv2.setRNGSeed(431)
    sift = cv2.SIFT_create(nfeatures=1500)
    def features(side):
        result = {}
        for f in sorted((folder/side).glob("*.png")):
            keypoints, desc = sift.detectAndCompute(cv2.imread(str(f),0), None)
            result[f.stem] = (np.float32([k.pt for k in keypoints]),desc)
        return result
    lhs, rhs = features("a"), features("b")
    matcher = cv2.BFMatcher()
    scores = {}
    for src,(pts,desc) in lhs.items():
        rows = {}
        for trg,(other,od) in rhs.items():
            if desc is None or od is None or min(len(desc),len(od)) < 4:
                rows[trg] = [0,0,0]
                continue
            pairs = [a for a,b in matcher.knnMatch(desc,od,k=2) if a.distance < .78*b.distance]
            if len(pairs)<4:
                rows[trg] = [0,0,0]
                continue
            xs = np.float32([pts[p.queryIdx] for p in pairs])
            ys = np.float32([other[p.trainIdx] for p in pairs])
            matrix, mask = cv2.estimateAffinePartial2D(xs,ys,method=cv2.RANSAC,ransacReprojThreshold=3)
            if matrix is None or mask is None:
                rows[trg] = [0,0,0]
                continue
            keep = mask.ravel().astype(bool)
            # Count distinct physical positions, not multiple SIFT orientations.
            cells = {(int(x)//8,int(y)//8) for x,y in xs[keep]}
            span=np.ptp(xs[keep],axis=0)
            valid = len(cells)>=8 and np.min(span)>=35
            rows[trg] = [len(cells) if valid else 0,len(cells),[round(float(s),1) for s in span]]
        scores[src] = rows
    out = ROOT/"locked_image_scores.json"
    with out.open("x") as f:
        json.dump(scores,f,indent=1,sort_keys=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("mode",choices=["prepare","score"])
    cli.add_argument("--folder",type=Path,default=FILES/"opaque")
    opts=cli.parse_args()
    if opts.mode=="score":
        calculate(opts.folder)
    else:
        if (FILES/"custody.json").exists():
            raise SystemExit("Already prepared")
        prepare()
