import numpy as np

def statistics(logits):
    a=np.asarray(logits,dtype=np.float64)
    if a.ndim!=2 or a.shape[0]<1 or a.shape[1]<2 or not np.isfinite(a).all():raise ValueError('Finite nonempty T/C logits required')
    shift=a-a.max(axis=1,keepdims=True);logp=shift-np.log(np.exp(shift).sum(axis=1,keepdims=True));p=np.exp(logp)
    return dict(frames=len(a),blank_argmax_frames=int((a.argmax(axis=1)==0).sum()),mean_blank_probability=float(p[:,0].mean()),min_blank_probability=float(p[:,0].min()),max_blank_probability=float(p[:,0].max()),mean_largest_nonblank_probability=float(p[:,1:].max(axis=1).mean()),mean_entropy_nats=float((-p*logp).sum(axis=1).mean()))

def geometry(record):
    width,height=record['view_size'];target=record['target_labels'];minimum=len(target)+sum(a==b for a,b in zip(target,target[1:]));assert width>0 and height==32 and target
    return dict(row_index=record['row_index'],source_size=record['source_size'],view_size=record['view_size'],raw_codepoint_count=len(target),view_width_per_raw_codepoint=width/len(target),old_T=width//2,new_T=width,minimum_CTC_frames=minimum,old_E402_status=record['status'],old_feasible=width//2>=minimum,new_feasible=width>=minimum,ratio_not_glyph_width=True)
