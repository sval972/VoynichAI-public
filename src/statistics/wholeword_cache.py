"""Proper complete next-word kernels and fixed20 causal all-length cache."""
import math
from collections import Counter
import numpy as np
from src.statistics.word_budget_sampling import ConditionalWordSampler
from src.statistics.prequential_cache import add_log2
LN2=math.log(2)

class WordKernel:
    def __init__(self,snapshot):self.engine=ConditionalWordSampler(snapshot);self.ids={u:i for i,u in enumerate(self.engine.gs)};self.cache={}
    def word_log(self,word,m,previous=None):
        key=(word,m,previous)
        if key in self.cache:return self.cache[key]
        e=self.engine;e.ensure(m)
        if not word or not set(word)<=set(self.ids) or (previous is not None and previous not in self.ids):raise ValueError('Original supported complete word and beforeword context')
        a=0 if previous is None else 1;p=e.first if previous is None else e.jump[self.ids[previous]]
        den=math.log(float(p@e.hs[m][a]))+e.scales[m];b=self.ids[word[0]];terms=[math.log(float(p[b]))]
        for u in word[1:]:
            j=self.ids[u];terms.append(math.log(float(e.glyph[a,b,j])));a,b=b+2,j
        if m==1:terms.append(math.log(float(e.end[a,b])))
        else:
            terms.extend((math.log(float(e.space[a,b])),math.log(float(e.jump[b]@e.hs[m-1][1])),e.scales[m-1]))
        value=math.fsum(terms)-den
        if not math.isfinite(value) or value>1e-10:raise ArithmeticError('Proper wholeword density')
        self.cache[key]=value;return value
    def line_words(self,words):
        if len(words)<3:raise ValueError('Original eligible complete line required')
        result=[];previous=None
        for i,w in enumerate(words):result.append(self.word_log(w,len(words)-i,previous));previous=w[-1]
        direct=self.engine.log_probability(' '.join(words),len(words));residual=math.fsum(result)-direct
        if abs(residual)>1e-8:raise ArithmeticError('Wholeword kernel telescoping')
        return result,residual

class AllLengthCache:
    def __init__(self):self.counts=Counter();self.n=0
    def score(self,word,base_log):
        if not word or not math.isfinite(base_log) or base_log>1e-10:raise ValueError('Supported wholeword base required')
        count=self.counts[word]
        value=base_log if self.n==0 else (add_log2(math.log2(count) if count else -math.inf,math.log2(20)+base_log/LN2)-math.log2(self.n+20))*LN2
        return dict(prior_count=count,prior_total=self.n,alpha=20,base_log_probability=base_log,cache_log_probability=value)
    def observe(self,word):
        if self.n>=1000000 or (word not in self.counts and len(self.counts)>=10000):raise ValueError('Frozen cache computational count/type cap')
        self.counts[word]+=1;self.n+=1
    def snapshot(self):return dict(total=self.n,counts=[[w,n] for w,n in sorted(self.counts.items())],alpha=20)

def summarize(groups):
    contrasts=('PAGE_over_CONT','PAGE_over_GROUP','GROUP_over_CONT');n=len(groups)
    if not n or len({r['group'] for r in groups})!=n:raise ValueError('Distinct nonempty physicalgroups')
    result={}
    for c in contrasts:
        values=np.array([r['gains_bits_per_glyph'][c] for r in groups]);result[c]=dict(mean=float(values.mean()),pooled=math.fsum(r['gains_bits'][c] for r in groups)/sum(r['glyphs'] for r in groups),negative_groups=int(np.sum(values<0)))
    return result

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups)));draws={};summary=summarize(groups)
    for c in ('PAGE_over_CONT','PAGE_over_GROUP','GROUP_over_CONT'):
        values=np.array([r['gains_bits_per_glyph'][c] for r in groups]);v=values[indices].mean(axis=1);draws[c]=v.tolist();summary[c].update(low=float(np.quantile(v,.025)),high=float(np.quantile(v,.975)))
    return dict(summary=summary,indices=indices.tolist(),draws=draws)
def decision(configurations):
    if len(configurations)!=2:raise ValueError('Two separate witnesses required')
    return 'PAGE_LOCAL_PREDICTIVE_ADVANTAGE' if all(s['summary'][c]['mean']>margin and s['summary'][c]['low']>0 for s in configurations for c,margin in (('PAGE_over_CONT',.01),('PAGE_over_GROUP',.005))) else 'LOCAL_CACHE_CRITERION_NOT_MET'
