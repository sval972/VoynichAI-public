"""Retrospective arithmetic on frozen traces; no inference/search imports."""
from collections import Counter
from math import fsum,isfinite


def stage_record(obj, nested=None):
    if obj is None:
        return dict(status='NOT_RUN',reason=None,seconds=0.0,nodes=None,states=None)
    seconds=obj['seconds']
    if not isinstance(seconds,(int,float)) or not isfinite(seconds) or seconds<0:
        raise ValueError('Nonnegative finite recorded time required')
    d=obj.get(nested) if nested else obj
    return dict(status=obj['status'],reason=obj.get('stop_reason',obj.get('reason')),
                seconds=seconds,nodes=None if d is None else d.get('nodes'),
                states=None if d is None else d.get('states'))


def diagnose(units, teacher_key, intended_words, result):
    """Do not mistake unused teacher padding or a missing proposal for recovery."""
    units=list(units);key=dict(teacher_key);observed={u for word in intended_words for u in word}
    if len(set(units))!=len(units) or set(key)!=set(units) or not observed<=set(units):
        raise ValueError('Exact original teacher/unit scope required')
    theta={u:len(key[u]) for u in units}
    if any(n not in (1,2) for n in theta.values()):raise ValueError('L1/L2 only')
    attempts=[];cube_sizes=Counter();discharged=0;temporary=[]
    time_parts=dict(proposal=0.0,exact_profile=0.0,generalization=0.0,
                    cube_verification=0.0,final_proof_verification=0.0)
    nested_proposal_seconds=0.0
    for i,a in enumerate(result['attempts']):
        p=a['proposal'];t=p['unit_lengths']
        if p['status']!='POSSIBLE' or len(t)!=len(units) or any(n not in (1,2) for n in t):
            raise ValueError('Only actual full proposals may be attempts')
        lm=dict(zip(units,t));all_distance=sum(lm[u]!=theta[u] for u in units)
        observed_distance=sum(lm[u]!=theta[u] for u in observed)
        stages=dict(proposal=stage_record(p,'private_result'),
                    exact_profile=stage_record(a['profile_result'],'decision'),
                    generalization=stage_record(a['generalization']),
                    cube_verification=stage_record(a['cube_verification']))
        private=p.get('private_result')
        if private is not None:
            if private['seconds']>p['seconds']+1e-5:raise ValueError('Private time exceeds enclosing proposal')
            nested_proposal_seconds+=private['seconds']
        for name,s in stages.items():time_parts[name]+=s['seconds']
        accepted=a['cube_verification'] is not None and a['cube_verification']['status']=='VERIFIED'
        if accepted:
            assumptions=a['generalization']['proof']['assumptions']
            if all(theta[u]==ell for u,ell in assumptions):raise ValueError('Cube wrongly excludes planted teacher')
            cube_sizes[len(assumptions)]+=1
            removed=[t0 for t0 in temporary if all(dict(zip(units,t0))[u]==ell for u,ell in assumptions)]
            if removed!=a['unknown_profiles_discharged']:raise ValueError('Discharge ledger mismatch')
            temporary=[t0 for t0 in temporary if t0 not in removed];discharged+=len(removed)
        elif a['profile_result'] is None or a['profile_result']['status']!='POSSIBLE':
            if a['unknown_profiles_discharged']:raise ValueError('Discharge without accepted proof')
            temporary.append(t)
        attempts.append(dict(index=i,all_unit_distance=all_distance,
                             observed_unit_distance=observed_distance,
                             proposed_double_units=t.count(2),stages=stages,
                             cube_size=len(a['generalization']['proof']['assumptions']) if accepted else None,
                             discharged=len(a['unknown_profiles_discharged'])))
    if temporary!=result['unknown_profiles']:raise ValueError('Final temporary backlog mismatch')
    if sum(cube_sizes.values())!=len(result['verified_cubes']):raise ValueError('Accepted cube ledger mismatch')
    final=result.get('final_scheduler');final_stages=None
    if final is not None:
        p=final['proposal'];final_stages=dict(proposal=stage_record(p,'private_result'),
                                            verification=stage_record(final['verification']))
        time_parts['proposal']+=final_stages['proposal']['seconds']
        time_parts['final_proof_verification']+=final_stages['verification']['seconds']
        if p.get('private_result') is not None:
            if p['private_result']['seconds']>p['seconds']+1e-5:raise ValueError('Nested time')
            nested_proposal_seconds+=p['private_result']['seconds']
    total=result['seconds'];accounted=fsum(time_parts.values());residual=total-accounted
    if not isfinite(total) or total<0 or residual < -1e-5:raise ValueError('Inconsistent nonoverlapping timing')
    time_parts['residual_filter_bookkeeping']=residual
    def first_or_best(field,best=False):
        return (min(x[field] for x in attempts) if best else attempts[0][field]) if attempts else None
    return dict(status=result['status'],stop_reason=result['stop_reason'],units=len(units),
                observed_units=len(observed),teacher_double_units=sum(n==2 for n in theta.values()),
                attempts=attempts,first_all_unit_distance=first_or_best('all_unit_distance'),
                best_all_unit_distance=first_or_best('all_unit_distance',True),
                first_observed_unit_distance=first_or_best('observed_unit_distance'),
                best_observed_unit_distance=first_or_best('observed_unit_distance',True),
                teacher_all_lengths_ever_proposed=any(a['all_unit_distance']==0 for a in attempts),
                teacher_observed_lengths_ever_proposed=any(a['observed_unit_distance']==0 for a in attempts),
                cube_sizes={str(k):v for k,v in sorted(cube_sizes.items())},
                verified_cubes=len(result['verified_cubes']),unresolved_profiles=len(temporary),
                discharges=discharged,final_stages=final_stages,seconds=total,
                time_partition=time_parts,nested_private_proposal_seconds=nested_proposal_seconds)


def aggregate(cases):
    stages={};stop=Counter();hist=Counter();times=Counter()
    for c in cases:
        stop[str(c['stop_reason'])]+=1;hist.update(c['cube_sizes']);times.update(c['time_partition'])
        for a in c['attempts']:
            for name,s in a['stages'].items():
                stages.setdefault(name,Counter())[s['status']+'|'+str(s['reason'])]+=1
        if c['final_stages'] is not None:
            for name,s in c['final_stages'].items():
                stages.setdefault('final_'+name,Counter())[s['status']+'|'+str(s['reason'])]+=1
    return dict(cases=len(cases),attempts=sum(len(c['attempts']) for c in cases),
                cases_without_proposals=sum(not c['attempts'] for c in cases),
                teacher_all_lengths_ever_proposed=sum(c['teacher_all_lengths_ever_proposed'] for c in cases),
                teacher_observed_lengths_ever_proposed=sum(c['teacher_observed_lengths_ever_proposed'] for c in cases),
                verified_cubes=sum(c['verified_cubes'] for c in cases),
                unresolved_profiles=sum(c['unresolved_profiles'] for c in cases),
                discharges=sum(c['discharges'] for c in cases),stop_reasons=dict(stop),
                stage_counts={k:dict(v) for k,v in stages.items()},cube_sizes=dict(hist),
                time_partition=dict(times),case_seconds=fsum(c['seconds'] for c in cases),
                nested_private_proposal_seconds=fsum(c['nested_private_proposal_seconds'] for c in cases))
