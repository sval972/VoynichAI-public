import random,math
from collections import Counter
from fractions import Fraction
from tools.E701_independent_matrix_prior import MatrixSpacePrior
from tools.E700_fraction_grid_oracle import FractionGridOracle
from tools.E696_independent_search import changed,decoded

def endpoints(r):
    factor=Fraction(2**r['binary_exponent']) if r['binary_exponent']>=0 else Fraction(1,2**(-r['binary_exponent']));return r['lower_integer']*factor,r['upper_integer']*factor

def replay_space(units,alphabet,model,result):
    columns=sorted(set(units));n=len(columns);A=len(alphabet);matrix=MatrixSpacePrior(model);bounds=FractionGridOracle(model);counts=Counter(units);freq=Counter();expected=[];cache={};maxerror=0.0
    for row in model['context_counts']:
        for c,count in row['outcomes']:
            if c in alphabet:freq[c]+=count
    letters=sorted(alphabet,key=lambda c:(-freq[c],c));ranked=sorted(columns,key=lambda c:(-counts[c],c));initialmap=dict(zip(ranked,letters));frequency=tuple(alphabet.index(initialmap[u]) for u in columns)
    def retain(key,restart,step,score):
        text=decoded(units,alphabet,columns,key)
        if key not in cache:cache[key]=bounds.bound(text,256)
        expected.append(dict(candidate_index=len(expected),restart=restart,step=step,key_indices=list(key),projected_text=text,probability_interval=cache[key]))
    for run in result['runs']:
        restart=run['restart'];rng=random.Random(result['seed']+1000003*restart);key=frequency if restart==0 else tuple(rng.sample(range(A),n));assert list(key)==run['initial_key_indices'];score=matrix.log_mass(decoded(units,alphabet,columns,key));best=score;retain(key,restart,-1,score);accepted=noops=improvements=0
        for step,m in enumerate(run['moves']):
            i=rng.randrange(n);value=rng.randrange(A);coin=rng.random();T=5.0*(0.05/5.0)**(step/(result['steps_per_restart']-1) if result['steps_per_restart']>1 else 0);assert (i,value,coin,T)==(m['observed_position'],m['letter_index'],m['coin'],m['temperature']);new=changed(key,i,value);newscore=matrix.log_mass(decoded(units,alphabet,columns,new));raw=newscore-score;maxerror=max(maxerror,abs(raw-m['raw_delta']));assert abs(raw-m['raw_delta'])<1e-9;delta=0.0 if abs(raw)<=1e-10 else raw;accept=delta>=0 or coin<math.exp(delta/T);assert accept==m['accepted'];noops+=int(new==key)
            if accept:key=new;score=newscore;accepted+=1
            assert abs(score-m['score_after'])<1e-9
            if score>best+1e-10:best=score;retain(key,restart,step,score);improvements+=1
        assert list(key)==run['final_key_indices'] and accepted==run['accepted'] and noops==run['noops'] and improvements==run['retained_improvements']
    assert len(expected)==len(result['retained_candidates']);unique={}
    for x,y in zip(expected,result['retained_candidates'],strict=True):
        for k,v in x.items():assert y[k]==v,k
        key=tuple(x['key_indices'])
        if key not in unique:unique[key]=dict(key_indices=x['key_indices'],projected_text=x['projected_text'],probability_interval=x['probability_interval'],candidate_indices=[])
        unique[key]['candidate_indices'].append(x['candidate_index'])
    lower=max(endpoints(c['probability_interval'])[0] for c in unique.values());frontier=[unique[k] for k in sorted(unique) if endpoints(unique[k]['probability_interval'])[1]>=lower];assert frontier==result['possible_best_retained'];assert result['retained_distinct_keys']==len(unique);assert result['retained_order_status']==('PROVEN_SINGLE_RETAINED_KEY' if len(frontier)==1 else 'UNRESOLVED_RETAINED_ORDER');assert not result['global_optimum_proven'] and not result['global_uniqueness_proven']
    return dict(all_proposals_candidates_bounds_and_frontier_verified=True,proposal_count=sum(len(r['moves']) for r in result['runs']),maximum_log_delta_discrepancy=maxerror)
