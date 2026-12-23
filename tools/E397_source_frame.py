"""External source-truth frame diagnostics, not input to decoding."""
def source_frame(original_layers,observed_points):
    layers=[set(map(tuple,p)) for p in original_layers];observed=set(map(tuple,observed_points));union=set().union(*layers)
    if not union or not observed:raise ValueError('Nonempty source and observed mask')
    if min(x for x,y in union)!=0 or min(y for x,y in union)!=0:raise ValueError('Original construction must be canonical')
    ox=min(x for x,y in observed);oy=min(y for x,y in observed);pts={(x-ox,y-oy) for x,y in observed};size=[max(x for x,y in pts)+1,max(y for x,y in pts)+1];shifted=[{(x-ox,y-oy) for x,y in p} for p in layers];source_end=max(x for x,y in union)+1-ox
    eligible=min(x for x,y in shifted[0])==0 and all(min(y for x,y in layer)==0 for layer in shifted) and source_end==size[0]
    return dict(observed_origin=[ox,oy],observed_size=size,source_layers_in_observed_frame=[[list(p) for p in sorted(layer)] for layer in shifted],source_union_symmetric_difference=len(union^observed),source_right_extent_in_observed_frame=source_end,declared_geometry_eligible=eligible,eligibility_uses_source_geometry_only=True)

def retains_source_truth(renderings,labels,layers):
    if len(labels)!=len(layers):raise ValueError('One source identity per ordered layer')
    target=[(k,set(map(tuple,p))) for k,p in zip(labels,layers)]
    return any([(u['label'],set(map(tuple,u['points']))) for u in units]==target for units in renderings)
