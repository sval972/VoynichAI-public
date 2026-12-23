"""Conservative geometry for a circular index. Inputs are angles, never transcriptions.

Reference centers are listed clockwise, unwrapped within one turn. Their intervals
include measurement error. A None mark may be anywhere between its known neighbors.
Each observation has its own uncertainty. Bounds allow every mark and center to move
adversely, so a count of possible matches is an upper bound on any single layout.
"""
from math import asin, ceil, degrees, floor, isfinite


def center_error(radius, ink_radius, origin_radius):
    """Angular half-width in degrees for a measured center with disk-bounded errors."""
    if not all(isfinite(x) and x>=0 for x in (radius,ink_radius,origin_radius)):
        raise ValueError("Expected finite nonnegative radii")
    if radius <= ink_radius + origin_radius:
        return 180.0
    return degrees(asin((ink_radius+origin_radius)/radius))


def index_intervals(rows):
    n = len(rows)
    known = [(i,r) for i,r in enumerate(rows) if r is not None]
    if n<3 or len(known)<2:
        raise ValueError("Need an oriented index with at least two measured centers")
    for _,(lo,hi) in known:
        if not all(map(isfinite,(lo,hi))) or not 0<=hi-lo<360:
            raise ValueError("Invalid unwrapped reference interval")
    # Verify existence of a nondecreasing representative within every interval
    # including the wrap. Infeasible input cannot give a manuscript exclusion.
    for i,(_,a) in enumerate(known):
        for j,(_,b) in enumerate(known):
            if a[0] > b[1]+(360 if j<i else 0):
                raise ValueError("Reference intervals incompatible with the circular order")
    ids = [i for i,_ in known]
    out = list(rows)
    for i,r in enumerate(rows):
        if r is None:
            prev = max((k for k in ids if k<i),default=ids[-1]-n)
            nxt = min((k for k in ids if k>i),default=ids[0]+n)
            out[i] = (rows[prev%n][0]+360*(prev//n),rows[nxt%n][1]+360*(nxt//n))
    return out


def angular_bounds(index, matching, observation, grace=0):
    """Guaranteed/possible membership of the nearest station in a known set.

    grace=1 also accepts either immediate neighbor. Closed cells grant boundary ties
    in the permissive upper bound. Guaranteed membership uses strict interiors.
    """
    n = len(index)
    if not matching or any(i<0 or i>=n for i in matching) or not 0<=2*grace+1<n:
        raise ValueError("Invalid station set or neighbor allowance")
    if observation is None:
        return False,True
    a,b = observation
    if not all(map(isfinite,(a,b))) or not 0<=b-a<=360:
        raise ValueError("Invalid unwrapped observation")
    def at(k):
        lo,hi = index[k%n]
        return lo+360*(k//n),hi+360*(k//n)
    sure,maybe = False,False
    for k in matching:
        l0,l1=at(k-grace-1),at(k-grace)
        r0,r1=at(k+grace),at(k+grace+1)
        left = tuple((s+t)/2 for s,t in zip(l0,l1))
        right = tuple((s+t)/2 for s,t in zip(r0,r1))
        # Any translated copy [a+360t,b+360t] intersects the widest cell.
        # Favor compatibility at floating-point boundaries (one nanodegree).
        padding = 1e-9
        first = ceil((left[0]-b-padding)/360)
        last = floor((right[1]-a+padding)/360)
        maybe |= first<=last
        for turn in range(first,last+1):
            sure |= left[1]+padding < a+360*turn and b+360*turn < right[0]-padding
    return sure,maybe
