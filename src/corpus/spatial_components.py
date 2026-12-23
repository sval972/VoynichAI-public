"""Fixed eight-neighbor pixel components; no labels/hints enter measurement."""
from fractions import Fraction

def _shape(rows):
    height=len(rows);width=len(rows[0]) if height else 0
    if any(len(row)!=width for row in rows):raise ValueError('Ragged image')
    return width,height

def threshold_mask(gray,threshold):
    if type(threshold) is not int or not 0<=threshold<=256:raise ValueError('Invalid threshold')
    _shape(gray)
    if any(type(v) is not int or not 0<=v<=255 for row in gray for v in row):raise ValueError('Expected integer L samples')
    return [[v<threshold for v in row] for row in gray]

def components(mask):
    """Exact row-major pixel indices and geometry, in first-pixel order."""
    width,height=_shape(mask)
    if any(type(v) is not bool for row in mask for v in row):raise ValueError('Expected binary bool mask')
    seen=set();answer=[]
    for y in range(height):
        for x in range(width):
            first=y*width+x
            if not mask[y][x] or first in seen:continue
            seen.add(first);stack=[(x,y)];points=[]
            while stack:
                u,v=stack.pop();points.append((u,v))
                for dv in (-1,0,1):
                    for du in (-1,0,1):
                        if du==dv==0:continue
                        a,b=u+du,v+dv;idx=b*width+a
                        if 0<=a<width and 0<=b<height and mask[b][a] and idx not in seen:
                            seen.add(idx);stack.append((a,b))
            area=len(points);nx=2*sum(p[0] for p in points)+area;ny=2*sum(p[1] for p in points)+area
            answer.append(dict(id=len(answer),area=area,
                bbox=[min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points)+1,max(p[1] for p in points)+1],
                centroid_twice_numerator=[nx,ny],centroid_denominator=2*area,
                centroid=[nx/(2*area),ny/(2*area)],pixel_indices=sorted(v*width+u for u,v in points)))
    return answer

def measure(gray,threshold):
    width,height=_shape(gray);found=components(threshold_mask(gray,threshold))
    body=min(found,key=lambda c:(-c['area'],c['bbox'][1],c['bbox'][0])) if found else None
    candidates=[c['id'] for c in found if c is not body and c['area']>=4 and 5*c['area']<=body['area']]
    body_height=body['bbox'][3]-body['bbox'][1] if body else 0
    relative=None
    if body is not None and len(candidates)==1:
        dot=found[candidates[0]];x0,y0,x1,y1=body['bbox']
        relative=[(dot['centroid'][0]-x0)/(x1-x0),(dot['centroid'][1]-y0)/(y1-y0)]
    return dict(threshold=threshold,width=width,height=height,components=found,
                body_id=body['id'] if body else None,body_height=body_height,
                body_height_ready=body_height>=20,candidate_ids=candidates,relative_xy=relative)

def translate_box(box,origin):
    x0,y0,x1,y1=box
    if not (x0<x1 and y0<y1):raise ValueError('Empty box')
    dx,dy=origin;return [x0+dx,y0+dy,x1+dx,y1+dy]

def box_iou(a,b):
    for box in (a,b):
        if len(box)!=4 or box[0]>=box[2] or box[1]>=box[3]:raise ValueError('Invalid rectangle')
    area=lambda box:(box[2]-box[0])*(box[3]-box[1])
    intersection=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return Fraction(intersection,area(a)+area(b)-intersection)

def evaluate(rows,measured):
    if [r['row'] for r in rows]!=[1,2,3,4,5] or len(measured)!=5:raise ValueError('All five ordered rows required')
    cases=[];ys=[]
    for row,m in zip(rows,measured):
        failures=[];origin=row['crop'][:2];iou=Fraction(0,1)
        if not m['body_height_ready']:failures.append('BODY_HEIGHT')
        if m['body_id'] is None:failures.append('NO_BODY')
        else:
            body=m['components'][m['body_id']];box=translate_box(body['bbox'],origin)
            iou=box_iou(box,row['body_hint'])
            if iou<Fraction(1,2):failures.append('BODY_HINT_IOU')
        expected=0 if row['row']==5 else 1
        if len(m['candidate_ids'])!=expected:failures.append('CANDIDATE_COUNT')
        if expected==1 and len(m['candidate_ids'])==1:
            box=translate_box(m['components'][m['candidate_ids'][0]]['bbox'],origin);hint=row['modifier_hint']
            if not (hint[0]<=box[0] and hint[1]<=box[1] and box[2]<=hint[2] and box[3]<=hint[3]):failures.append('MODIFIER_HINT_CONTAINMENT')
            ys.append(m['relative_xy'][1])
            if row['row']<=3 and m['relative_xy'][0]<=0.5:failures.append('DOT_NOT_RIGHT_HALF')
        elif expected==1:ys.append(None)
        cases.append(dict(row=row['row'],pass_row=not failures,failures=failures,
                          body_hint_iou=dict(numerator=iou.numerator,denominator=iou.denominator),
                          candidates=len(m['candidate_ids']),relative_xy=m['relative_xy']))
    order=len(ys)==4 and all(y is not None for y in ys) and all(a<b for a,b in zip(ys,ys[1:]))
    return dict(pass_all=all(c['pass_row'] for c in cases) and order,strict_vertical_order=order,rows=cases)
