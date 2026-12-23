"""Within-band angular localization on the red marks of Walters W.426 f19r."""
import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT/"literature/raw/MARGIN_COLUMN/W426_000045_sap.jpg"
COMPASS = ROOT/"literature/raw/WIND_COMPASS/philippicluverii00clve_4_n35.jpg"


def red_groups(rgb, threshold):
    blue, green, red = (v.astype(np.int16) for v in cv2.split(rgb))
    y, x = np.indices(red.shape)
    radius = np.hypot(x - 500, y - 780)
    mask = (red - green > threshold) & (red - blue > threshold) & (radius > 285) & (radius < 379)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    keep = np.flatnonzero(stats[1:,cv2.CC_STAT_AREA] >= 15) + 1
    y, x = np.nonzero(np.isin(labels, keep))
    angle = np.degrees(np.arctan2(y-780, x-500)) % 360
    order = angle.argsort()
    angle = angle[order]
    gaps = np.flatnonzero(np.diff(np.r_[angle,angle[0]+360]) > 20)
    if len(gaps) != 7:
        raise ValueError("Could not isolate the seven documented red marks")
    start = (gaps[-1]+1) % len(angle)
    order = np.roll(order,-start)
    clockwise_steps = np.diff(np.roll(angle,-start)) % 360
    groups = np.split(order,np.flatnonzero(clockwise_steps > 20)+1)
    return [(x[g],y[g]) for g in groups]


def localization(groups,cx=500,cy=780):
    result = []
    for x,y in groups:
        angles = np.arctan2(y-cy,x-cx)
        origin = np.angle(np.exp(1j*angles).mean())
        degrees = np.degrees(np.angle(np.exp(1j*(angles-origin))))
        lo,hi = np.percentile(degrees,[0.5,99.5])
        result.append((np.degrees(origin)%360,(lo+hi)/2,hi-lo))
    return np.array(result)


def cluver_possible_separation():
    if sha256(COMPASS.read_bytes()).hexdigest()!="fd149ec93e2bbd43e5f176d41ec1b96eac4981b4eeffe0684c4d1a74a457f182":
        raise ValueError("Wrong reference plate")
    plate = cv2.imread(str(COMPASS),cv2.IMREAD_GRAYSCALE)
    distances = []
    for threshold in (70,85,100):
        image = (plate[780:2690,410:2350]<threshold).astype(np.uint8)
        _, labels, stats, _ = cv2.connectedComponentsWithStats(image,connectivity=8)
        y,x = np.nonzero(labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]))
        for dx,dy in ((0,0),(8,0),(-8,0),(0,8),(0,-8)):
            h,v = x+410-(1390+dx), y+780-(1748+dy)
            angle = np.degrees(np.arctan2(h,-v)) % 360
            radius = np.hypot(h,v)
            slots = np.rint((angle+1.75)/11.25).astype(int) % 32
            offsets = []
            for k in range(32):
                mask = slots==k
                farthest = radius[mask].max()
                if 1 <= k%8 <= 6 and farthest < 650:
                    raise ValueError("Incomplete interior ray")
                tip = mask & (radius>=farthest-8)
                offsets.append(np.median((angle[tip]-k*11.25+180)%360-180))
            offsets = np.array(offsets)
            residual = offsets-(np.roll(offsets,1)+np.roll(offsets,-1))/2
            # Adjacent anchors are ordinary rays and occupy full measured spokes.
            quarters = residual.reshape(4,8)[:,2:6]
            distances.append({(i,j):float(np.abs(quarters[i]-quarters[j]).max())
                              for i,j in combinations(range(4),2)})
    worst = {pair:max(s[pair] for s in distances) for pair in distances[0]}
    return dict(quarter_pairs=len(worst),scenarios=len(distances),interior_phases=4,
                closest_pair_maximum_difference=min(worst.values()),
                max_difference=max(worst.values()))


def main():
    image = cv2.imread(str(IMAGE))
    if image is None or image.shape[:2] != (1800,1290):
        raise ValueError("Expected original recto color scan")
    records = [localization(red_groups(image,t)) for t in (32,45,60,75)]
    centroids = np.stack([r[:,0] for r in records])
    # All seven marks are fixed in the same sorted group order across thresholds.
    if np.any(np.abs(centroids - centroids[0]) > 10):
        raise ValueError("Inconsistent cluster indexing")
    summaries = dict(groups=7, thresholds=[32,45,60,75],
                     largest_centroid_spread=float(np.ptp(centroids,axis=0).max()),
                     largest_mass_to_extent_center=float(max(abs(r[:,1]).max() for r in records)),
                     extent_width_range=[float(min(r[:,2].min() for r in records)),
                                         float(max(r[:,2].max() for r in records))])
    print(json.dumps(dict(red_mark_localization=summaries,compass_reference=cluver_possible_separation()),indent=2))


if __name__ == "__main__":
    main()
