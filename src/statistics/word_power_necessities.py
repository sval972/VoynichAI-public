"""Repeated-block necessities under constant nonerasing word encoders."""
def word_power(sequence):
    if not isinstance(sequence,(str,list,tuple)) or not sequence or len(sequence)>256:
        raise ValueError('Nonempty bounded literal unit sequence required')
    seq=list(sequence);n=len(seq)
    for period in range(1,n+1):
        if n%period==0 and all(seq[i]==seq[i%period] for i in range(n)):
            return dict(length=n,maximal_exponent=n//period,primitive_root_length=period,primitive_root=seq[:period])
    raise AssertionError('Whole sequence must be its own root')

def valid_feature(k):
    return isinstance(k,tuple) and len(k)==2 and all(type(v) is int for v in k) and 1<=k[1]<=k[0]<=256 and k[0]%k[1]==0

def power_eligible(target,source,L,direction):
    r,en=target;ell,ep=source
    if direction=='PLAIN_TO_NATIVE':return ell<=r<=L*ell and en%ep==0
    if direction in ('NATIVE_TO_PLAIN_WITH_UD','NATIVE_TO_PLAIN_ALLOW_COLLISIONS'):return r<=ell<=L*r and ep%en==0
    raise ValueError('Declared direction required')

"""Capacity relaxation for length-compatible distinct word types; not decoding."""
from collections import deque

def match_word_feature_capacity(target_length_counts,source_length_counts,max_expansion=2,direction="PLAIN_TO_NATIVE"):
    if direction not in ("PLAIN_TO_NATIVE","NATIVE_TO_PLAIN_WITH_UD"):raise ValueError("Matching requires explicit word-injective necessity")
    L=max_expansion
    if type(L) is not int or L not in (1,2,4):raise ValueError('Fixed qualified expansion bounds1/2/4')
    def parse(d):
        if not isinstance(d,dict) or len(d)>256 or any(not valid_feature(k) or type(v) is not int or not 1<=v<=100000 for k,v in d.items()) or sum(d.values())>100000:raise ValueError('Bounded positive integer type-length histograms')
        return dict(sorted(d.items()))
    target=parse(target_length_counts);source=parse(source_length_counts);rs=list(target);ells=list(source);T=sum(target.values());sid=0;rid={r:i+1 for i,r in enumerate(rs)};eid={ell:i+1+len(rs) for i,ell in enumerate(ells)};sink=1+len(rs)+len(ells);graph=[[] for _ in range(sink+1)];references={};INF=T+1
    def edge(a,b,cap):
        forward=[b,len(graph[b]),cap,cap];reverse=[a,len(graph[a]),0,0];graph[a].append(forward);graph[b].append(reverse);return forward
    for r,n in target.items():edge(sid,rid[r],n)
    for ell,n in source.items():edge(eid[ell],sink,n)
    for r in rs:
        for ell in ells:
            if power_eligible(r,ell,L,direction):references[r,ell]=edge(rid[r],eid[ell],INF)
    flow=0
    while True:
        level=[-1]*len(graph);level[sid]=0;q=deque([sid])
        while q:
            v=q.popleft()
            for to,rev,cap,original in graph[v]:
                if cap and level[to]<0:level[to]=level[v]+1;q.append(to)
        if level[sink]<0:break
        pointers=[0]*len(graph)
        def push(v,amount):
            if v==sink:return amount
            while pointers[v]<len(graph[v]):
                e=graph[v][pointers[v]]
                if e[2]>0 and level[e[0]]==level[v]+1:
                    sent=push(e[0],min(amount,e[2]))
                    if sent:e[2]-=sent;graph[e[0]][e[1]][2]+=sent;return sent
                pointers[v]+=1
            return 0
        while True:
            sent=push(sid,INF)
            if not sent:break
            flow+=sent
    assignment=[[list(r),list(ell),e[3]-e[2]] for (r,ell),e in references.items() if e[3]>e[2]]
    hall=None
    if flow<T:
        subset=[r for r in rs if level[rid[r]]>=0];neighbors=[ell for ell in ells if any(power_eligible(r,ell,L,direction) for r in subset)];demand=sum(target[r] for r in subset);capacity=sum(source[ell] for ell in neighbors);assert demand>capacity and demand-capacity==T-flow
        hall=dict(target_features=[list(x) for x in subset],source_neighbor_features=[list(x) for x in neighbors],target_types=demand,source_neighbor_types=capacity,deficit=demand-capacity)
    return dict(direction=direction,status='FEATURE_RELAXATION_FEASIBLE' if flow==T else 'FEATURE_RELAXATION_EXCLUDED',max_expansion=L,target_types=T,source_types=sum(source.values()),maximum_matched_types=flow,feature_bin_assignment=assignment,hall_certificate=hall,no_encoding_key_meaning_or_language_established=True)

def collision_allowed_power_coverage(target,source,L=2):
    if type(L) is not int or L not in (1,2,4):raise ValueError('Qualified bound required')
    for d in [target,source]:
        if not isinstance(d,dict) or len(d)>256 or any(not valid_feature(k) or type(v) is not int or not 1<=v<=100000 for k,v in d.items()) or sum(d.values())>100000:
            raise ValueError('Bounded feature/type histogram required')
    rows=[dict(target_feature=list(r),target_types=target[r],eligible_source_features=[list(ell) for ell in sorted(source) if power_eligible(r,ell,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')]) for r in sorted(target)]
    unsupported=[r for r in sorted(target) if not any(power_eligible(r,ell,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS') for ell in source)]
    return dict(status='FEATURE_COVERAGE_EXCLUDED' if unsupported else 'FEATURE_COVERAGE_PASSED',direction='NATIVE_TO_PLAIN_ALLOW_COLLISIONS',max_expansion=L,target_types=sum(target.values()),source_types=sum(source.values()),feature_coverage=rows,unsupported_target_features=[list(x) for x in unsupported],unsupported_target_types=sum(target[r] for r in unsupported),source_types_may_be_reused=True,no_shared_code_or_UD_or_language_established=True)
