"""Generated two-line raster. Only the composite pixels and peripheral guides reach measurement."""
import json
from collections import deque
from pathlib import Path
from statistics import median


def blob(pixels, seed):
    if seed not in pixels:
        return set()
    found={seed}
    visit=deque([seed])
    while visit:
        x,y=visit.popleft()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            n=x+dx,y+dy
            if n in pixels and n not in found:
                found.add(n)
                visit.append(n)
    return found


def scene(leaf, row, effect, collision=False):
    slope=(-1,0,1)[(leaf+row)%3]/40
    upper=lambda x:30+leaf%4+round(x*slope)
    lower=lambda x:upper(x)+34+leaf%3
    xs=(30,70) if row%2==0 else (70,30)
    ink=set()
    for x in (10,90,*xs,*(x+12 for x in xs)):
        u,l=upper(x),lower(x)
        for base in (u,l):
            ink.update((xx,yy) for xx in range(x-3,x+4) for yy in range(base-3,base+1))
    # Independent lateral ink supplies baseline and scale guides.
    for j,x in enumerate(xs):
        enc=(3,13)[j]
        height=10+leaf%3+row%2+(6 if effect and not j else 0)
        if collision and not j:
            height=lower(x)-upper(x)-enc
        ink.update((x,y) for y in range(upper(x),upper(x)+enc+1))
        ink.update((x,y) for y in range(lower(x)-height,lower(x)+1))
        # Matched translated upper windows, balanced independently of planted height.
        foil=x+12
        foil_depth=(3,13)[(j+row)%2]
        ink.update((foil,y) for y in range(upper(foil),upper(foil)+foil_depth+1))
    return ink,xs


def estimate(ink,x):
    # In a real mask the flanks must be independently assigned ordinary baseline ink.
    def reference(lo,hi):
        edges=[max(y for xx,y in ink if xx==a and lo<=y<=hi) for a in (10,90)]
        return round(edges[0]+(x-10)*(edges[1]-edges[0])/80)
    upper,lower=reference(20,40),reference(57,80)
    footprint={p for p in ink if x-4<=p[0]<=x+4}
    def seeded(base):
        seed=next(((x,base+offset) for offset in (0,-1,1) if (x,base+offset) in footprint),None)
        return blob(footprint,seed)
    up,down=seeded(upper),seeded(lower)
    if not up or not down or up & down:
        return None
    # Separate phase masks: predictor receives only upper-assigned ink, height only lower.
    # Snap predicted baseline to flanking ordinary body pixels within one pixel of
    # its guide. Neither the target top nor the upper descender can select it.
    baseline=median(max(y for dx,y in footprint if dx==x+offset and abs(y-lower)<=1)
                    for offset in (-3,3))
    space=baseline-max(y for _,y in up)
    height=baseline-min(y for _,y in down)
    return space,height


def run():
    out={}
    for effect in (False,True):
        contrasts=[]
        room_contrasts=[]
        products=[]
        translated_products=[]
        for leaf in range(12):
            differences=[]
            for row in range(4):
                ink,xs=scene(leaf,row,effect)
                first,shifted=[estimate(ink,x) for x in xs]
                room_contrasts.append(first[0]-shifted[0])
                height_difference=first[1]-shifted[1]
                differences.append(height_difference)
                actual_difference=first[0]-shifted[0]
                foil_difference=estimate(ink,xs[0]+12)[0]-estimate(ink,xs[1]+12)[0]
                products.append(actual_difference*height_difference)
                translated_products.append(foil_difference*height_difference)
                assert first[0]>shifted[0]
            contrasts.append(median(differences))
        out["planted" if effect else "null"]=dict(leaf_medians=contrasts,rows=48,
                min_room_contrast=min(room_contrasts),max_room_contrast=max(room_contrasts),
                mean_actual_product=sum(products)/len(products),
                mean_translated_product=sum(translated_products)/len(translated_products))
    for leaf in range(12):
        for row in range(4):
            a,xs=scene(leaf,row,False)
            b,_=scene(leaf,row,True)
            assert all(estimate(a,x)[0]==estimate(b,x)[0] for x in xs)
            collision,_=scene(leaf,row,True,True)
            assert estimate(collision,xs[0]) is None
    assert out["null"]["leaf_medians"]==[0]*12 and out["planted"]["leaf_medians"]==[6]*12
    assert out["planted"]["mean_actual_product"]==60 and out["planted"]["mean_translated_product"]==0
    return {**out,"predictor_invariant_height_swaps":48,"ambiguous_contacts_rejected":48}


if __name__=="__main__":
    path=Path("results/feasibility/allen_20261130/synthetic.json")
    path.write_text(json.dumps(run(),indent=2)+"\n",encoding="utf8")
