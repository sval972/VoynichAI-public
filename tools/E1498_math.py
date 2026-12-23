"""Stationary literal-word transitions and an exactly matched length process."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import product
from math import exp,fsum,log
from random import Random
from tools import E1491 as prior
from tools.E1490 import FixedLength
pair=prior.prior.prior
ZERO=pair.ZERO


class Kernel:
    def __init__(self,baseline,audit):self.baseline,self.audit,self.cache=baseline,audit,{}
    def pair(self,a,b):
        key=(a,b)
        if key not in self.cache:
            if not self.audit:self.cache[key]=self.baseline.pair(a,b)
            else:
                density=self.baseline.word_log(b);identity=-density if a==b else ZERO
                if a==b:
                    proposals=[min(1.,exp(self.baseline.word_log(a[:j]+c+a[j+1:])-density))
                               for j,old in enumerate(a) for c in self.baseline.alphabet if c!=old]
                    stay=1-fsum(proposals)/(len(a)*(len(self.baseline.alphabet)-1));assert stay>=-1e-12
                    edit=log(max(0.,stay))-density if stay>0 else ZERO
                elif len(a)==len(b) and sum(x!=y for x,y in zip(a,b,strict=True))==1:
                    edit=-log(len(a)*(len(self.baseline.alphabet)-1))+min(0.,density-self.baseline.word_log(a))-density
                else:edit=ZERO
                self.cache[key]=(identity,edit)
        return self.cache[key]


def factor(words,j,params,mode):
    b=params['base'];value=b.word_log(words[j])
    if j==0 or mode=='BASE':return value
    previous,current=words[j-1],words[j];weights=params['weights']
    if mode=='WORD':
        ratios=(0.,*params['kernel'].pair(previous,current))
        return value+pair.logsum(log(w)+r for w,r in zip(weights,ratios,strict=True) if w and r!=ZERO)
    assert mode=='LENGTH'
    extra=(weights[1]+weights[2])/params['lengths'].masses[len(previous)] if len(previous)==len(current) else 0.
    return value+log(weights[0]+extra)


def prefixes(words,parameters,log_priors,mode,audit):
    if audit:
        return [0.]+[pair.logsum(p+fsum(factor(words,j,params,mode) for j in range(k))
                                for p,params in zip(log_priors,parameters,strict=True)) for k in range(1,len(words)+1)]
    posterior=list(log_priors);total=0.;result=[0.]
    for j in range(len(words)):
        terms=[p+factor(words,j,params,mode) for p,params in zip(posterior,parameters,strict=True)]
        density=pair.logsum(terms);total+=density;result.append(total);posterior=[x-density for x in terms]
    return result


def draw_tail(seeds,params,mode):
    b=params['base'];weights=params['weights'];words=[]
    for s in seeds:
        rng=Random(s)
        if not words or mode=='BASE':word=b.draw(rng)
        else:
            previous=words[-1];u=rng.random()
            if u<weights[0]:word=b.draw(rng)
            elif mode=='LENGTH':word=params['lengths'].draw(len(previous),rng)
            elif u<weights[0]+weights[1]:word=previous
            else:
                j=rng.randrange(len(previous));c=rng.choice([c for c in b.alphabet if c!=previous[j]])
                proposed=previous[:j]+c+previous[j+1:]
                word=proposed if rng.random()<exp(min(0.,b.change(previous,j,c))) else previous
        words.append(word)
    return words


class Finite:
    alphabet=('a','b')
    def __init__(self,masses):self.masses=masses;self.diagonal={}
    def word_log(self,w):return log(self.masses[w])
    def change(self,w,j,c):return self.word_log(w[:j]+c+w[j+1:])-self.word_log(w)
    def stay(self,w):
        return 1-fsum(min(1.,exp(self.change(w,j,c))) for j,old in enumerate(w) for c in self.alphabet if c!=old)/(len(w)*(len(self.alphabet)-1))
    pair=pair.WordLaw.pair
    def draw(self,rng):
        u=rng.random();total=0.
        for w,p in sorted(self.masses.items()):
            total+=p
            if u<total:return w
        raise AssertionError('Finite normalized probabilities')


class FiniteLength:
    def __init__(self,b):
        self.b=b;self.masses=[0.]+[fsum(p for w,p in b.masses.items() if len(w)==l) for l in (1,2)]
    def draw(self,length,rng):
        u=rng.random();total=0.
        for w,p in sorted(self.b.masses.items()):
            if len(w)==length:
                total+=p/self.masses[length]
                if u<total:return w
        raise AssertionError('Finite conditional length mass')


def selfcheck(audit):
    aa=Finite(dict(a=.15,b=.1,aa=.3,ab=.15,ba=.2,bb=.1));bb=Finite(dict(a=.1,b=.2,aa=.1,ab=.2,ba=.1,bb=.3))
    parameters=[dict(base=b,kernel=Kernel(b,audit),weights=w,lengths=FiniteLength(b)) for b,w in
                ((aa,[.6,.1,.3]),(bb,[.75,.05,.2]))]
    vocabulary=sorted(aa.masses);log_priors=[log(.4),log(.6)]
    for params in parameters:
        b=params['base'];kernel=params['kernel']
        for a in vocabulary:
            row=[]
            for v in vocabulary:
                r=kernel.pair(a,v)[1];row.append(0. if r==ZERO else exp(r+b.word_log(v)))
            assert abs(fsum(row)-1)<1e-12
        for a,v in product(vocabulary,repeat=2):
            x=kernel.pair(a,v)[1];y=kernel.pair(v,a)[1]
            lhs=0. if x==ZERO else exp(b.word_log(a)+x+b.word_log(v))
            rhs=0. if y==ZERO else exp(b.word_log(v)+y+b.word_log(a))
            assert abs(lhs-rhs)<1e-12
        for mode in ('WORD','LENGTH'):
            for v in vocabulary:
                marginal=fsum(b.masses[a]*exp(factor([a,v],1,params,mode)) for a in vocabulary)
                assert abs(marginal-b.masses[v])<1e-12
        for seed in range(100):
            seeds=[Random(seed*10+j).getrandbits(64) for j in range(6)]
            w=draw_tail(seeds,params,'WORD');l=draw_tail(seeds,params,'LENGTH')
            assert list(map(len,w))==list(map(len,l))
    lengths={mode:defaultdict(list) for mode in ('BASE','WORD','LENGTH')}
    marginals={mode:[defaultdict(list) for _ in range(3)] for mode in lengths}
    totals={mode:[] for mode in lengths}
    for words in product(vocabulary,repeat=3):
        for mode in lengths:
            x=prefixes(words,parameters,log_priors,mode,audit);y=prefixes(words,parameters,log_priors,mode,not audit)
            assert max(abs(a-b) for a,b in zip(x,y,strict=True))<1e-12
            p=exp(x[-1]);totals[mode].append(p);lengths[mode][tuple(map(len,words))].append(p)
            for j,w in enumerate(words):marginals[mode][j][w].append(p)
    for mode in lengths:
        assert abs(fsum(totals[mode])-1)<1e-12
        for slot in marginals[mode]:
            for w,values in slot.items():assert abs(fsum(values)-(.4*aa.masses[w]+.6*bb.masses[w]))<1e-12
    for key in lengths['WORD']:assert abs(fsum(lengths['WORD'][key])-fsum(lengths['LENGTH'][key]))<1e-12
    samples=[['aa','aa']]*5+[['aa','ab']]*3+[['a','b']]*2+[['b','aa']]*4
    fit,certificate=pair.fit_weights(samples,Kernel(aa,audit),3);assert certificate['gap']<=1.01e-7
    def objective(weights):
        if not weights[0]:return -float('inf')
        params=dict(parameters[0],weights=weights)
        return fsum(factor(words,1,params,'WORD') for words in samples)+log(weights[0])
    best=max(objective([i/20,j/20,(20-i-j)/20]) for i in range(1,21) for j in range(21-i))
    assert objective(fit)>=best-1e-6
    # Exercise the reused length integration with an actual stopped spelling law.
    counts=Counter(a=5,ab=3,bb=4)
    b=prior.prior.ProfileLaw(counts,counts,('a','b'),audit);fixed=FixedLength(b,4,audit)
    for length in range(1,5):
        exact=fsum(exp(b.word_log(''.join(w))) for w in product('ab',repeat=length))
        assert abs(exact-fixed.masses[length])<1e-12
    return dict(normalized_word_transitions=True,detailed_balance=True,stationary_word_marginals=True,
        whole_line_normalization=True,complete_length_vector_law_equal=True,pathwise_lengths_equal=True,
        direct_sequential_prefixes=True,concave_fit_grid_and_certificate=True,reused_length_integration=True)
