"""Bounded approximate exploration; exact preference only among retained keys."""
from collections import Counter
import math,random
from src.statistics.anchored_literal_prior import ProductCountPrior
from src.statistics.exact_char_prior import fraction_record
ZERO_TOLERANCE=1e-10

class CipherFactors:
    def __init__(self,units,alphabet,model):
        if not isinstance(units,list) or not units or any(not isinstance(u,str) or not u for u in units):raise ValueError('Nonempty explicit opaque units required')
        if not isinstance(alphabet,list) or not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Unique explicit character alphabet required')
        self.exact=ProductCountPrior(model)
        if self.exact.order!=2:raise ValueError('Fixed order2 required')
        if not set(alphabet)<=self.exact.outcomes:raise ValueError('Candidate alphabet outside model alphabet')
        self.units=list(units);self.alphabet=list(alphabet);self.columns=sorted(set(units));self.n=len(self.columns);self.A=len(alphabet)
        if self.n>self.A:raise ValueError('More observed units than candidate letters')
        index={u:i for i,u in enumerate(self.columns)};sequence=[-1,-1]+[index[u] for u in units]+[-2];counts=Counter(tuple(sequence[i-2:i+1]) for i in range(2,len(sequence)));self.factors=sorted(counts);self.weights=[counts[f] for f in self.factors];self.incident=[{j for j,f in enumerate(self.factors) if i in f} for i in range(self.n)];self.logs={};self.frequency=Counter(units)
    def check_key(self,key):
        if len(key)!=self.n or len(set(key))!=len(key) or any(type(v) is not int or not 0<=v<self.A for v in key):raise ValueError('One injective value per observed unit required')
    def text(self,key):
        self.check_key(key);mapping={u:self.alphabet[key[i]] for i,u in enumerate(self.columns)};return ''.join(mapping[u] for u in self.units)
    def factor_value(self,j,key):
        factor=self.factors[j];mapped=tuple(v if v<0 else key[v] for v in factor)
        if mapped not in self.logs:
            values=['<BOS>' if v==-1 else '<EOS>' if v==-2 else self.alphabet[v] for v in mapped];ctx=tuple(values[:2]);symbol=values[2];n=10*self.exact.counts.get(ctx,{}).get(symbol,0)+1;d=10*self.exact.totals.get(ctx,0)+self.exact.V;self.logs[mapped]=math.log(n)-math.log(d)
        return self.weights[j]*self.logs[mapped]
    def contributions(self,key):self.check_key(key);return [self.factor_value(j,key) for j in range(len(self.factors))]
    def log_score(self,key):return math.fsum(self.contributions(key))
    def proposal(self,key,i,value):
        self.check_key(key)
        if type(i) is not int or not 0<=i<self.n or type(value) is not int or not 0<=value<self.A:raise ValueError('Observed position and alphabet value required')
        new=list(key)
        if key[i]==value:return tuple(key),[]
        changed=[i]
        if value in key:
            j=key.index(value);new[j]=key[i];changed.append(j)
        new[i]=value;return tuple(new),changed
    def delta(self,key,old,i,value):
        new,changed=self.proposal(key,i,value);affected=set().union(*(self.incident[j] for j in changed)) if changed else set();updates={j:self.factor_value(j,new) for j in sorted(affected)};return math.fsum(v-old[j] for j,v in updates.items()),new,updates
    def frequency_key(self):
        totals=Counter()
        for table in self.exact.counts.values():
            for c,n in table.items():
                if c in self.alphabet:totals[c]+=n
        letters=sorted(range(self.A),key=lambda i:(-totals[self.alphabet[i]],self.alphabet[i]));units=sorted(range(self.n),key=lambda i:(-self.frequency[self.columns[i]],self.columns[i]));key=[None]*self.n
        for u,v in zip(units,letters):key[u]=v
        return tuple(key)

def search_unanchored(units,alphabet,model,seed,restarts,steps,T_start=5.0,T_end=0.05,record_moves=True):
    if any(type(v) is not int for v in [seed,restarts,steps]) or restarts<1 or steps<1:raise ValueError('Integer seed and positive restart/step counts required')
    if any(not isinstance(t,(int,float)) or not math.isfinite(t) or t<=0 for t in [T_start,T_end]):raise ValueError('Finite positive temperatures required')
    factors=CipherFactors(units,alphabet,model);runs=[];candidates=[];max_drift=0.0
    def retain(key,restart,step,score):
        text=factors.text(key);candidates.append(dict(candidate_index=len(candidates),restart=restart,step=step,key_indices=list(key),projected_text=text,approximate_log_score=score,exact_score=fraction_record(factors.exact.score(text))))
    for restart in range(restarts):
        rng=random.Random(seed+1000003*restart);key=factors.frequency_key() if restart==0 else tuple(rng.sample(range(factors.A),factors.n));initial=list(key);contrib=factors.contributions(key);score=math.fsum(contrib);local_best=score;retain(key,restart,-1,score);moves=[];accepted=noops=improvements=0
        for step in range(steps):
            i=rng.randrange(factors.n);value=rng.randrange(factors.A);coin=rng.random();temperature=T_start*(T_end/T_start)**(step/(steps-1) if steps>1 else 0);raw,new,updates=factors.delta(key,contrib,i,value);delta=0.0 if abs(raw)<=ZERO_TOLERANCE else raw;accept=delta>=0 or coin<math.exp(delta/temperature);drift=None;noops+=int(new==key)
            if accept:
                key=new;score+=raw;accepted+=1
                for j,v in updates.items():contrib[j]=v
            if (step+1)%100==0:
                recomputed=math.fsum(contrib);drift=score-recomputed;max_drift=max(max_drift,abs(drift));score=recomputed
            if score>local_best+ZERO_TOLERANCE:local_best=score;retain(key,restart,step,score);improvements+=1
            if record_moves:moves.append(dict(step=step,observed_position=i,letter_index=value,coin=coin,temperature=temperature,raw_delta=raw,decision_delta=delta,accepted=accept,score_after=score,recenter_drift=drift))
        runs.append(dict(restart=restart,rng_seed=seed+1000003*restart,initial_key_indices=initial,final_key_indices=list(key),proposals=steps,accepted=accepted,noops=noops,retained_improvements=improvements,moves=moves))
    from fractions import Fraction
    exact=lambda c:Fraction(int(c['exact_score']['numerator']),int(c['exact_score']['denominator']))
    best=max(exact(c) for c in candidates);winning=[c for c in candidates if exact(c)==best];distinct={tuple(c['key_indices']):c for c in winning};return dict(status='BOUNDED_HEURISTIC_COMPLETE',observed_columns=factors.columns,candidate_alphabet=alphabet,observed_units=factors.n,no_unobserved_cipher_padding=True,seed=seed,restarts=restarts,steps_per_restart=steps,temperature_start=T_start,temperature_end=T_end,zero_tolerance=ZERO_TOLERANCE,factor_count=len(factors.factors),input_characters=len(units),runs=runs,retained_candidates=candidates,best_retained_exact_score=fraction_record(best),best_retained_candidate_indices=[c['candidate_index'] for c in winning],best_retained_distinct_key_indices=[list(k) for k in sorted(distinct)],best_retained_distinct_strings=sorted({c['projected_text'] for c in winning}),maximum_recenter_drift=max_drift,global_optimum_proven=False,global_uniqueness_proven=False,teacher_or_target_received=False)
