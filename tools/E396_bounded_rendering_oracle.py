"""Explicit sequence/full-point-union oracle, no bounded-decoder import."""
def oracle(points,templates,gaps,budget):
    raw=set(map(tuple,points))
    if raw:
        x0=min(x for x,y in raw);y0=min(y for x,y in raw);obs={(x-x0,y-y0) for x,y in raw};width=max(x for x,y in obs)+1
    else:obs=set();width=0
    key={}
    for k,v in templates.items():
        part=set(map(tuple,v));x0=min(x for x,y in part);y0=min(y for x,y in part);part={(x-x0,y-y0) for x,y in part};key[k]=(part,max(x for x,y in part)+1)
    stack=[([],set(),0)];out=[]
    while stack:
        path,coverage,end=stack.pop()
        if end==width:
            cost=len(coverage^obs)
            if cost<=budget:out.append(dict(layers=path,error=cost))
            continue
        starts=[0] if not path else [end+g for g in gaps]
        for start in starts:
            for k,(part,w) in key.items():
                nxt=start+w
                if start<0 or nxt<=end or nxt>width:continue
                placed={(x+start,y) for x,y in part};union=coverage|placed
                if len(union-obs)<=budget:stack.append((path+[[k,start,nxt]],union,nxt))
    return sorted(out,key=lambda r:r['layers'])

def decision(records):
    seq=sorted({tuple(k for k,x,e in r['layers']) for r in records});reason='NO_RENDERING' if not records else 'SEQUENCE_AMBIGUITY' if len(seq)>1 else 'BLANK' if not seq[0] else 'SUPPORTED_UNIQUE_SPELLING'
    return dict(retained_sequences=[list(s) for s in seq],reason=reason,supported_sequence=list(seq[0]) if reason=='SUPPORTED_UNIQUE_SPELLING' else None,refused=reason!='SUPPORTED_UNIQUE_SPELLING')
