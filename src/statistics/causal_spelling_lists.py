"""Whole-word causal recurrence through a stable list or a productive indel."""
from bisect import bisect_right
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import accumulate
from math import exp,fsum,log
from string import ascii_lowercase

import numpy as np

from src.statistics import canonical_families,indel_partners,two_choice_coverage
from src.statistics.factored_word_rows import FactoredPrior
from src.statistics.stopped_extent_words import WordRows
from src.statistics.stopped_word_stock import word_log_probability
from src.statistics.word_allocation import role

MODELS=("RETURN","LEX","EDIT")


class Mass:
    def __init__(self,weights):
        self.keys=tuple(sorted(k for k,v in weights.items() if v>0))
        self.weights={k:weights[k] for k in self.keys}
        self.cdf=tuple(accumulate(self.weights.values()))
        self.total=self.cdf[-1] if self.cdf else 0.

    def draw(self,rng):
        assert self.total>0
        return self.keys[min(len(self.keys)-1,bisect_right(self.cdf,rng.random()*self.total))]

    def restricted(self,forbidden):
        if not any(k in self.weights for k in forbidden):return self
        return Mass({k:v for k,v in self.weights.items() if k not in forbidden})


class Fresh:
    """Fixed role-specific trained word/character law; page updates live in separate state."""
    def __init__(self,records,alphabet=ascii_lowercase,audit=False):
        self.alphabet=tuple(alphabet)+(" ",)
        self.audit=audit
        words=defaultdict(list);stock=defaultdict(Counter)
        for rec in records:
            seq=rec["words"]
            for i,w in enumerate(seq):
                assert set(w)<=set(alphabet)
                for r in ("ALL",role(i,len(seq))):
                    words[r].append(w+" ");stock[r,len(w)][w]+=1
        self.stock={k:Mass(c) for k,c in stock.items()}
        self.counts=Counter(w[:-1] for w in words["ALL"])
        self.rows={r:WordRows(FactoredPrior(texts,self.alphabet,audit),audit) for r,texts in words.items()}
        self.cache={}
        self.base=lru_cache(maxsize=8192)(self.base)

    def prepare(self,r,m):
        if (r,m) not in self.cache:
            row=self.rows.get(r,self.rows["ALL"])
            h,s=row.harmonics(m)
            z=log(fsum(row.p[row.a,row.b,:row.glyphs]*h[m-1][row.b,:row.glyphs]))+s[m-1]
            empirical=self.stock.get((r,m),self.stock.get(("ALL",m)))
            self.cache[r,m]=row,h,z,empirical,{}
        return self.cache[r,m]

    def base(self,w,r):
        row,h,z,empirical,_=self.prepare(r,len(w))
        if self.audit:
            a=row.a;b=row.b;val=1.
            for i,c in enumerate(w):
                idx=row.law.index[c]
                val*=float(row.distribution(a,b,len(w)-i,h)[idx]);a,b=b,idx
        else:val=exp(word_log_probability(row,w,z))
        if empirical:val=.5*(val+empirical.weights.get(w,0)/empirical.total)
        return val

    def draw(self,r,m,rng):
        row,h,_,empirical,choices=self.prepare(r,m)
        if empirical and rng.random()<.5:return empirical.draw(rng)
        a=row.a;b=row.b;out=[]
        for remain in range(m,0,-1):
            key=(a,b,remain)
            if key not in choices:
                prob=row.distribution(a,b,remain,h)
                choices[key]=tuple(accumulate(prob.tolist()))
            c=min(row.glyphs-1,bisect_right(choices[key],rng.random()))
            out.append(row.law.alphabet[c]);a,b=b,c
        return "".join(out)


class Page:
    def __init__(self,core):
        self.core=core
        self.bank=defaultdict(list)
        self.counts=defaultdict(Counter)

    def observe(self,words):
        for w in words:self.bank[len(w)].append(w);self.counts[len(w)][w]+=1

    def prob(self,w,r):
        return (self.counts[len(w)][w]+20*self.core.base(w,r))/(len(self.bank[len(w)])+20)

    def draw(self,r,m,rng):
        bank=self.bank[m]
        if rng.random()*(len(bank)+20)<len(bank):return rng.choice(bank)
        return self.core.draw(r,m,rng)


