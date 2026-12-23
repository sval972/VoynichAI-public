"""Explicit layer-sequence traversal. No producer state graph or frontier pruning."""
def shapes():
    out=[]
    for mask in range(16):
        if mask&5 and mask&10 and mask&3:out.append([(i%2,i//2) for i in range(4) if mask&(1<<i)])
    assert len(out)==8
    return out

def oracle(points,templates,gaps):
    pts=set(map(tuple,points))
    if pts:
        ox=min(x for x,y in pts);oy=min(y for x,y in pts);observed={(x-ox,y-oy) for x,y in pts};width=max(x for x,y in observed)+1
    else:observed=set();width=0
    key={}
    for k,part in templates.items():
        part=set(map(tuple,part));x0=min(x for x,y in part);y0=min(y for x,y in part);q={(x-x0,y-y0) for x,y in part};key[k]=(q,max(x for x,y in q)+1)
    renderings=[];stack=[([],set(),0)]
    while stack:
        path,coverage,end=stack.pop()
        if end==width:
            if coverage==observed:renderings.append(path)
            continue
        starts=[0] if not path else [end+g for g in gaps]
        for start in starts:
            for k,(part,w) in key.items():
                nex=start+w
                if nex<=end or nex>width or start<0:continue
                layer={(x+start,y) for x,y in part}
                if layer<=observed:stack.append((path+[[k,start,nex]],coverage|layer,nex))
    return sorted(renderings)

def decision(renderings):
    seq=sorted({tuple(k for k,x,e in path) for path in renderings})
    reason='NO_RENDERING' if not renderings else 'SEQUENCE_AMBIGUITY' if len(seq)>1 else 'BLANK' if not seq[0] else 'SUPPORTED_UNIQUE_SPELLING'
    return dict(retained_sequences=[list(s) for s in seq],reason=reason,supported_sequence=list(seq[0]) if reason=='SUPPORTED_UNIQUE_SPELLING' else None,refused=reason!='SUPPORTED_UNIQUE_SPELLING')
