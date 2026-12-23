"""Finite exact union-of-layers model. No expected spelling or count input.

Top alignment, fixed supplied shapes and allowed inter-box gaps are assumptions.
Shared observed pixels may be covered by multiple layers. No pixel is removed.
"""
def canonical(points):
    if not isinstance(points,(list,tuple)):raise ValueError('Explicit points required')
    pts=[tuple(p) for p in points]
    if any(len(p)!=2 or any(type(v) is not int for v in p) for p in pts) or len(set(pts))!=len(pts):raise ValueError('Unique integer point membership')
    if not pts:return (),[0,0],[0,0]
    ox=min(x for x,y in pts);oy=min(y for x,y in pts);out=tuple(sorted((x-ox,y-oy) for x,y in pts));return out,[ox,oy],[max(x for x,y in out)+1,max(y for x,y in out)+1]

def decode(points,templates,gaps,route_cap=10000,state_cap=200000):
    observed,origin,size=canonical(points);w,h=size
    if not isinstance(templates,dict) or not templates or any(type(k) is not str or not k for k in templates):raise ValueError('Nonempty supplied labelled key')
    if not isinstance(gaps,(list,tuple)) or not gaps or any(type(g) is not int for g in gaps) or len(set(gaps))!=len(gaps):raise ValueError('Unique integer gap law')
    if type(route_cap) is not int or route_cap<0 or type(state_cap) is not int or state_cap<1:raise ValueError('Finite nonnegative route cap and positive state cap')
    shapes={}
    for k,v in sorted(templates.items()):
        pts,org,sz=canonical(v)
        if not pts or sz[0]+min(gaps)<=0:raise ValueError('Every next layer must advance its right extent')
        shapes[k]=(pts,sz)
    observed_bits=sum(1<<(y*w+x) for x,y in observed);candidates=[];by_start={}
    for k,(pts,sz) in shapes.items():
        if sz[1]>h:continue
        for x in range(w-sz[0]+1):
            bits=sum(1<<(y*w+px+x) for px,y in pts)
            if bits & ~observed_bits:continue
            i=len(candidates);candidates.append(dict(id=i,label=k,start=x,end=x+sz[0],size=sz,bits_hex=hex(bits)));by_start.setdefault(x,[]).append(i)
    states=[(0,0)];state_ids={(0,0):0};by_end={0:[0]};edges=[];state_censored=False
    for end in range(w+1):
        if end==w and w:continue
        for sid in by_end.get(end,[]):
            cov=states[sid][1]
            starts=[(0,None)] if sid==0 else [(end+g,g) for g in sorted(gaps)]
            for x,gap in starts:
                for ci in by_start.get(x,[]):
                    c=candidates[ci];nend=c['end'];ncov=cov|int(c['bits_hex'],16)
                    if nend<=end:continue
                    # Later layers cannot reach left of this frontier.
                    frontier=max(0,nend+min(gaps))
                    early=sum(((1<<min(frontier,w))-1)<<(y*w) for y in range(h))
                    if observed_bits&early&~ncov:continue
                    key=(nend,ncov)
                    if key not in state_ids:
                        if len(states)>=state_cap:state_censored=True;break
                        state_ids[key]=len(states);states.append(key);by_end.setdefault(nend,[]).append(state_ids[key])
                    edges.append((sid,state_ids[key],ci,gap))
                if state_censored:break
            if state_censored:break
        if state_censored:break
    edges=sorted(edges,key=lambda e:(e[0],candidates[e[2]]['label'],candidates[e[2]]['start'],e[3] is not None,e[3] or 0,e[1]))
    outgoing={}
    for ei,(a,b,ci,g) in enumerate(edges):outgoing.setdefault(a,[]).append(ei)
    terminal={i for i,(end,cov) in enumerate(states) if end==w and cov==observed_bits}
    counts=[0]*len(states)
    for i in sorted(range(len(states)),key=lambda j:states[j][0],reverse=True):counts[i]=int(i in terminal)+sum(counts[edges[ei][1]] for ei in outgoing.get(i,[]))
    total=counts[0];routes=[];stack=[(0,[])]
    while stack and len(routes)<route_cap:
        node,path=stack.pop()
        if node in terminal:routes.append(path);continue
        for ei in reversed(outgoing.get(node,[])):
            if counts[edges[ei][1]]:stack.append((edges[ei][1],path+[ei]))
    seq=sorted({tuple(candidates[edges[ei][2]]['label'] for ei in path) for path in routes});complete=not state_censored and total<=route_cap
    reason='CENSORED' if not complete else 'NO_RENDERING' if not total else 'SEQUENCE_AMBIGUITY' if len(seq)>1 else 'BLANK' if not seq[0] else 'SUPPORTED_UNIQUE_SPELLING'
    return dict(origin=origin,size=size,allowed_gaps=sorted(gaps),candidates=candidates,states=[dict(id=i,end=end,covered_bits_hex=hex(cov)) for i,(end,cov) in enumerate(states)],edges=[list(e) for e in edges],terminal_state_ids=sorted(terminal),suffix_route_counts=counts,graph_construction_complete=not state_censored,exact_rendering_count=total if not state_censored else None,proven_rendering_count_lower_bound=total,retained_routes=routes,retained_sequences=[list(s) for s in seq],retained_sequences_exhaustive=complete,status='COMPLETE' if complete else 'CENSORED',supported_sequence=list(seq[0]) if reason=='SUPPORTED_UNIQUE_SPELLING' else None,refused=reason!='SUPPORTED_UNIQUE_SPELLING',reason=reason,not_physical_truth_or_translation=True)