class EditLaw:
    def __init__(self,records,counts,alphabet=ascii_lowercase,audit=False):
        book=Counter();by=[]
        for i,r in enumerate(records):
            e=canonical_families.counts([{"group":"g","text":" ".join(r["words"])}],audit)["g"]
            c=Counter({(a,b):n for a,b,n in e})
            book.update(c);by.append((i,c,c))
        _,candidates=two_choice_coverage.paths(by)
        demands=defaultdict(Counter);friends=defaultdict(Counter)
        for w,paths in candidates.items():
            for center,i,a,b in paths:demands[w][center]+=min(by[i][1][a],by[i][1][b])
        for (a,b),n in book.items():friends[a][b]+=n;friends[b][a]+=n
        self.table={v:frozenset(sorted({v,*f},key=lambda w:(-demands[v][w],-int(w==v),-f[w],w))[:2])
                    for v,f in friends.items()}
        self.counts=counts;self.alphabet=tuple(alphabet);self.audit=audit
        self.av=Counter();self.used=Counter();self.av_kind=Counter();self.use_kind=Counter()
        self.letters=Counter();self.local=Counter()
        for (x,y),n in sorted(book.items()):
            sites=list(indel_partners.sites(x))
            scripts=[(i,f,k) for i,f,k in sites if x[:i]+y[i]+x[i:]==y]
            assert scripts
            for _,f,k in sites:self.av[f]+=n;self.av_kind[k]+=n
            for i,f,k in scripts:
                share=n/len(scripts)
                self.used[f]+=share;self.use_kind[k]+=share;self.letters[y[i]]+=share;self.local[f,y[i]]+=share
        self.total=sum(self.letters.values())
        self.choices=lru_cache(maxsize=1024)(self._choices)

    def site_weight(self,f,k,c):
        prior=(self.use_kind[k]+1)/(self.av_kind[k]+2)
        hazard=(self.used[f]+prior)/(self.av[f]+1)
        pc=(self.letters[c]+1)/(self.total+len(self.alphabet))
        return hazard*(self.local[f,c]+pc)/(self.used[f]+1)

    def _choices(self,donor,m):
        raw=defaultdict(float)
        if m==len(donor)+1:
            for i,f,k in indel_partners.sites(donor):
                for c in self.alphabet:
                    raw[donor[:i]+c+donor[i:]]+=self.site_weight(f,k,c)
        else:
            assert m==len(donor)-1 and m>0
            for i,c in enumerate(donor):
                child=donor[:i]+donor[i+1:]
                f=(donor[i-1] if i else "^",donor[i+1] if i+1<len(donor) else "$")
                k="LEFT" if i==0 else "RIGHT" if i==m else "INTERIOR"
                raw[child]+=self.site_weight(f,k,c)
        weights={w:p*(1+self.counts[w]) for w,p in raw.items()}
        labels=self.table.get(donor,frozenset((donor,)))
        lex={w:p for w,p in weights.items() if labels.intersection(self.table.get(w,(w,)))}
        return Mass(lex),Mass(weights)


def components(core,law,page,prefix,word,r):
    m=len(word);exact=Counter(w for w in prefix if len(w)==m)
    base=page.prob(word,r)
    pe=exact[word]/sum(exact.values()) if exact else 0.
    donors=[w for w in prefix if abs(len(w)-m)==1]
    if pe or not donors:return base,pe,bool(exact),False,(base,base)
    mass=fsum(page.prob(w,r) for w in exact)
    assert mass<1 and base>0
    rest=base/(1-mass)
    terms=[[],[]]
    for donor,n in Counter(donors).items():
        for j,dist in enumerate(law.choices(donor,m)):
            removed=[dist.weights[w] for w in exact if w in dist.weights]
            remaining=dist.total-fsum(removed)
            value=dist.weights.get(word,0)/remaining if len(removed)<len(dist.keys) else rest
            terms[j].append(n*value)
    channels=tuple((1-mass)*fsum(t)/len(donors) for t in terms)
    return base,pe,bool(exact),True,channels


def mixture_rate(pairs):
    # Exact concave one-dimensional objective with one success and one failure pseudocount.
    low,high=0.,1.
    for _ in range(45):
        mid=(low+high)/2
        derivative=1/mid-1/(1-mid)+fsum((q-p)/((1-mid)*p+mid*q) for p,q in pairs)
        if derivative>0:low=mid
        else:high=mid
    return (low+high)/2


def history_events(core,law,records):
    state={}
    for row in records:
        p=row["page"]
        if p not in state:state[p]=Page(core)
        page=state[p];words=row["words"];prefix=[]
        for i,w in enumerate(words):
            yield row,w,components(core,law,page,prefix,w,role(i,len(words)))
            prefix.append(w)
        page.observe(words)


def calibrate(core,law,records):
    recall=[];variant=[]
    for _,_,(base,exact,can,active,qs) in history_events(core,law,records):
        if can:recall.append((base,exact))
        if active:variant.append((base,sum(qs)/2))
    return (mixture_rate(recall),mixture_rate(variant)),[len(recall),len(variant)]


def probabilities(event,rates):
    base,exact,can,active,channels=event
    rho=rates[0] if can else 0.
    common=rho*exact+(1-rho)*base
    if not active:return common,common,common
    return (common,*((1-rho)*((1-rates[1])*base+rates[1]*q) for q in channels))


def generate(core,law,records,model,rates,rng):
    pages={};out=[]
    for row in records:
        p=row["page"]
        if p not in pages:pages[p]=Page(core)
        page=pages[p];prefix=[]
        for i,original in enumerate(row["words"]):
            m=len(original);r=role(i,len(row["words"]))
            exact=[w for w in prefix if len(w)==m]
            if exact and rng.random()<rates[0]:w=rng.choice(exact)
            else:
                w=page.draw(r,m,rng)
                if model and w not in exact and rng.random()<rates[1]:
                    donors=[x for x in prefix if abs(len(x)-m)==1]
                    if donors:
                        lawset=law.choices(rng.choice(donors),m)[model-1].restricted(exact)
                        if lawset.total:w=lawset.draw(rng)
            prefix.append(w)
        page.observe(prefix);out.append(tuple(prefix))
    return out
