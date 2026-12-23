"""Exploratory supplied-hint symmetry instrument, integer arithmetic only."""
def rect(b):
    if type(b)!=list or len(b)!=4 or any(type(x)!=int for x in b) or b[0]>=b[2] or b[1]>=b[3]:raise ValueError('rectangle')
    return b

def inside(p,b):return b[0]<=p[0]<b[2] and b[1]<=p[1]<b[3]

def paired(points,hint,axis2):
    body={p for p in points if inside(p,hint)}
    return {p for p in body if axis2-p[0]!=p[0] and (axis2-p[0],p[1]) in body}

def residual(points,axis2):return {p for p in points if (axis2-p[0],p[1]) not in points}

def foreground(raster,threshold):
    if type(threshold)!=int or threshold not in [64,128,192]:raise ValueError('threshold')
    whole=rect(raster['whole']);mode=raster['mode'];rows=raster['pixels'];w=whole[2]-whole[0];h=whole[3]-whole[1]
    if mode not in ['L','RGB'] or type(rows)!=list or len(rows)!=h or any(type(row)!=list or len(row)!=w for row in rows):raise ValueError('raster')
    out=set()
    for y,row in enumerate(rows):
        for x,value in enumerate(row):
            if mode=='L':
                if type(value)!=int or not 0<=value<=255:raise ValueError('L value')
                black=value<threshold
            else:
                if type(value)!=list or len(value)!=3 or any(type(v)!=int or not 0<=v<=255 for v in value):raise ValueError('RGB value')
                black=sum(value)<3*threshold
            if black:out.add((x+whole[0],y+whole[1]))
    return out

def analyze(points,whole,body_hint,affix_hint):
    for b in [whole,body_hint,affix_hint]:rect(b)
    if not all(whole[0]<=b[0]<b[2]<=whole[2] and whole[1]<=b[1]<b[3]<=whole[3] for b in [body_hint,affix_hint]):raise ValueError('containment')
    if body_hint[2]-body_hint[0]<9 or body_hint[3]-body_hint[1]<9:raise ValueError('body dimensions')
    if type(points)!=set or any(type(p)!=tuple or len(p)!=2 or any(type(z)!=int for z in p) or not inside(p,whole) for p in points):raise ValueError('points')
    coords=lambda ps:[list(p) for p in sorted(ps)]
    border=sum(x in [whole[0],whole[2]-1] or y in [whole[1],whole[3]-1] for x,y in points)
    out=dict(status='ABSTAIN',reason=None,whole=whole,body_hint=body_hint,affix_hint=affix_hint,foreground=coords(points),border_count=border,axis_scores=[],axis2=None,matched=[],paired_bounds=None,paired_spans=None,residual=[],left_count=0,right_count=0,dominant_side=None,dominant_residual=[],relative_centroid=None,level=None,slot=None,affix_hint_count=0,complete_ownership=False)
    if border:out['reason']='INCOMPLETE_SUPPORT';return out
    x0,x1=body_hint[0],body_hint[2];w=x1-x0;center=x0+x1-1
    lo=2*x0+(2*(w-1)+2)//3;hi=2*x0+(4*(w-1))//3
    for k in range(lo,hi+1):out['axis_scores'].append(dict(axis2=k,paired_count=len(paired(points,body_hint,k)),center_distance2=abs(k-center)))
    best=min(out['axis_scores'],key=lambda a:(-a['paired_count'],a['center_distance2'],a['axis2']));k=best['axis2'];out['axis2']=k
    match=paired(points,body_hint,k);out['matched']=coords(match)
    if len(match)<16:out['reason']='REFERENCE_NOT_READY';return out
    xs=[p[0] for p in match];ys=[p[1] for p in match];bounds=[min(xs),min(ys),max(xs)+1,max(ys)+1];spans=[max(xs)-min(xs),max(ys)-min(ys)];out.update(paired_bounds=bounds,paired_spans=spans)
    if min(spans)<8:out['reason']='REFERENCE_NOT_READY';return out
    rest=residual(points,k);out['residual']=coords(rest)
    if len(rest)<4:out['reason']='NO_RESIDUAL';return out
    left={p for p in rest if 2*p[0]<k};right={p for p in rest if 2*p[0]>k};out.update(left_count=len(left),right_count=len(right))
    if 4*max(len(left),len(right))<3*len(rest):out['reason']='NO_DOMINANT_SIDE';return out
    side='left' if len(left)>len(right) else 'right';dominant=left if side=='left' else right;out.update(dominant_side=side,dominant_residual=coords(dominant))
    numerator=sum(y-bounds[1] for x,y in dominant);denominator=len(dominant)*spans[1];out['relative_centroid']=dict(numerator=numerator,denominator=denominator)
    level='upper' if 3*numerator<denominator else 'lower' if 3*numerator>2*denominator else 'middle';slot={'left':{'lower':1,'middle':2,'upper':3},'right':{'upper':4,'middle':5,'lower':6}}[side][level]
    n=sum(inside(p,affix_hint) for p in dominant);out.update(status='MEASURED',reason=None,level=level,slot=slot,affix_hint_count=n,complete_ownership=2*n>=len(dominant));return out
