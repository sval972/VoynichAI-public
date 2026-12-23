"""Geometric occupied-column runs. These are not certified reading units."""
def candidates(components,width,height,min_area=12):
    if any(type(v) is not int or v<1 for v in (width,height,min_area)):raise ValueError('positive integer geometry and area required')
    active=set();kept=[];excluded=[]
    for i,c in enumerate(components):
        p=c['pixels']
        if type(c['area']) is not int or c['area']!=len(p) or not p or len(set(p))!=len(p) or any(type(q) is not int or not 0<=q<width*height for q in p):raise ValueError('bounded distinct pixels required')
        xs={q%width for q in p};ys={q//width for q in p}
        if xs!=set(range(min(xs),max(xs)+1)):raise ValueError('component projection must be contiguous')
        if c['bbox']!=[min(xs),min(ys),max(xs)+1,max(ys)+1]:raise ValueError('exact bbox required')
        if c['area']>=min_area:kept.append(i);active.update(xs)
        else:excluded.append(i)
    runs=[]
    for x in sorted(active):
        if not runs or x>runs[-1][1]:runs.append([x,x+1])
        else:runs[-1][1]=x+1
    units=[]
    for a,b in runs:
        ids=[i for i in kept if a<=components[i]['bbox'][0] and components[i]['bbox'][2]<=b]
        pixels=[q for i in ids for q in components[i]['pixels']]
        ys=[q//width for q in pixels]
        units.append(dict(x_span=[a,b],component_indices=ids,foreground_pixels=len(pixels),bbox=[a,min(ys),b,max(ys)+1]))
    assert sorted(i for u in units for i in u['component_indices'])==kept
    assert sum(u['foreground_pixels'] for u in units)==sum(components[i]['area'] for i in kept)
    return dict(units=units,kept_component_indices=kept,excluded_small_component_indices=excluded,empty_gaps=[[a[1],b[0]] for a,b in zip(runs,runs[1:])],candidate_count=len(units),retained_component_count=len(kept),small_component_count=len(excluded))
