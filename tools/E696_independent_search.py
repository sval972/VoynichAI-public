"""Direct text-level log evaluation and RNG/move replay; no factor imports."""
import math,random
from collections import Counter
from fractions import Fraction
from tools.E695_independent_literal_oracle import IndependentPrior

class DirectLogPrior:
    def __init__(self,model):self.model=model;self.cache={};self.exact=IndependentPrior(model)
    def score(self,text):
        history=['<BOS>','<BOS>'];terms=[];table=self.exact.counts;totals=self.exact.totals
        for c in list(text)+['<EOS>']:
            context=tuple(history[-2:]);pair=(context,c)
            if pair not in self.cache:self.cache[pair]=math.log(10*table.get(context,{}).get(c,0)+1)-math.log(10*totals.get(context,0)+len(self.model['alphabet']))
            terms.append(self.cache[pair]);history.append(c)
        return math.fsum(terms)

def decoded(units,alphabet,columns,key):return ''.join(alphabet[key[columns.index(u)]] for u in units)

def changed(key,i,value):
    old=list(key);new=list(old);occupants={v:j for j,v in enumerate(old)}
    if value in occupants:new[occupants[value]]=old[i]
    new[i]=value;return tuple(new)

def replay(units,alphabet,model,result):
    columns=sorted(set(units));prior=DirectLogPrior(model);exact=prior.exact;n=len(columns);A=len(alphabet);candidates=[];maxerror=0.0
    freq=Counter(units);letterfreq=Counter()
    for row in model['context_counts']:
        for c,count in row['outcomes']:
            if c in alphabet:letterfreq[c]+=count
    byunits=sorted(columns,key=lambda u:(-freq[u],u));byletters=sorted(alphabet,key=lambda c:(-letterfreq[c],c));first={u:c for u,c in zip(byunits,byletters)};frequency_key=tuple(alphabet.index(first[u]) for u in columns)
    def retain(key,restart,step,score):
        text=decoded(units,alphabet,columns,key);value=exact.score(text);candidates.append(dict(candidate_index=len(candidates),restart=restart,step=step,key_indices=list(key),projected_text=text,exact_score=dict(numerator=str(value.numerator),denominator=str(value.denominator))))
    for run in result['runs']:
        restart=run['restart'];rng=random.Random(result['seed']+1000003*restart);key=frequency_key if restart==0 else tuple(rng.sample(list(range(A)),n));assert list(key)==run['initial_key_indices'];text=decoded(units,alphabet,columns,key);score=prior.score(text);best=score;retain(key,restart,-1,score);accepted=noops=improvements=0
        for step,m in enumerate(run['moves']):
            i=rng.randrange(n);value=rng.randrange(A);coin=rng.random();T=5.0*(0.05/5.0)**(step/(result['steps_per_restart']-1) if result['steps_per_restart']>1 else 0);assert (i,value,coin,T)==(m['observed_position'],m['letter_index'],m['coin'],m['temperature']);new=changed(key,i,value);newtext=decoded(units,alphabet,columns,new);newscore=prior.score(newtext);raw=newscore-score;maxerror=max(maxerror,abs(raw-m['raw_delta']));assert abs(raw-m['raw_delta'])<1e-9;delta=0.0 if abs(raw)<=1e-10 else raw;accept=delta>=0 or coin<math.exp(delta/T);assert accept==m['accepted'];noops+=int(new==key)
            if accept:key=new;text=newtext;score=newscore;accepted+=1
            assert abs(score-m['score_after'])<1e-9
            if score>best+1e-10:best=score;retain(key,restart,step,score);improvements+=1
        assert list(key)==run['final_key_indices'] and accepted==run['accepted'] and noops==run['noops'] and improvements==run['retained_improvements']
    assert len(candidates)==len(result['retained_candidates'])
    for x,y in zip(candidates,result['retained_candidates'],strict=True):
        for field in x:assert x[field]==y[field],field
    value=lambda c:Fraction(int(c['exact_score']['numerator']),int(c['exact_score']['denominator']));best=max(map(value,candidates));winning=[c for c in candidates if value(c)==best];assert result['best_retained_exact_score']==dict(numerator=str(best.numerator),denominator=str(best.denominator));assert result['best_retained_candidate_indices']==[c['candidate_index'] for c in winning];assert result['best_retained_distinct_key_indices']==[list(k) for k in sorted({tuple(c['key_indices']) for c in winning})];assert result['best_retained_distinct_strings']==sorted({c['projected_text'] for c in winning});assert result['global_optimum_proven'] is False and result['global_uniqueness_proven'] is False
    return dict(all_proposals_decisions_candidates_verified=True,maximum_log_delta_discrepancy=maxerror,proposal_count=sum(len(r['moves']) for r in result['runs']))
