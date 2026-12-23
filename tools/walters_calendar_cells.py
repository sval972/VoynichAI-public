"""Admission measurement on the exposed Walters Sunday-letter wheel.

The red cross fixes 1501 and the direction is clockwise. Red points separate
the 28 outer entries. Extract black ink independently between those points,
then compare the seven inner leap marks with calendar-defined outer stations.
"""
from hashlib import sha256

import cv2
import numpy as np

from tools.radial_calendar_aliases import first_sunday
from tools.radial_marker_precision import IMAGE, red_groups
from tools.radial_reference_bounds import angular_bounds, index_intervals


def angles(x, y, center):
    return np.degrees(np.arctan2(y-center[1], x-center[0])) % 360


def reference_groups(image, band, darkness):
    blue, green, red = cv2.split(image.astype(np.int16))
    y, x = np.indices(red.shape)
    radius = np.hypot(x-500, y-780)
    dots = (radius>382) & (radius<472) & (red-green>48) & (red-blue>48)
    n, _, stats, centers = cv2.connectedComponentsWithStats(dots.astype(np.uint8))
    ids = [i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>15]
    if len(ids)!=28:
        raise ValueError("Expected 27 separator points and the dated cross")
    crosses = [i for i in ids if stats[i,cv2.CC_STAT_AREA]>600]
    if len(crosses)!=1:
        raise ValueError("No unique start cross")
    origin = angles(*centers[crosses[0]], (500,780))
    ids.sort(key=lambda i:(angles(*centers[i], (500,780))-origin)%360)
    starts = (angles(*centers[ids].T, (500,780))-origin)%360
    radii = np.hypot(centers[ids,0]-500, centers[ids,1]-780)
    phase = (angles(x,y,(500,780))-origin)%360
    local_radius = np.interp(phase, np.r_[starts,360], np.r_[radii,radii[0]])
    mask = (np.abs(radius-local_radius)<=band) & (green<darkness) & (red-green<15)
    groups = []
    for i,(start, stop) in enumerate(zip(starts, np.r_[starts[1:],360])):
        yy,xx = np.nonzero(mask & (phase>=start) & (phase<stop))
        if len(xx)<60:
            # With too little surviving ink, grant the entire delimiter interval.
            groups.append((centers[ids[i]], centers[ids[(i+1)%28]], True))
        else:
            groups.append((xx,yy,False))
    return groups


def ink_centers(groups, center, extent):
    result = []
    for x,y,unresolved in groups:
        if unresolved:
            result.append(angles(*(y if extent else x),center))
            continue
        angle = angles(x,y,center)
        mean = np.degrees(np.angle(np.mean(np.exp(1j*np.radians(angle)))))%360
        delta = (angle-mean+180)%360-180
        result.append(mean+(np.mean(np.percentile(delta,[0.5,99.5])) if extent else 0))
    return np.array(result)


def envelope(scenarios):
    base = np.degrees(np.unwrap(np.radians(scenarios[0])))
    offsets = (np.array(scenarios)-base+180)%360-180
    return list(zip(base+np.min(offsets,axis=0),base+np.max(offsets,axis=0)))


def inputs(image):
    outer = [reference_groups(image,band,darkness) for band in (16,21,26)
             for darkness in (85,110,130)]
    inner = [[(x,y,False) for x,y in red_groups(image,t)] for t in (32,45,60,75)]
    # Seven red labels read clockwise starting below the rightmost extremity
    # of the ring: a, c, e, g, b, d, f. These are readings from the exposed
    # photograph, independent of their measured angles relative to outer ink.
    centers = [(500,780),(492,780),(508,780),(500,772),(500,788)]
    def intervals(groups):
        return envelope([ink_centers(g,c,e) for g in groups for c in centers for e in (False,True)])
    return index_intervals(intervals(outer)),intervals(inner)


def scores(index, observations, shift, grace, keyed):
    tags = "acegbdf"
    first = [first_sunday(y) for y in range(1501,1529)]
    bounds = []
    for label, mark in zip(tags,observations):
        expected = (ord(label)-ord('a')+1)%7
        instances = [i for i,val in enumerate(first) if val==expected and
                     (not keyed or (1501+i)%4==0)]
        if len(instances)!=(1 if keyed else 4):
            raise ValueError("Calendar identity is inconsistent")
        bounds.append(angular_bounds(index,{(i+shift)%28 for i in instances},mark,grace))
    return tuple(map(sum,zip(*bounds)))


def main():
    image = cv2.imread(str(IMAGE))
    print("historical image SHA-256", sha256(IMAGE.read_bytes()).hexdigest())
    index, marks = inputs(image)
    for name,rows in (("index",index),("inner",marks)):
        print(name,len(rows),"largest sensitivity envelope, degrees", max(b-a for a,b in rows))
    for keyed in (True,False):
        for grace in (0,1):
            print("keyed year" if keyed else "matching letter","neighbor grace",grace,
                  [scores(index,marks,s,grace,keyed) for s in range(28)])


if __name__=="__main__":
    main()
