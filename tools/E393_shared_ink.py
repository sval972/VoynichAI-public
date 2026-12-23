"""Explicit laboratory overlap simulation, not a historical glyph law."""
def compose_pair(parts,overlap):
    if len(parts)!=2 or type(overlap) is not int or overlap<1:raise ValueError('Two layers and positive integer overlap')
    layers=[];places=[]
    for i,part in enumerate(parts):
        pts=[tuple(p) for p in part]
        if not pts or len(set(pts))!=len(pts) or any(len(p)!=2 or any(type(v) is not int for v in p) for p in pts):raise ValueError('Nonempty exact unique integer source layer')
        ox=min(x for x,y in pts);oy=min(y for x,y in pts);w=max(x for x,y in pts)-ox+1;h=max(y for x,y in pts)-oy+1
        if overlap>=w:raise ValueError('Overlap smaller than both layer widths')
        offset=0 if i==0 else places[0]['size'][0]-overlap
        layer=sorted((x-ox+offset,y-oy) for x,y in pts);layers.append(layer);places.append(dict(source_origin=[ox,oy],size=[w,h],offset=[offset,0],span=[offset,offset+w]))
    sets=[set(p) for p in layers];union=sets[0]|sets[1];shared=sets[0]&sets[1]
    return dict(points=[list(p) for p in sorted(union)],layers=[[list(p) for p in layer] for layer in layers],placements=places,shared_pixels=[list(p) for p in sorted(shared)],overlap_columns=overlap)

def split_obstruction(layers):
    left,right=[set(map(tuple,p)) for p in layers]
    if not left or not right:raise ValueError('Nonempty layers required')
    lower=max(x for x,y in left)+1;upper=min(x for x,y in right)
    return dict(required_split_lower_bound=lower,required_split_upper_bound=upper,exclusive_column_split_possible=lower<=upper,exclusive_pixel_ownership_possible=not bool(left&right))
