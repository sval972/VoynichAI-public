"""Necessary length-pattern relaxation using distinct private Boolean codes.

Excluded cubes are supplied constraints, not verified discoveries here. Generic
private-domain completion counts do not count original keys or length profiles.
"""
import math,time
from src.statistics.finite_support_table_refutation_decision import decide_tables


def propose_length_profile(unit_inventory,groups,excluded_cubes=(),max_codeword_length=2,
                           max_compile_seconds=30,max_seconds=15,max_nodes=100000,max_states=100000):
    start=time.monotonic();units=unit_inventory;L=max_codeword_length
    if not isinstance(units,(list,tuple)) or not 1<=len(units)<=64 or any(type(u) is not int or u<0 for u in units) or len(set(units))!=len(units):raise ValueError('Distinct literal units required')
    if type(L) is not int or L not in [1,2]:raise ValueError('Qualified L1/L2 required')
    if type(max_compile_seconds) not in [int,float] or not math.isfinite(max_compile_seconds) or not 0<max_compile_seconds<=600:raise ValueError('Bounded compilation time required')
    if (not isinstance(groups,(list,tuple)) or not isinstance(excluded_cubes,(list,tuple)) or len(groups)+len(excluded_cubes)>128 or any(not isinstance(g,(list,tuple)) or len(g)>100000 for g in groups) or sum(map(len,groups))>1000000):raise ValueError('Bounded original factors and exclusions required')
    uset=set(units);patterns=[]
    def finish(status,spec=None,r=None,profile=None,reason=None):return dict(status=status,unit_lengths=profile,private_spec=spec,private_result=r,stop_reason=reason,seconds=time.monotonic()-start,necessary_condition_only=True,no_original_key_or_profile_count_claim=True,exclusions_are_supplied_constraints_not_verified_here=True)
    def expired():return time.monotonic()-start>=max_compile_seconds
    for group in groups:
        pset=set()
        for row in group:
            if not isinstance(row,(list,tuple)) or len(row)>64 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not str or not 1<=len(p[1])<=L for p in row):raise ValueError('Literal bounded original rows required')
            key=dict(row)
            if len(key)!=len(row) or len(key)!=len(set(key.values())):raise ValueError('Injective original row required')
            pset.add(tuple(sorted((u,len(v)) for u,v in key.items())))
            if expired():return finish('UNKNOWN_CENSORED',reason='LENGTH_PROJECTION_TIME_CAP')
        patterns.append(sorted(pset))
    for cube in excluded_cubes:
        if not isinstance(cube,(list,tuple)) or len(cube)>len(units) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or p[0] not in uset or type(p[1]) is not int or not 1<=p[1]<=L for p in cube) or len(dict(cube))!=len(cube):raise ValueError('Distinct typed length assumptions required')
        patterns.append([((u,3-ell),) for u,ell in cube] if L==2 else [])
    if expired():return finish('UNKNOWN_CENSORED',reason='LENGTH_PROJECTION_TIME_CAP')
    choices={(u,ell):chr(0xf0000+i*L+ell-1) for i,u in enumerate(units) for ell in range(1,L+1)}
    factors=[[[[u,choices[u,ell]] for u,ell in row] for row in group] for group in patterns]
    spec=dict(unit_inventory=list(units),atom_alphabet=list(choices.values()),groups=factors,max_codeword_length=1)
    if expired():return finish('UNKNOWN_CENSORED',reason='LENGTH_PROJECTION_TIME_CAP')
    r=decide_tables(**spec,max_nodes=max_nodes,max_states=max_states,max_seconds=max_seconds)
    if r['status']!='POSSIBLE':return finish(r['status'],spec,r,reason=r['stop_reason'])
    inverse={v:(u,ell) for (u,ell),v in choices.items()};profile={u:1 for u in units}
    for u,v in r['witness']['bindings']:
        owner,ell=inverse[v];assert owner==u;profile[u]=ell
    assert all(any(all(profile[u]==ell for u,ell in row) for row in group) for group in patterns)
    return finish('POSSIBLE',spec,r,[profile[u] for u in units])
