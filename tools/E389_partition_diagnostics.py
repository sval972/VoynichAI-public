from fractions import Fraction as F
def partition(points,placements,spans):
    if any(len(p)!=2 or any(type(v) is not int for v in p) for p in points) or len(set(map(tuple,points)))!=len(points):raise ValueError('Distinct integer source pixels required')
    truth_ids=[[j for j,(x,y) in enumerate(points) if p['span'][0]<=x<p['span'][1]] for p in placements]
    ids=[[j for j,(x,y) in enumerate(points) if s[0]<=x<s[1]] for s in spans]
    def vector(groups):
        out=[None]*len(points)
        for i,group in enumerate(groups):
            for j in group:
                if out[j] is not None:raise ValueError('Overlapping foreground ownership')
                out[j]=i
        if any(v is None for v in out):raise ValueError('Complete foreground coverage required')
        return out
    truth=vector(truth_ids);owners=vector(ids)
    if any(not group for group in ids):raise ValueError('Nonblank unit must own foreground')
    moved=[j for j,(t,r) in enumerate(zip(truth,owners)) if t!=r]
    return dict(pixel_ids_per_unit=ids,ordinal_owners=owners,reassigned_pixel_ids=moved,reassigned_foreground_pixels=len(moved),same_as_source_ownership=owners==truth)
def quality(values):
    fs=[F(*v) for v in values]
    if not fs or any(not 0<=f<=1 for f in fs):raise ValueError('Nonempty bounded rational unit scores')
    s=sum(fs,F(0));mean=s/len(fs);m=min(fs)
    return dict(unit_scores=[[v.numerator,v.denominator] for v in fs],sum=[s.numerator,s.denominator],mean=[mean.numerator,mean.denominator],minimum=[m.numerator,m.denominator])
