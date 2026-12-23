"""Independent backward acceptance recursion; glyph identities absent from input."""
import math
import numpy as np

def backward(rows,kernel,lengths,K):
    assert type(K)is int and 3<=K<=64 and len(lengths)==K-1 and all(type(n)is int and n>0 for n in lengths) and sum(lengths)<=4096 and list(rows.gs)==kernel['glyphs'];logs=[];steps=0
    def scale(v):
        nonlocal steps
        m=float(v.max());assert m>0 and math.isfinite(m);logs.append(math.log(m));steps+=1;return v/m
    value=scale(rows.end.copy())
    for j in range(len(lengths)-1,-1,-1):
        for n in range(lengths[j]-1):value=scale(np.einsum('abu,bu->ab',rows.glyph,value[2:]))
        if j:
            after=rows.post@value[1];value=scale(rows.space*after[None,:])
    p=math.fsum(float(kernel['arrival_mass'][i])*float(value[1,i]) for i in range(rows.n));assert p>0;logs.append(math.log(p));steps+=1;raw=math.fsum(logs);normal=kernel['word_count_log_probabilities'][K];answer=raw-normal;assert answer<=1e-8
    return dict(raw_shape_log_probability=raw,whole_line_count_log_probability=normal,conditional_shape_log_probability=answer,propagation_steps=steps)
