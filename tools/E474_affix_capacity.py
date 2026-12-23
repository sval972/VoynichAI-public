"""Exact panel-constant outer affixes; no per-label edits or semantic values."""
def options(strings):
    if not strings or any(type(v) is not str or not v for v in strings):
        raise ValueError('Nonempty literal labels required')
    distinct=sorted(set(strings));short=min(map(len,distinct));out=[]
    for p in range(short):
        prefix=distinct[0][:p]
        if any(not s.startswith(prefix) for s in distinct):continue
        for q in range(short-p):
            suffix=distinct[0][-q:] if q else ''
            if any(not s.endswith(suffix) for s in distinct):continue
            cores=sorted({s[p:len(s)-q if q else len(s)] for s in distinct})
            assert all(cores) and len(cores)==len(distinct)
            out.append(dict(prefix=prefix,suffix=suffix,prefix_length=p,
                            suffix_length=q,cores=cores))
    return out

def solve(panels,max_nodes=100000):
    if type(max_nodes) is not int or max_nodes<1 or not panels:
        raise ValueError('Panels and positive search cap required')
    names=sorted(panels);choices={name:options(panels[name]) for name in names}
    initial=[0]*len(names)
    best=len(set().union(*(set(choices[name][0]['cores']) for name in names)))
    witness=initial;visited=0;censored=False
    def search(depth,union,indices):
        nonlocal best,witness,visited,censored
        if visited>=max_nodes:censored=True;return
        visited+=1
        if len(union)>=best:return
        if depth==len(names):
            best=len(union);witness=indices;return
        for index,option in enumerate(choices[names[depth]]):
            if censored:return
            search(depth+1,union|set(option['cores']),indices+[index])
    search(0,set(),[])
    lower=max(len(set(panels[name])) for name in names)
    statuses={}
    for cap in [12,13,30,31]:
        statuses[str(cap)]=('NOT_REFUTED_WITNESS' if best<=cap else
                            'REFUTED_LOWER_BOUND' if lower>cap else
                            'REFUTED_COMPLETE_SEARCH' if not censored else
                            'UNKNOWN_CENSORED')
    return dict(panel_order=names,panel_options=choices,search_nodes=visited,
                search_censored=censored,complete_minimum=None if censored else best,
                valid_witness_upper_bound=best,unconditional_lower_bound=lower,
                witness_option_indices=witness,capacity_status=statuses,
                unique_solution_not_claimed=True)
