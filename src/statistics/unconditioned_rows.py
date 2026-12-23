"""E1174 finite spontaneous-stop row mixture; no budget kernel or source I/O."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import log,fsum,lcm
from bisect import bisect_right
from src.statistics.productive_q_words import START,EOS,integer_cdf,select
ALPHABET=tuple('abcdefghijklmnopqrstuvxyz');SPACE=' ';CAP=4096;ALPHA=20
MODES=('GLOBAL','LINE','GROUP','COHORT')

def extract(line,cap=CAP):
    assert isinstance(line,str) and line and line[0]!=SPACE and line[-1]!=SPACE and '  ' not in line and set(line)<=set(ALPHABET)|{SPACE}
    N=sum(c!=SPACE for c in line);assert 1<=N<=cap
    h=(START,line[0]);rows=defaultdict(Counter)
    for c in line[1:]:rows[h][c]+=1;h=(h[-1],c)
    forced=N==cap
    if not forced:rows[h][EOS]+=1
    return dict(first=line[0],counts=dict(rows),glyphs=N,K=line.count(SPACE)+1,forced=forced)

def merge_counts(records):
    out=defaultdict(Counter)
    for r in records:
        for h,c in r['counts'].items():out[h].update(c)
    return dict(out)

class Base:
    def __init__(self,lines,alphabet=ALPHABET,cap=CAP):
        self.alphabet=tuple(alphabet);self.cap=cap;assert self.alphabet and len(set(self.alphabet))==len(self.alphabet) and set(self.alphabet)<=set(ALPHABET)
        self.first=Counter();self.c0=Counter();self.c1=defaultdict(Counter);self.c2=defaultdict(Counter);self.cache={};self.cdfs={}
        for line in lines:
            r=extract(line,cap);assert set(line)<=set(self.alphabet)|{SPACE};self.first[r['first']]+=1
            for h,c in r['counts'].items():self.c2[h].update(c);self.c1[h[-1]].update(c);self.c0.update(c)
        assert self.first
        self.first_prob=tuple(F(2*self.first[u]+1,2*sum(self.first.values())+len(self.alphabet)) for u in self.alphabet);self.first_cdf=integer_cdf(self.first_prob)
    def options(self,h):
        a,b=h;assert b in self.alphabet or (b==SPACE and a in self.alphabet);assert a in (START,SPACE,*self.alphabet)
        return self.alphabet if b==SPACE else (*self.alphabet,SPACE,EOS)
    def row(self,h):
        h=tuple(h)
        if h not in self.cache:
            options=self.options(h);n0=sum(self.c0[u] for u in options);c1=self.c1.get(h[-1],{});c2=self.c2.get(h,{})
            ps=[]
            for u in options:
                p=F(10*self.c0[u]+1,10*n0+len(options));p=(c1.get(u,0)+20*p)/(sum(c1.values())+20);p=(c2.get(u,0)+20*p)/(sum(c2.values())+20);ps.append(p)
            assert sum(ps)==1 and min(ps)>0;self.cache[h]=(options,tuple(ps));self.cdfs[h]=integer_cdf(ps)
        return self.cache[h]
    def snapshot(self):
        return dict(alphabet=list(self.alphabet),cap=self.cap,first=dict(self.first),c0=dict(self.c0),c1=[dict(previous=b,counts=dict(c)) for b,c in sorted(self.c1.items())],c2=[dict(context=list(h),counts=dict(c)) for h,c in sorted(self.c2.items())])
    @classmethod
    def from_snapshot(cls,s):
        obj=cls.__new__(cls);obj.alphabet=tuple(s['alphabet']);obj.cap=s['cap'];assert obj.alphabet and set(obj.alphabet)<=set(ALPHABET) and 1<=obj.cap<=CAP
        obj.first=Counter(s['first']);obj.c0=Counter(s['c0']);obj.c1=defaultdict(Counter,{r['previous']:Counter(r['counts']) for r in s['c1']});obj.c2=defaultdict(Counter,{tuple(r['context']):Counter(r['counts']) for r in s['c2']});obj.cache={};obj.cdfs={}
        assert sum(obj.first.values())>0 and all(type(n)is int and n>=0 for c in [obj.first,obj.c0,*obj.c1.values(),*obj.c2.values()] for n in c.values())
        obj.first_prob=tuple(F(2*obj.first[u]+1,2*sum(obj.first.values())+len(obj.alphabet)) for u in obj.alphabet);obj.first_cdf=integer_cdf(obj.first_prob)
        return obj

def logmoment(base,h,counts,exact=False):
    options,ps=base.row(h);N=sum(counts.values())
    assert set(counts)<=set(options)
    if exact:
        p=F(1)
        for u,q in zip(options,ps):
            for j in range(counts.get(u,0)):p*=ALPHA*q+j
        for j in range(N):p/=ALPHA+j
        return p
    terms=[]
    for u,q in zip(options,ps):
        a=ALPHA*q
        terms.extend(log(float(a+j)) for j in range(counts.get(u,0)))
    terms.extend(-log(ALPHA+j) for j in range(N))
    return fsum(terms)

def probability(base,groups,mode,exact=False):
    assert mode in MODES and groups
    records={g:[extract(line,base.cap) for line in lines] for g,lines in groups.items()};first_p=dict(zip(base.alphabet,base.first_prob));first=[first_p[r['first']] for rr in records.values() for r in rr]
    p=F(1) if exact else fsum(log(float(v)) for v in first)
    if exact:
        for v in first:p*=v
    if mode=='GLOBAL':scopes=[r['counts'] for rr in records.values() for r in rr]
    elif mode=='LINE':scopes=[r['counts'] for rr in records.values() for r in rr]
    elif mode=='GROUP':scopes=[merge_counts(rr) for rr in records.values()]
    else:scopes=[merge_counts([r for rr in records.values() for r in rr])]
    factors=[]
    for scope in scopes:
        for h,c in scope.items():
            if mode=='GLOBAL':
                options,ps=base.row(h);probs=dict(zip(options,ps))
                if exact:
                    for u,n in c.items():p*=probs[u]**n
                else:factors.extend(n*log(float(probs[u])) for u,n in c.items())
            else:
                v=logmoment(base,h,c,exact)
                if exact:p*=v
                else:factors.append(v)
    return p if exact else p+fsum(factors)

class Urn:
    def __init__(self,base,mode):
        assert mode in MODES;self.base=base;self.mode=mode;self.history={};self.counts={};self.totals={}
    def reset(self):self.history.clear();self.counts.clear();self.totals.clear()
    def predictive(self,h,u):
        options,ps=self.base.row(h);prior=ps[options.index(u)]
        if self.mode=='GLOBAL':return prior
        c=self.counts.get(h,{});return (ALPHA*prior+c.get(u,0))/(ALPHA+self.totals.get(h,0))
    def observe(self,h,u):
        if self.mode=='GLOBAL':return
        self.history.setdefault(h,[]).append(u);self.counts.setdefault(h,Counter())[u]+=1;self.totals[h]=self.totals.get(h,0)+1
    def draw(self,h,rng,audit=False):
        options,_=self.base.row(h)
        if self.mode=='GLOBAL':ticket=None
        else:ticket=rng.randrange(ALPHA+self.totals.get(h,0))
        if ticket is not None and ticket>=ALPHA:return self.history[h][ticket-ALPHA]
        cdf,total=self.base.cdfs[h];r=rng.randrange(total)
        if audit:
            i=0
            while cdf[i]<=r:i+=1
        else:i=bisect_right(cdf,r)
        return options[i]
    def sample(self,rng,audit=False):
        if self.mode=='LINE':self.reset()
        first=self.base.alphabet[select(rng,self.base.first_cdf)];line=[first];N=1;h=(START,first)
        while N<self.base.cap:
            u=self.draw(h,rng,audit);self.observe(h,u)
            if u==EOS:return dict(line=''.join(line),glyphs=N,K=line.count(SPACE)+1,forced=False)
            line.append(u);N+=u!=SPACE;h=(h[-1],u)
        return dict(line=''.join(line),glyphs=N,K=line.count(SPACE)+1,forced=True)
    def score(self,line):
        if self.mode=='LINE':self.reset()
        r=extract(line,self.base.cap);firstp=self.base.first_prob[self.base.alphabet.index(line[0])];terms=[log(float(firstp))];h=(START,line[0])
        for u in [*line[1:],*([EOS] if not r['forced'] else [])]:
            terms.append(log(float(self.predictive(h,u))));self.observe(h,u);h=(h[-1],u)
        return fsum(terms)
