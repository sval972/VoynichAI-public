"""Bounded unanchored key search; missing-space objective, interval-ranked records."""
import math,random
from src.statistics.unanchored_literal_search import CipherFactors
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior
from src.statistics.scaled_boundary_interval import ScaledBoundaryInterval,interval_fractions
TOL=1e-10

def retained_frontier(candidates):
    if not candidates:raise ValueError('At least one retained candidate required')
    unique={}
    for c in candidates:
        key=tuple(c['key_indices'])
        if key in unique:
            if unique[key]['probability_interval']!=c['probability_interval'] or unique[key]['projected_text']!=c['projected_text']:raise ValueError('Repeated key has inconsistent score/text')
            unique[key]['candidate_indices'].append(c['candidate_index'])
        else:unique[key]=dict(key_indices=list(key),projected_text=c['projected_text'],probability_interval=c['probability_interval'],candidate_indices=[c['candidate_index']])
    maximum_lower=max(interval_fractions(c['probability_interval'])[0] for c in unique.values());possible=[unique[key] for key in sorted(unique) if interval_fractions(unique[key]['probability_interval'])[1]>=maximum_lower]
    return dict(possible_best_retained=possible,retained_distinct_keys=len(unique),retained_order_status='PROVEN_SINGLE_RETAINED_KEY' if len(possible)==1 else 'UNRESOLVED_RETAINED_ORDER',global_optimum_proven=False,global_uniqueness_proven=False,overlap_not_called_equality=True)

def search_space_aware(units,alphabet,model,seed,restarts,steps,record_moves=True):
    if any(type(v) is not int for v in [seed,restarts,steps]) or restarts<1 or steps<1:raise ValueError('Integer seed and positive budgets required')
    if ' ' in alphabet:raise ValueError('Candidate letters must exclude SPACE')
    maps=CipherFactors(units,alphabet,model);prior=SoftBoundaryPrior(model);interval=ScaledBoundaryInterval(model);candidates=[];runs=[];bound_cache={}
    def retain(key,restart,step,score):
        text=maps.text(key)
        if key not in bound_cache:bound_cache[key]=interval.bound(text,256)
        candidates.append(dict(candidate_index=len(candidates),restart=restart,step=step,key_indices=list(key),projected_text=text,approximate_log_mass=score,probability_interval=bound_cache[key]))
    for restart in range(restarts):
        rng=random.Random(seed+1000003*restart);key=maps.frequency_key() if restart==0 else tuple(rng.sample(range(maps.A),maps.n));initial=list(key);score=prior.log_mass(maps.text(key));best=score;retain(key,restart,-1,score);moves=[];accepted=noops=improvements=0
        for step in range(steps):
            i=rng.randrange(maps.n);value=rng.randrange(maps.A);coin=rng.random();temperature=5.0*(0.05/5.0)**(step/(steps-1) if steps>1 else 0);new,_=maps.proposal(key,i,value);newscore=prior.log_mass(maps.text(new));raw=newscore-score;delta=0.0 if abs(raw)<=TOL else raw;accept=delta>=0 or coin<math.exp(delta/temperature);noops+=int(new==key)
            if accept:key=new;score=newscore;accepted+=1
            if score>best+TOL:best=score;retain(key,restart,step,score);improvements+=1
            if record_moves:moves.append(dict(step=step,observed_position=i,letter_index=value,coin=coin,temperature=temperature,raw_delta=raw,decision_delta=delta,accepted=accept,score_after=score))
        runs.append(dict(restart=restart,rng_seed=seed+1000003*restart,initial_key_indices=initial,final_key_indices=list(key),proposals=steps,accepted=accepted,noops=noops,retained_improvements=improvements,moves=moves))
    frontier=retained_frontier(candidates)
    return dict(status='BOUNDED_HEURISTIC_COMPLETE',observed_columns=maps.columns,candidate_alphabet=alphabet,observed_units=maps.n,no_unobserved_cipher_padding=True,seed=seed,restarts=restarts,steps_per_restart=steps,temperature_start=5.0,temperature_end=0.05,zero_tolerance=TOL,probability_precision_bits=256,runs=runs,retained_candidates=candidates,**frontier,full_log_mass_recomputed_per_proposal=True,teacher_or_target_received=False)
