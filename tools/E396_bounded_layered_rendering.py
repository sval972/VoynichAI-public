"""Laboratory bounded symmetric-difference layers; never best-score decoding."""
from tools.E394_layered_rendering import canonical

def decode(points,templates,gaps,budget,route_cap=10000,state_cap=200000):
    observed,origin,size=canonical(points);w,h=size
    if not isinstance(templates,dict) or not templates or any(type(k) is not str or not k for k in templates):raise ValueError('Nonempty supplied labelled key')
    if not isinstance(gaps,(list,tuple)) or not gaps or any(type(g) is not int for g in gaps) or len(set(gaps))!=len(gaps):raise ValueError('Unique integer gap law')
    if any(type(v) is not int or v<0 for v in [budget,route_cap]) or type(state_cap) is not int or state_cap<1:raise ValueError('Nonnegative error/route budget and positive state cap')
    shapes={}
    for k,v in sorted(templates.items()):
        pts,org,sz=canonical(v)
        if not pts or sz[0]+min(gaps)<=0:raise ValueError('Every next layer must advance its right extent')
        shapes[k]=(pts,sz)
    observed_bits=sum(1<<(y*w+x) for x,y in observed);candidates=[];by_start={};canvas_height=max([h]+[sz[1] for pts,sz in shapes.values()])
    for k,(pts,sz) in shapes.items():
        for x in range(w-sz[0]+1):
            bits=sum(1<<(y*w+px+x) for px,y in pts);extra=(bits&~observed_bits).bit_count()
            if extra>budget:continue
            i=len(candidates);candidates.append(dict(id=i,label=k,start=x,end=x+sz[0],size=sz,bits_hex=hex(bits),unobserved_layer_pixels=extra));by_start.setdefault(x,[]).append(i)
    states=[(0,0)];state_ids={(0,0):0};by_end={0:[0]};edges=[];state_censored=False
    for end in range(w+1):
        if end==w and w:continue
        for sid in by_end.get(end,[]):
            cov=states[sid][1];starts=[(0,None)] if sid==0 else [(end+g,g) for g in sorted(gaps)]
            for x,gap in starts:
                for ci in by_start.get(x,[]):
                    c=candidates[ci];nend=c['end'];ncov=cov|int(c['bits_hex'],16)
                    if nend<=end:continue
                    frontier=max(0,nend+min(gaps));early=sum(((1<<min(frontier,w))-1)<<(y*w) for y in range(h));lower=(ncov&~observed_bits).bit_count()+(observed_bits&early&~ncov).bit_count()
                    if lower>budget:continue
                    key=(nend,ncov)
                    if key not in state_ids:
                        if len(states)>=state_cap:state_censored=True;break
                        state_ids[key]=len(states);states.append(key);by_end.setdefault(nend,[]).append(state_ids[key])
                    edges.append((sid,state_ids[key],ci,gap))
                if state_censored:break
            if state_censored:break
        if state_censored:break
    edges=sorted(edges,key=lambda e:(e[0],candidates[e[2]]['label'],candidates[e[2]]['start'],e[3] is not None,e[3] or 0,e[1]));outgoing={}
    for ei,(a,b,ci,g) in enumerate(edges):outgoing.setdefault(a,[]).append(ei)
    costs={i:(cov^observed_bits).bit_count() for i,(end,cov) in enumerate(states) if end==w};terminal={i for i,cost in costs.items() if cost<=budget};counts=[0]*len(states)
    for i in sorted(range(len(states)),key=lambda j:states[j][0],reverse=True):counts[i]=int(i in terminal)+sum(counts[edges[ei][1]] for ei in outgoing.get(i,[]))
    total=counts[0];routes=[];stack=[(0,[])]
    while stack and len(routes)<route_cap:
        node,path=stack.pop()
        if node in terminal:routes.append(path);continue
        for ei in reversed(outgoing.get(node,[])):
            if counts[edges[ei][1]]:stack.append((edges[ei][1],path+[ei]))
    seq=sorted({tuple(candidates[edges[ei][2]]['label'] for ei in path) for path in routes});complete=not state_censored and total<=route_cap;reason='CENSORED' if not complete else 'NO_RENDERING' if not total else 'SEQUENCE_AMBIGUITY' if len(seq)>1 else 'BLANK' if not seq[0] else 'SUPPORTED_UNIQUE_SPELLING';route_costs=[costs[edges[path[-1]][1] if path else 0] for path in routes]
    return dict(origin=origin,size=size,canvas_height=canvas_height,pixel_error_budget=budget,error_metric='symmetric_difference_of_final_union',allowed_gaps=sorted(gaps),candidates=candidates,states=[dict(id=i,end=end,covered_bits_hex=hex(cov)) for i,(end,cov) in enumerate(states)],edges=[list(e) for e in edges],terminal_state_ids=sorted(terminal),terminal_costs={str(i):costs[i] for i in sorted(terminal)},suffix_route_counts=counts,graph_construction_complete=not state_censored,exact_rendering_count=total if not state_censored else None,proven_rendering_count_lower_bound=total,retained_routes=routes,retained_route_costs=route_costs,retained_sequences=[list(s) for s in seq],retained_sequences_exhaustive=complete,status='COMPLETE' if complete else 'CENSORED',supported_sequence=list(seq[0]) if reason=='SUPPORTED_UNIQUE_SPELLING' else None,refused=reason!='SUPPORTED_UNIQUE_SPELLING',reason=reason,all_renderings_within_budget_not_best_score=True,right_extent_must_equal_observed_width=True,not_physical_truth_or_translation=True)
