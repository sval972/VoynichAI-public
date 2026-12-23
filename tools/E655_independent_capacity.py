"""Integer assignment and deficient-subset checking; no max-flow import."""
def verify_capacity(target,source,L,result):
    assert type(L) is int and L in (1,2,4)
    for hist in [target,source]:assert isinstance(hist,dict) and len(hist)<=256 and all(type(k) is int and 1<=k<=256 and type(v) is int and 1<=v<=100000 for k,v in hist.items()) and sum(hist.values())<=100000
    rows={r:0 for r in target};columns={ell:0 for ell in source};seen=set();flow=0
    for edge in result['length_bin_assignment']:
        assert isinstance(edge,list) and len(edge)==3 and all(type(x) is int for x in edge);r,ell,n=edge;assert (r,ell) not in seen and r in target and ell in source and n>0 and ell<=r<=L*ell;seen.add((r,ell));rows[r]+=n;columns[ell]+=n;flow+=n
    assert all(rows[r]<=n for r,n in target.items()) and all(columns[ell]<=n for ell,n in source.items()) and result['maximum_matched_types']==flow and result['target_types']==sum(target.values()) and result['source_types']==sum(source.values()) and result['max_expansion']==L and result['no_encoding_key_meaning_or_language_established']
    T=sum(target.values())
    if result['status']=='LENGTH_RELAXATION_FEASIBLE':assert flow==T and result['hall_certificate'] is None and rows==target
    else:
        assert result['status']=='LENGTH_RELAXATION_EXCLUDED' and flow<T;h=result['hall_certificate'];S=h['target_lengths'];assert isinstance(S,list) and S and len(S)==len(set(S)) and all(type(r) is int and r in target for r in S)
        neighbors=sorted(ell for ell in source if any(ell<=r<=L*ell for r in S));demand=sum(target[r] for r in S);supply=sum(source[ell] for ell in neighbors)
        assert h['source_neighbor_lengths']==neighbors and h['target_types']==demand and h['source_neighbor_types']==supply and demand>supply and h['deficit']==demand-supply==T-flow
    return True
