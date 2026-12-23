# E648 v2: positive callee budgets; raw remaining-time guards preserved.
"""Proof-guided finite table search; complete original factors are prerequisite.

Unverified/unfinished profiles stay temporary and cannot justify parent exclusion.
Only ordinary existence, with explicit positive full keys and a proof ledger.
"""
import time,math
from src.statistics.length_profile_scheduler import propose_length_profile
from src.statistics.fixed_length_refutation_support import decide_fixed_length_tables,_scope
from src.statistics.length_cube_refutation import generalize_profile_negative
from src.statistics.length_cube_refutation_verifier import verify_length_cube
from src.statistics.finite_support_refutation_verifier import verify_refutation


def search_length_profiles(units,alphabet,groups,max_codeword_length=2,max_profiles=32,
                           max_seconds=60,max_nodes=100000,max_states=100000,
                           exact_max_nodes=100000,exact_max_states=100000):
    start=time.monotonic();L=max_codeword_length
    _scope(units,alphabet,L,[1]*len(units))
    if type(max_profiles) is not int or not 1<=max_profiles<=64 or type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=1200:raise ValueError('Bounded whole-loop resources required')
    if not isinstance(groups,(list,tuple)) or len(groups)>64 or len(groups)+max_profiles>128:raise ValueError('Qualified parent and learned-factor budget required')
    aset=set(alphabet);attempts=[];cubes=[];unknown=[];final=None
    def finish(status,reason,w=None):return dict(status=status,stop_reason=reason,witness=w,attempts=attempts,verified_cubes=cubes,unknown_profiles=unknown,final_scheduler=final,seconds=time.monotonic()-start,complete_original_factors_required=True,no_unknown_to_permanent_promotion=True,no_UD_language_or_reading_claim=True)
    def remaining():return max_seconds-(time.monotonic()-start)
    def budget(cap):return max(1e-12,min(cap,remaining()))
    # Validate symbols in every row, including rows absent from the first profile.
    for group in groups:
        for row in group:
            if any(type(v) is not str or not set(v)<=aset for u,v in row):raise ValueError('Original literal alphabet required')
    for i in range(max_profiles):
        if remaining()<=0:return finish('UNKNOWN_CENSORED','CASE_TIME_CAP')
        exclusions=[p['assumptions'] for p in cubes]+[[[u,ell] for u,ell in zip(units,t)] for t in unknown]
        p=propose_length_profile(units,groups,exclusions,max_codeword_length=L,max_compile_seconds=budget(5),max_seconds=max(1e-12,budget(5)),max_nodes=max_nodes,max_states=max_states)
        if p['status']!='POSSIBLE':
            final=dict(proposal=p,verification=None)
            if p['status']=='IMPOSSIBLE' and remaining()>0:
                v=verify_refutation(**p['private_spec'],refutation=p['private_result']['refutation'],max_seconds=budget(15));final['verification']=v
                if v['status']=='VERIFIED':return finish('UNKNOWN_CENSORED' if unknown else 'IMPOSSIBLE','SCHEDULER_EXHAUSTED_WITH_UNKNOWN_BACKLOG' if unknown else 'VERIFIED_SCHEDULER_AND_CUBE_LEDGER')
            return finish('UNKNOWN_CENSORED','SCHEDULER_OR_VERIFICATION_CENSORED')
        t=p['unit_lengths'];assert t not in [r['proposal']['unit_lengths'] for r in attempts]
        rec=dict(proposal=p,profile_result=None,generalization=None,cube_verification=None,unknown_profiles_discharged=[]);attempts.append(rec)
        if remaining()<=0:unknown.append(t);return finish('UNKNOWN_CENSORED','CASE_TIME_CAP')
        lm=dict(zip(units,t));filtered=[[row for row in group if all(len(v)==lm[u] for u,v in row)] for group in groups]
        if remaining()<=0:unknown.append(t);return finish('UNKNOWN_CENSORED','CASE_TIME_CAP')
        r=decide_fixed_length_tables(units,alphabet,filtered,t,max_codeword_length=L,max_seconds=budget(15),max_nodes=exact_max_nodes,max_states=exact_max_states);rec['profile_result']=r
        if r['status']=='POSSIBLE':return finish('POSSIBLE',None,r['witness'])
        if r['status']=='IMPOSSIBLE' and remaining()>0:
            g=generalize_profile_negative(units,alphabet,groups,t,r,max_codeword_length=L,max_seconds=budget(15));rec['generalization']=g
            if g['status']=='GENERALIZED' and remaining()>0:
                v=verify_length_cube(units,alphabet,groups,g['proof'],max_codeword_length=L,max_seconds=budget(15));rec['cube_verification']=v
                if v['status']=='INVALID':raise ValueError('Invalid generated length cube')
                if v['status']=='VERIFIED':
                    proof=g['proof'];assert all(lm[u]==ell for u,ell in proof['assumptions']);cubes.append(proof);retained=[]
                    for prior in unknown:
                        pm=dict(zip(units,prior))
                        if all(pm[u]==ell for u,ell in proof['assumptions']):rec['unknown_profiles_discharged'].append(prior)
                        else:retained.append(prior)
                    unknown=retained
                    if not proof['assumptions']:return finish('IMPOSSIBLE','EMPTY_VERIFIED_ORIGINAL_FACTOR_CUBE')
                    continue
        unknown.append(t)
    return finish('UNKNOWN_CENSORED','PROFILE_ATTEMPT_CAP')
