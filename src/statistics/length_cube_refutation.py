"""Generalize a completed length-profile proof to sufficient length assumptions.

Input factors must be complete. Independent verification is mandatory before
using a returned cube. No uniqueness/minimum-core/historical reading claim.
"""
import time,json,collections
from src.statistics.finite_support_table_refutation_decision import _predicate_digest


def generalize_profile_negative(units,alphabet,groups,lengths,result,
                                max_codeword_length=2,max_seconds=60):
    start=time.monotonic();L=max_codeword_length
    if type(max_seconds) not in [int,float] or not 0<max_seconds<=600:raise ValueError('Bounded time required')
    if L not in [1,2] or len(lengths)!=len(units) or any(type(n) is not int or not 1<=n<=L for n in lengths):raise ValueError('Literal full length vector required')
    if result.get('status')!='IMPOSSIBLE':raise ValueError('Completed profile negative required')
    if result.get('unit_lengths')!=list(lengths):raise ValueError('Profile mismatch')
    theta=dict(zip(units,lengths));A=len(alphabet);D=sum(A**n for n in range(1,L+1))
    proof=dict(format='LENGTH_CUBE_REFUTATION_V1',predicate_sha256=_predicate_digest(units,alphabet,groups,(),L),assumptions=[])
    def finish(status,p=None,reason=None):return dict(status=status,proof=p,reason=reason,seconds=time.monotonic()-start,minimum_cardinality_claim=False)
    def expired():return time.monotonic()-start>=max_seconds
    if expired():return finish('UNKNOWN_CENSORED',reason='GENERALIZATION_TIME_CAP')
    if D<len(units):proof.update(kind='COMMON_CAPACITY',original_domain=D,unit_count=len(units));return finish('GENERALIZED',proof)
    for ell in range(1,L+1):
        us=[u for u in units if theta[u]==ell]
        if len(us)>A**ell:
            proof.update(kind='LENGTH_CAPACITY',length=ell,assumptions=[[u,ell] for u in us[:A**ell+1]])
            return finish('GENERALIZED',proof)
    r=result.get('decision',{}).get('refutation')
    if not isinstance(r,dict) or r.get('kind')!='DAG':raise ValueError('Finite DAG required for noncapacity negative')
    canonical=[];filtered=[]
    for group in groups:
        first={}
        for i,row in enumerate(group):first.setdefault(tuple(sorted(map(tuple,row))),i)
        canonical.append({i:dict(row) for row,i in first.items()})
        filtered.append([row for row in group if all(len(v)==theta[u] for u,v in row)])
    expected=_predicate_digest(units,alphabet,filtered,(),L)
    if r.get('predicate_sha256')!=expected:raise ValueError('Trace is not for exact original-factor profile subset')
    obligations=set();nodes=[]
    for node in r['nodes']:
        if expired():return finish('UNKNOWN_CENSORED',reason='GENERALIZATION_TIME_CAP')
        key=dict(node['bindings']);owners={v:u for u,v in key.items()};factor=node['factor_index'];first={tuple(sorted(k.items())):i for i,k in canonical[factor].items()};edges=[]
        for ri,child in node['children']:
            row=tuple(sorted(map(tuple,filtered[factor][ri])));edges.append([first[row],child])
        covered={i for i,c in edges}
        for i,row in canonical[factor].items():
            if any((u in key and key[u]!=v) or (v in owners and owners[v]!=u) for u,v in row.items()):continue
            if i in covered:continue
            mismatch=frozenset(u for u,v in row.items() if len(v)!=theta[u])
            if not mismatch:raise ValueError('Omitted key-compatible row in full-profile proof')
            obligations.add(mismatch)
            if len(obligations)>2000000:return finish('UNKNOWN_CENSORED',reason='OBLIGATION_CAP')
        nodes.append(dict(bindings=node['bindings'],factor_index=factor,children=edges))
    remaining=set(obligations);chosen=set()
    while remaining:
        if expired():return finish('UNKNOWN_CENSORED',reason='GENERALIZATION_TIME_CAP')
        counts=collections.Counter(u for row in remaining for u in row);u=min(counts,key=lambda u:(-counts[u],u));chosen.add(u);remaining={row for row in remaining if u not in row}
    for u in sorted(chosen,reverse=True):
        other=chosen-{u}
        if all(row&other for row in obligations):chosen=other
    proof.update(kind='DAG',assumptions=[[u,theta[u]] for u in sorted(chosen)],root_id=r['root_id'],nodes=nodes)
    if len(json.dumps(proof,ensure_ascii=False,separators=(',',':')).encode('utf8'))>67108864:return finish('UNKNOWN_CENSORED',reason='PROOF_STORAGE_CAP')
    if expired():return finish('UNKNOWN_CENSORED',reason='GENERALIZATION_TIME_CAP')
    return finish('GENERALIZED',proof)
