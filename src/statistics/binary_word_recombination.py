"""Finite independent part pairing, same latent marginals as intact fitting words."""
import math
from collections import Counter
import numpy as np
from src.statistics.boundary_preserving_edits import IntegratedRate,first_log

class PartModel:
    def __init__(self,counts):
        assert counts and all(type(n)is int and n>0 and isinstance(w,str) and 0<len(w)<=64 for w,n in counts.items())
        self.singletons=sum(n for w,n in counts.items() if len(w)==1)
        self.counts=Counter({w:n for w,n in counts.items() if len(w)>=2});self.n=sum(self.counts.values())
        assert self.n and len(self.counts)<=10000
        self.D=math.lcm(*(len(w)-1 for w in self.counts));self.prefix=Counter();self.suffix=Counter();self.first=Counter()
        for w,n in self.counts.items():
            unit=n*(self.D//(len(w)-1));self.first[w[0]]+=n*self.D
            for i in range(1,len(w)):self.prefix[w[:i]]+=unit;self.suffix[w[i:]]+=unit
        assert sum(self.prefix.values())==sum(self.suffix.values())==self.n*self.D
        assert len(self.prefix)+len(self.suffix)<=200000
        byfirst=Counter()
        for p,v in self.prefix.items():byfirst[p[0]]+=v
        assert byfirst==self.first

    def snapshot(self):
        return dict(N=self.n,D=self.D,single_unit_parent_occurrences=self.singletons,counts=dict(sorted(self.counts.items())),prefix=dict(sorted(self.prefix.items())),suffix=dict(sorted(self.suffix.items())),first=dict(sorted(self.first.items())))

    def novelty(self):
        for p in sorted(self.prefix)[:100]:
            for s in sorted(self.suffix)[:100]:
                if p+s not in self.counts:return dict(prefix=p,suffix=s,word=p+s)
        return None

    def ready(self):return self.n>=1000 and len(self.counts)>=100 and self.novelty() is not None

    def score(self,w):
        f=self.first[w[0]]
        if not f:return None
        num=sum(self.prefix[w[:i]]*self.suffix[w[i:]] for i in range(1,len(w)))
        den=self.n*self.D*f
        log=math.log(num)-math.log(den) if num else -math.inf
        return dict(conditional_remainder_log_probability=log,raw_recomb_probability=num/(self.n*self.D)**2,
            raw_first_probability=f/(self.n*self.D),prior_words=self.n,exact_copy_prior_count=self.counts[w],recomb_numerator=num)

    def copy_log(self,w):
        if not self.first[w[0]]:return None
        return math.log(self.counts[w]*self.D)-math.log(self.first[w[0]]) if self.counts[w] else -math.inf

def fitting_counts(rows,fit_groups,query_fold):
    chosen=[r for r in rows if r['group'] in fit_groups]
    assert chosen and all(r['fold']!=query_fold for r in chosen)
    counts=Counter(w for r in chosen for w in r['line'].split(' '))
    ids=[dict(source_index=r['source_index'],locus=r['locus'],group=r['group'],fold=r['fold']) for r in chosen]
    return counts,ids

CONTRASTS=('RECOMB_over_FULL','RECOMB_over_COPY','COPY_over_FULL')
def summarize(groups):
    result={}
    for c in CONTRASTS:
        vs=[g['gains_bits'][c]/g['glyphs'] for g in groups]
        result[c]=dict(mean=math.fsum(vs)/len(vs),negative_groups=sum(v<0 for v in vs),pooled=math.fsum(g['gains_bits'][c] for g in groups)/sum(g['glyphs'] for g in groups))
    return result

def bootstrap(groups,seed):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));s=summarize(groups);draws={}
    for c in CONTRASTS:
        vs=np.array([g['gains_bits'][c]/g['glyphs'] for g in groups]);ds=vs[ix].mean(axis=1);draws[c]=ds.tolist();s[c].update(low=float(np.quantile(ds,.025)),high=float(np.quantile(ds,.975)))
    return dict(summary=s,indices=ix.tolist(),draws=draws)

def decision(configs):
    assert len(configs)==2
    if all(c['summary'][m]['mean']>v and c['summary'][m]['low']>0 for c in configs for m,v in [('RECOMB_over_FULL',.01),('RECOMB_over_COPY',.005)]):return 'TWO_PART_RECOMBINATION_ADVANTAGE'
    return 'RECOMBINATION_CRITERION_NOT_MET'
