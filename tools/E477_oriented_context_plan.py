import math
import numpy as np

def plans(vectors, polygons, image_size, margin=24):
    if type(margin) is not int or margin<0 or not vectors:
        raise ValueError('Fixed nonnegative integer margin and vectors required')
    frames=[];normal_offsets=[0.]
    for v in vectors:
        a,e=np.asarray(v['a'],dtype=float),np.asarray(v['e'],dtype=float)
        if a.shape!=(2,) or e.shape!=(2,) or not np.isfinite([a,e]).all():
            raise ValueError('Finite endpoint pairs required')
        delta=e-a;length=math.hypot(*delta)
        if length==0:raise ValueError('Nonzero vector required')
        along=delta/length;across=np.array([-along[1],along[0]])
        poly=polygons.get(v['gallow_id'],[]) if v['gallow_id'] is not None else []
        offsets=[(np.asarray(q,dtype=float)-a) for q in poly]
        normal_offsets.extend(float(np.dot(q,across)) for q in offsets)
        frames.append((v,a,along,across,length,offsets))
    top=math.floor(min(normal_offsets))-margin
    bottom=math.ceil(max(normal_offsets))+margin
    result=[]
    for v,a,along,across,length,offsets in frames:
        horizontal=[0.,length]+[float(np.dot(q,along)) for q in offsets]
        left=math.floor(min(horizontal))-margin
        right=math.ceil(max(horizontal))+margin
        width,height=right-left,bottom-top
        origin=a+left*along+top*across
        centers=[origin+x*along+y*across for x,y in
                 [(.5,.5),(width-.5,.5),(width-.5,height-.5),(.5,height-.5)]]
        contained=all(.5<=q[0]<=image_size[0]-.5 and .5<=q[1]<=image_size[1]-.5 for q in centers)
        result.append(dict(source_ordinal=v['source_ordinal'],token_index=v['token_index'],
          gallow_id=v['gallow_id'],baseline_a=a.tolist(),baseline_length=length,
          origin=origin.tolist(),along=along.tolist(),across=across.tolist(),
          local_integer_bounds=[left,top,right,bottom],size=[width,height],
          source_center_corners=[q.tolist() for q in centers],contained=contained))
    return dict(shared_normal_bounds=[top,bottom],margin=margin,plans=result,
                source_polygons_define_context_not_word_ground_truth=True)
