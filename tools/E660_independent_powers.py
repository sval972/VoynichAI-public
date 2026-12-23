"""Independent literal divisor/root and integer matching certificate checks."""
def power(seq):
    n=len(seq);assert n>0
    for exponent in range(n,0,-1):
        if n%exponent:continue
        period=n//exponent;root=list(seq[:period])
        if root*exponent==list(seq):return dict(length=n,maximal_exponent=exponent,primitive_root_length=period,primitive_root=root)
    raise AssertionError()

def edge(target,source,L,direction):
    r,k=target;s,j=source
    return s<=r<=L*s and k%j==0 if direction=='PLAIN_TO_NATIVE' else r<=s<=L*r and j%k==0

def verify_feature_matching(target,source,L,direction,r):
    rows={x:0 for x in target};cols={x:0 for x in source};seen=set();F=0
    for raw_t,raw_s,n in r['feature_bin_assignment']:
        t=tuple(raw_t);s=tuple(raw_s);assert type(n) is int and n>0 and t in rows and s in cols and (t,s) not in seen and edge(t,s,L,direction)
        seen.add((t,s));rows[t]+=n;cols[s]+=n;F+=n
    T=sum(target.values());assert all(rows[x]<=target[x] for x in rows) and all(cols[x]<=source[x] for x in cols)
    assert r['target_types']==T and r['source_types']==sum(source.values()) and r['maximum_matched_types']==F and r['direction']==direction and r['max_expansion']==L and r['no_encoding_key_meaning_or_language_established']
    if F==T:assert r['status']=='FEATURE_RELAXATION_FEASIBLE' and r['hall_certificate'] is None
    else:
        assert r['status']=='FEATURE_RELAXATION_EXCLUDED';h=r['hall_certificate'];S=[tuple(x) for x in h['target_features']];assert S and len(S)==len(set(S)) and set(S)<=set(target)
        neighbors=sorted(s for s in source if any(edge(t,s,L,direction) for t in S));demand=sum(target[t] for t in S);supply=sum(source[s] for s in neighbors)
        assert h['source_neighbor_features']==[list(x) for x in neighbors] and h['target_types']==demand and h['source_neighbor_types']==supply and h['deficit']==demand-supply==T-F>0
    return True

def verify_feature_coverage(target,source,L,r):
    expected=[dict(target_feature=list(t),target_types=target[t],eligible_source_features=[list(s) for s in sorted(source) if edge(t,s,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')]) for t in sorted(target)]
    unsupported=[t for t in sorted(target) if not any(edge(t,s,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS') for s in source)]
    assert r==dict(status='FEATURE_COVERAGE_EXCLUDED' if unsupported else 'FEATURE_COVERAGE_PASSED',direction='NATIVE_TO_PLAIN_ALLOW_COLLISIONS',max_expansion=L,target_types=sum(target.values()),source_types=sum(source.values()),feature_coverage=expected,unsupported_target_features=[list(x) for x in unsupported],unsupported_target_types=sum(target[t] for t in unsupported),source_types_may_be_reused=True,no_shared_code_or_UD_or_language_established=True)
    return True

