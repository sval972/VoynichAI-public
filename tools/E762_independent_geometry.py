"""Independent component/body/candidate/gate reconstruction; no producer imports."""
from fractions import Fraction
from tools.spatial_component_oracle import oracle_components

def measurement(gray,t):
    h=len(gray);w=len(gray[0]);found=oracle_components([[v<t for v in r] for r in gray])
    body=sorted(found,key=lambda c:(-c['area'],c['bbox'][1],c['bbox'][0]))[0] if found else None
    candidates=[c['id'] for c in found if c is not body and c['area']>=4 and Fraction(c['area'],body['area'])<=Fraction(1,5)]
    height=body['bbox'][3]-body['bbox'][1] if body else 0;xy=None
    if body is not None and len(candidates)==1:
        dot=found[candidates[0]];n=dot['area'];a,b,c,d=body['bbox'];nx,ny=dot['centroid_twice_numerator']
        xy=[float(Fraction(nx-2*n*a,2*n*(c-a))),float(Fraction(ny-2*n*b,2*n*(d-b)))]
    return dict(threshold=t,width=w,height=h,components=found,body_id=body['id'] if body else None,
                body_height=height,body_height_ready=height>=20,candidate_ids=candidates,relative_xy=xy)

def gates(hints,measurements):
    cases=[];ys=[]
    for hint,m in zip(hints,measurements):
        row=hint['row'];fail=[];overlap=Fraction(0)
        if m['body_height']<20:fail.append('BODY_HEIGHT')
        if m['body_id'] is None:fail.append('NO_BODY')
        else:
            a=m['components'][m['body_id']]['bbox'];b=hint['body_hint']
            inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
            total=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter;overlap=Fraction(inter,total)
            if overlap<Fraction(1,2):fail.append('BODY_HINT_IOU')
        wanted=1 if row<5 else 0
        if len(m['candidate_ids'])!=wanted:fail.append('CANDIDATE_COUNT')
        if wanted:
            if len(m['candidate_ids'])==1:
                a=m['components'][m['candidate_ids'][0]]['bbox'];b=hint['modifier_hint']
                if a[0]<b[0] or a[1]<b[1] or a[2]>b[2] or a[3]>b[3]:fail.append('MODIFIER_HINT_CONTAINMENT')
                ys.append(m['relative_xy'][1])
                if row<4 and m['relative_xy'][0]<=0.5:fail.append('DOT_NOT_RIGHT_HALF')
            else:ys.append(None)
        cases.append(dict(row=row,pass_row=not fail,failures=fail,
          body_hint_iou=dict(numerator=overlap.numerator,denominator=overlap.denominator),candidates=len(m['candidate_ids']),relative_xy=m['relative_xy']))
    order=len(ys)==4 and None not in ys and all(ys[i]<ys[i+1] for i in range(3))
    return dict(pass_all=all(c['pass_row'] for c in cases) and order,strict_vertical_order=order,rows=cases)
