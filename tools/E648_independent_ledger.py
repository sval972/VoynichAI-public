"""Literal accounting of profiles, exclusions and unresolved backlog; no search."""
import math
from src.statistics.length_cube_refutation_verifier import verify_length_cube
from src.statistics.finite_support_refutation_verifier import verify_refutation

def audit_ledger(units,alphabet,groups,r,L=2):
    cubes=[];unknown=[];seen=[];positive=None;verified=0
    def proposal(p,exclusions):
        choices={(u,ell):chr(0xf0000+i*L+ell-1) for i,u in enumerate(units) for ell in range(1,L+1)}
        factors=[]
        for group in groups:
            patterns=sorted({tuple(sorted((u,len(v)) for u,v in row)) for row in group});factors.append([[[u,choices[u,ell]] for u,ell in row] for row in patterns])
        factors += [[[[u,choices[u,3-ell]]] for u,ell in cube] if L==2 else [] for cube in exclusions]
        spec=dict(unit_inventory=list(units),atom_alphabet=list(choices.values()),groups=factors,max_codeword_length=1)
        if p['private_spec'] is not None:assert p['private_spec']==spec
        if p['status']=='POSSIBLE':
            theta=p['unit_lengths'];assert len(theta)==len(units) and all(type(n) is int and 1<=n<=L for n in theta);lm=dict(zip(units,theta))
            assert all(any(all(lm[u]==len(v) for u,v in row) for row in group) for group in groups) and all(any(lm[u]!=ell for u,ell in cube) for cube in exclusions)
        elif p['status']=='IMPOSSIBLE':assert verify_refutation(**spec,refutation=p['private_result']['refutation'])['status']=='VERIFIED'
        else:assert p['status']=='UNKNOWN_CENSORED'
    for i,a in enumerate(r['attempts']):
        exclusions=[p['assumptions'] for p in cubes]+[[[u,n] for u,n in zip(units,t)] for t in unknown];p=a['proposal'];proposal(p,exclusions);assert p['status']=='POSSIBLE';t=p['unit_lengths'];assert t not in seen;seen.append(t);lm=dict(zip(units,t));d=a['profile_result'];accepted=False
        if d is not None:
            assert d['unit_lengths']==t
            if d['status']=='POSSIBLE':
                assert i==len(r['attempts'])-1 and r['status']=='POSSIBLE' and r['witness']==d['witness'];w=d['witness'];key=dict(w['bindings']);full=dict(w['full_key']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(units)
                assert set(full)==set(units) and len(full)==len(w['full_key'])==len(set(full.values())) and all(full[u]==v for u,v in key.items()) and all(len(v)==lm[u] and set(v)<=set(alphabet) for u,v in full.items())
                filtered=[[row for row in group if all(len(v)==lm[u] for u,v in row)] for group in groups]
                assert len(w['chosen_input_row_indices'])==len(groups)
                for group,ri in zip(filtered,w['chosen_input_row_indices']):assert type(ri) is int and 0<=ri<len(group) and all(key.get(u)==v for u,v in group[ri])
                n=[t.count(1),t.count(2)];s=[sum(len(v)==ell for v in key.values()) for ell in [1,2]];caps=[len(alphabet),len(alphabet)**2 if L==2 else 0]
                assert w['profile_completion_count']==math.prod(math.perm(cap-y,x-y) for cap,x,y in zip(caps,n,s)) and w['parent_unrestricted_completion_count']==math.perm(sum(len(alphabet)**ell for ell in range(1,L+1))-len(key),len(units)-len(key)) and w['unassigned_units']==[u for u in units if u not in key]
                positive=full;continue
            assert d['status'] in ['IMPOSSIBLE','UNKNOWN_CENSORED']
        v=a['cube_verification'];g=a['generalization']
        if v is not None and v['status']=='VERIFIED':
            assert d is not None and d['status']=='IMPOSSIBLE' and g['status']=='GENERALIZED';proof=g['proof'];assert all(lm[u]==ell for u,ell in proof['assumptions']);assert verify_length_cube(units,alphabet,groups,proof,max_codeword_length=L)['status']=='VERIFIED';cubes.append(proof);verified+=1;accepted=True
            discharged=[];retained=[]
            for old in unknown:
                om=dict(zip(units,old))
                (discharged if all(om[u]==ell for u,ell in proof['assumptions']) else retained).append(old)
            assert a['unknown_profiles_discharged']==discharged;unknown=retained
        if not accepted:
            assert not a['unknown_profiles_discharged'];unknown.append(t)
    assert cubes==r['verified_cubes'] and unknown==r['unknown_profiles']
    final=r['final_scheduler']
    if final is not None:
        exclusions=[p['assumptions'] for p in cubes]+[[[u,n] for u,n in zip(units,t)] for t in unknown];proposal(final['proposal'],exclusions)
    if r['status']=='IMPOSSIBLE':
        assert positive is None
        if r['stop_reason']=='EMPTY_VERIFIED_ORIGINAL_FACTOR_CUBE':assert cubes and not cubes[-1]['assumptions']
        else:assert r['stop_reason']=='VERIFIED_SCHEDULER_AND_CUBE_LEDGER' and not unknown and final['proposal']['status']=='IMPOSSIBLE' and final['verification']['status']=='VERIFIED'
    elif r['status']=='POSSIBLE':assert positive is not None and r['stop_reason'] is None
    else:assert r['status']=='UNKNOWN_CENSORED' and positive is None
    return dict(status='VERIFIED_LEDGER',positive_full_key=positive,verified_cubes=verified,unresolved_profiles=len(unknown),attempts=len(seen))
