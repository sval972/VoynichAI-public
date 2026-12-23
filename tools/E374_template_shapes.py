from fractions import Fraction

def normalize(points,grid):
    if type(grid) is not int or grid<1:raise ValueError('Positive integer grid')
    if not isinstance(points,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or any(type(v) is not int for v in p) for p in points):raise ValueError('Integer pixel points required')
    pts=set(map(tuple,points))
    if len(pts)!=len(points):raise ValueError('Duplicate pixel points')
    if not pts:return frozenset()
    xmin=min(x for x,y in pts);ymin=min(y for x,y in pts);w=max(x for x,y in pts)-xmin+1;h=max(y for x,y in pts)-ymin+1;extent=max(w,h);out=set()
    for xx,yy in pts:
        x=xx-xmin;y=yy-ymin
        # Positive overlap of half-open pixel and grid-cell squares, in exact integers.
        lo_x=x*grid//extent;hi_x=((x+1)*grid+extent-1)//extent
        lo_y=y*grid//extent;hi_y=((y+1)*grid+extent-1)//extent
        for gx in range(lo_x,hi_x):
            for gy in range(lo_y,hi_y):out.add(gy*grid+gx)
    assert all(0<=v<grid*grid for v in out)
    return frozenset(out)

def replicate(points,factor,offset=(3,5)):
    if type(factor) is not int or factor<1:raise ValueError('Positive integer scale')
    return [(x*factor+dx+offset[0],y*factor+dy+offset[1]) for x,y in points for dx in range(factor) for dy in range(factor)]

def scores(query,templates):
    return {label:Fraction(len(query&mask),len(query|mask)) if query|mask else Fraction(0) for label,mask in templates.items()}

def decide(scored,query_nonempty=True):
    if len(scored)<2:raise ValueError('At least two competing supplied identities required')
    if any(not isinstance(v,Fraction) or not 0<=v<=1 for v in scored.values()):raise ValueError('Bounded exact rational scores required')
    best=max(scored.values());tops=sorted(k for k,v in scored.items() if v==best)
    second=sorted(scored.values(),reverse=True)[1];margin=best-second
    accepted=query_nonempty and len(tops)==1 and best>=Fraction(4,5) and margin>=Fraction(1,10)
    return dict(top_labels=tops,accepted_label=tops[0] if accepted else None,best=[best.numerator,best.denominator],second=[second.numerator,second.denominator],margin=[margin.numerator,margin.denominator],query_nonempty=query_nonempty,refused=not accepted)

def extract_templates(record,cells):
    if record['connectivity']!=8:raise ValueError('Frozen8connectivity required')
    width,height=record['band_size'];out={}
    for i,c in enumerate(cells):
        major=[x['component'] for x in record['all_global_components'] if x['owner']==i and x['component']['area']>=12]
        if len(major)!=1:raise ValueError('Printed source must have one supplied major component per cell')
        comp=major[0];pixels=comp['pixels']
        if len(pixels)!=comp['area'] or len(set(pixels))!=len(pixels) or any(type(p) is not int or not 0<=p<width*height for p in pixels):raise ValueError('Exact bounded pixel membership')
        label=c['id'].removeprefix('key_')
        if label in out:raise ValueError('Duplicate supplied identity')
        out[label]=[(p%width,p//width) for p in pixels]
    return out
