"""All injective partial keys for literal equations; no dictionary or UD assumption.

Every returned complete partial key binds exactly the units in the equations.
Full-key cylinders are disjoint and each has P(D-s,M-s) unrestricted members.
Truncated enumeration is never a negative or a complete ambiguity diagnostic.
"""
import math,time

class _Limit(Exception):pass

def enumerate_query_keys(unit_inventory,atom_alphabet,queries=(),max_codeword_length=2,
                         max_nodes=1000000,max_keys=100000,max_seconds=30):
    start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded nonnegative units required')
    if not isinstance(alphabet,(list,tuple)) or not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(c) is not str or len(c)!=1 or 0xd800<=ord(c)<=0xdfff for c in alphabet):raise ValueError('Distinct scalar alphabet required')
    if type(L) is not int or L not in [1,2]:raise ValueError('Length one or two only')
    D=sum(len(alphabet)**n for n in range(1,L+1))
    if D>2**31:raise ValueError('Qualified full code domain exceeded')
    if type(max_nodes) is not int or not 1<=max_nodes<=10000000 or type(max_keys) is not int or not 1<=max_keys<=100000:raise ValueError('Bounded positive node/key caps required')
    if type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Bounded positive seconds required')
    if not isinstance(queries,(list,tuple)) or len(queries)>32 or any(not isinstance(q,(list,tuple)) or len(q)!=2 or not isinstance(q[0],(list,tuple)) or not 1<=len(q[0])<=32 or any(type(u) is not int or u not in units for u in q[0]) or type(q[1]) is not str or not 1<=len(q[1])<=64 or not set(q[1])<=set(alphabet) for q in queries) or sum(len(q[0]) for q in queries)>256:raise ValueError('At most 32 literal equations and 256 total unit occurrences required')
    equations=sorted({(tuple(w),raw) for w,raw in queries});queried=sorted({u for w,raw in equations for u in w});s=len(queried);per_key=math.perm(D-s,len(units)-s) if D>=len(units) else 0;nodes=0;reason=None;keys=[];seen=set();key={};reverse={}
    def tick():
        nonlocal nodes,reason
        nodes+=1
        if nodes>max_nodes:reason='NODE_CAP';raise _Limit()
        if time.monotonic()-start>=max_seconds:reason='TIME_CAP';raise _Limit()
    def align(word,raw,i,j):
        tick();remaining=len(word)-i;left=len(raw)-j
        if not remaining:
            if not left:yield None
            return
        if not remaining<=left<=L*remaining:return
        u=word[i]
        if u in key:
            v=key[u]
            if raw.startswith(v,j):yield from align(word,raw,i+1,j+len(v))
        else:
            for n in range(1,min(L,left)+1):
                v=raw[j:j+n]
                if v in reverse:continue
                key[u]=v;reverse[v]=u
                try:yield from align(word,raw,i+1,j+n)
                finally:del key[u];del reverse[v]
    def join(index):
        nonlocal reason
        tick()
        if index==len(equations):
            assignment=tuple(sorted(key.items()));assert set(key)==set(queried)
            if assignment not in seen:
                if len(keys)>=max_keys:reason='KEY_CAP';raise _Limit()
                seen.add(assignment);keys.append([list(p) for p in assignment])
            return
        word,raw=equations[index]
        for _ in align(word,raw,0,0):join(index+1)
    if per_key:
        # Canonical ordering is an execution choice, never an added equation.
        equations.sort(key=lambda q:(math.comb(len(q[0]),len(q[1])-len(q[0])) if L==2 and len(q[0])<=len(q[1])<=2*len(q[0]) else 1,-len(set(q[0])),q))
        try:join(0)
        except _Limit:pass
    keys.sort();complete=reason is None;count=len(keys)*per_key
    return dict(status='COMPLETE' if complete else 'CENSORED',enumeration_complete=complete,ordinary_answer='POSSIBLE' if keys else 'IMPOSSIBLE' if complete else 'UNKNOWN_CENSORED',bindings=keys,queried_units=queried,unassigned_units=[u for u in units if u not in queried],original_domain=D,partial_keys=len(keys),unrestricted_completions_per_partial_key=per_key,unrestricted_full_completion_count=count if complete else None,unrestricted_full_completion_count_lower_bound=count,stop_reason=reason,nodes=nodes,seconds=time.monotonic()-start,no_dictionary_or_global_UD_assumption=True,full_counts_not_UD_counts=True)
