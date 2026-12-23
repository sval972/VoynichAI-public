"""Direct integer/Hall and collision-allowed length coverage verification."""
def eligible(r,ell,L,direction):
    return ell<=r<=L*ell if direction=='PLAIN_TO_NATIVE' else r<=ell<=L*r

def verify_matching(target,source,L,direction,result):
    assert direction in ('PLAIN_TO_NATIVE','NATIVE_TO_PLAIN_WITH_UD') and L in (1,2,4)
    rows={r:0 for r in target};cols={ell:0 for ell in source};seen=set();F=0
    for r,ell,n in result['length_bin_assignment']:
        assert type(n) is int and n>0 and r in rows and ell in cols and (r,ell) not in seen and eligible(r,ell,L,direction)
        seen.add((r,ell));rows[r]+=n;cols[ell]+=n;F+=n
    T=sum(target.values());assert all(rows[r]<=target[r] for r in rows) and all(cols[e]<=source[e] for e in cols)
    assert result['direction']==direction and result['max_expansion']==L and result['target_types']==T and result['source_types']==sum(source.values()) and result['maximum_matched_types']==F and result['no_encoding_key_meaning_or_language_established']
    if F==T:assert result['status']=='LENGTH_RELAXATION_FEASIBLE' and result['hall_certificate'] is None and rows==target
    else:
        assert result['status']=='LENGTH_RELAXATION_EXCLUDED';h=result['hall_certificate'];S=h['target_lengths'];assert S and len(S)==len(set(S)) and all(r in target for r in S)
        neighbors=sorted(e for e in source if any(eligible(r,e,L,direction) for r in S));demand=sum(target[r] for r in S);supply=sum(source[e] for e in neighbors)
        assert h['source_neighbor_lengths']==neighbors and h['target_types']==demand and h['source_neighbor_types']==supply and h['deficit']==demand-supply==T-F>0
    return True

def verify_coverage(target,source,L,result):
    expected=[dict(target_length=r,target_types=target[r],eligible_source_lengths=sorted(e for e in source if r<=e<=L*r)) for r in sorted(target)]
    unsupported=[r for r in sorted(target) if not any(r<=e<=L*r for e in source)]
    deficit=sum(target[r] for r in unsupported)
    assert result==dict(status='LENGTH_COVERAGE_EXCLUDED' if unsupported else 'LENGTH_COVERAGE_PASSED',direction='NATIVE_TO_PLAIN_ALLOW_COLLISIONS',max_expansion=L,target_types=sum(target.values()),source_types=sum(source.values()),length_coverage=expected,unsupported_target_lengths=unsupported,unsupported_target_types=deficit,source_types_may_be_reused=True,no_shared_code_or_UD_or_language_established=True)
    return True

