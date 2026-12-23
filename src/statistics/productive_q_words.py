"""E1112 proper unit-word priors, q channels and exact-rational generation."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import lcm
from bisect import bisect_right

START='<START>';EOS='<EOS>'
MODELS=('RAW','RAW_QY','WORD_Q','LOCAL_Q')

class GenerationCensor(Exception):
    def __init__(self,prefix,next_unit,full_word=None):
        self.prefix=tuple(prefix);self.next_unit=next_unit
        self.full_word=tuple(full_word) if full_word is not None else None
        self.stage='UNSPECIFIED'
        super().__init__('Frozen generation word cap reached')

def bernoulli(rng,p):
    p=F(p)
    if not 0<=p<=1:
        raise ValueError('Invalid Bernoulli law')
    if p==0:return False
    if p==1:return True
    return rng.randrange(p.denominator)<p.numerator

def integer_cdf(probabilities):
    probabilities=tuple(map(F,probabilities))
    if not probabilities or any(p<0 for p in probabilities) or sum(probabilities)!=1:
        raise ValueError('Normalized exact row required')
    den=lcm(*(p.denominator for p in probabilities));total=0;cdf=[]
    for p in probabilities:
        total+=p.numerator*(den//p.denominator);cdf.append(total)
    assert total==den
    return tuple(cdf),den

def select(rng,cdf):
    values,total=cdf
    return bisect_right(values,rng.randrange(total))

class StoppedUnits:
    def __init__(self,records,alphabet,forbidden_first=None):
        self.alphabet=tuple(alphabet);self.options=(*self.alphabet,EOS)
        if not self.alphabet or len(set(self.alphabet))!=len(self.alphabet) or START in self.options or EOS in self.alphabet:
            raise ValueError('Invalid unit alphabet')
        self.forbidden=forbidden_first
        if not set(self.alphabet)-{forbidden_first}:
            raise ValueError('Empty permitted first alphabet')
        self.c0=defaultdict(Counter);self.c1=defaultdict(Counter);self.c2=defaultdict(Counter)
        self.total=0;self.cache={};self.cdfcache={};self.pcache={};self.initialcache={}
        for word,role in records:
            word=tuple(word)
            if not word or not set(word)<=set(self.alphabet) or word[0]==forbidden_first:
                raise ValueError('Invalid fitting word')
            context=(START,START)
            for unit in (*word,EOS):
                self.c0[role][unit]+=1;self.c1[role,context[-1]][unit]+=1;self.c2[role,context][unit]+=1
                context=(context[-1],unit);self.total+=1

    def row(self,role,context):
        context=tuple(context);key=role,context
        if key not in self.cache:
            a,b,c=self.c0.get(role,{}),self.c1.get((role,context[-1]),{}),self.c2.get((role,context),{})
            n0,n1,n2=sum(a.values()),sum(b.values()),sum(c.values())
            probabilities=[]
            for unit in self.options:
                p=F(10*a.get(unit,0)+1,10*n0+len(self.options))
                p=(b.get(unit,0)+20*p)/(n1+20)
                probabilities.append((c.get(unit,0)+20*p)/(n2+20))
            assert sum(probabilities)==1 and min(probabilities)>0
            self.cache[key]=tuple(probabilities)
        return self.cache[key]

    def initial(self,role,first_flag=None,q_unit=None):
        key=role,first_flag,q_unit
        if key in self.initialcache:return self.initialcache[key]
        allowed=[unit for unit in self.alphabet if unit!=self.forbidden and
                 (first_flag is None or (unit==q_unit)==first_flag)]
        if not allowed:
            raise ValueError('Empty first-unit condition')
        row=self.row(role,(START,START));ps=[row[self.options.index(unit)] for unit in allowed]
        total=sum(ps)
        self.initialcache[key]=tuple(allowed),tuple(p/total for p in ps)
        return self.initialcache[key]

    def prefix_probability(self,word,role):
        word=tuple(word)
        if not word:return F(1)
        if not set(word)<=set(self.alphabet) or word[0]==self.forbidden:return F(0)
        units,ps=self.initial(role);p=ps[units.index(word[0])];context=(START,word[0])
        for unit in word[1:]:
            p*=self.row(role,context)[self.options.index(unit)];context=(context[-1],unit)
        return p

    def probability(self,word,role):
        word=tuple(word);key=word,role
        if key not in self.pcache:
            if not word or word[0]==self.forbidden or not set(word)<=set(self.alphabet):return F(0)
            context=(START,word[0]) if len(word)==1 else word[-2:]
            self.pcache[key]=self.prefix_probability(word,role)*self.row(role,context)[-1]
        return self.pcache[key]

    def sample(self,rng,role,q_unit=None,first_flag=None,cap=256):
        firstkey=role,'INITIAL',q_unit,first_flag
        if firstkey not in self.cdfcache:
            units,ps=self.initial(role,first_flag,q_unit);self.cdfcache[firstkey]=(units,integer_cdf(ps))
        units,cdf=self.cdfcache[firstkey];word=[units[select(rng,cdf)]];context=(START,word[0])
        while True:
            key=role,context
            if key not in self.cdfcache:
                self.cdfcache[key]=(self.options,integer_cdf(self.row(role,context)))
            units,cdf=self.cdfcache[key];unit=units[select(rng,cdf)]
            if unit==EOS:return tuple(word)
            if len(word)>=cap:raise GenerationCensor(word,unit)
            word.append(unit);context=(context[-1],unit)

    def stopping_lower_bound(self):
        n=self.total
        return F(1,10*n+len(self.options))*F(20,n+20)**2

    def snapshot(self):
        return dict(alphabet=self.alphabet,forbidden_first=self.forbidden,total=self.total,
            c0=[dict(role=r,counts=dict(v)) for r,v in sorted(self.c0.items())],
            c1=[dict(role=r,previous=p,counts=dict(v)) for (r,p),v in sorted(self.c1.items())],
            c2=[dict(role=r,context=c,counts=dict(v)) for (r,c),v in sorted(self.c2.items())])

class WordPrior:
    def __init__(self,records,alphabet,q_unit,forbidden_first=None):
        records=list(records);self.q=q_unit
        self.lm=StoppedUnits(records,alphabet,forbidden_first)
        self.words=defaultdict(Counter);self.lexcache={};self.pcache={};self.masscache={}
        for word,role in records:self.words[role][tuple(word)]+=1
        self.totals={r:sum(v.values()) for r,v in self.words.items()}

    def probability(self,word,role):
        word=tuple(word);key=word,role
        if key not in self.pcache:
            counts=self.words.get(role,{})
            lm=self.lm.probability(word,role)
            self.pcache[key]=(F(counts.get(word,0),self.totals[role])+lm)/2 if counts else lm
        return self.pcache[key]

    def first_mass(self,role,flag=True):
        if (role,flag) in self.masscache:return self.masscache[role,flag]
        units,ps=self.lm.initial(role)
        lm=sum((p for unit,p in zip(units,ps) if (unit==self.q)==flag),F(0))
        counts=self.words.get(role,{})
        empirical=F(sum(v for w,v in counts.items() if (w[0]==self.q)==flag),self.totals[role]) if counts else F(0)
        self.masscache[role,flag]=(empirical+lm)/2 if counts else lm
        return self.masscache[role,flag]

    def sample(self,rng,role,first_flag=None,cap=256):
        counts=self.words.get(role,{})
        key=role,first_flag
        if key not in self.lexcache:
            selected={w:n for w,n in counts.items() if first_flag is None or (w[0]==self.q)==first_flag}
            words=tuple(sorted(selected));n=sum(selected.values())
            self.lexcache[key]=(words,integer_cdf([F(selected[w],n) for w in words]) if words else None,n)
        words,cdf,selected_total=self.lexcache[key]
        if first_flag is None:
            mixture=F(1,2) if counts else F(0)
        else:
            units,ps=self.lm.initial(role)
            lm_mass=sum((p for unit,p in zip(units,ps) if (unit==self.q)==first_flag),F(0))
            lex_mass=F(selected_total,self.totals[role]) if counts else F(0)
            mixture=lex_mass/(lex_mass+lm_mass) if counts else F(0)
        if bernoulli(rng,mixture):
            word=words[select(rng,cdf)]
            if len(word)>cap:raise GenerationCensor(word[:cap],word[cap],word)
            return word
        return self.lm.sample(rng,role,self.q,first_flag,cap)

    def snapshot(self):
        return dict(lm=self.lm.snapshot(),words=[dict(role=r,entries=[[w,n] for w,n in sorted(v.items())]) for r,v in sorted(self.words.items())])

class ProductiveQ:
    def __init__(self,records,alphabet,q_unit='q',y_unit='y'):
        self.q=q_unit;self.y=y_unit;records=list(records)
        if not records:raise ValueError('Nonempty fitting observations required')
        if q_unit==y_unit or q_unit not in alphabet or y_unit not in alphabet:
            raise ValueError('Distinct diagnostic units must belong to the fixed alphabet')
        self.raw=WordPrior([(r['word'],r['role']) for r in records],alphabet,q_unit)
        self.base_records=[];self.roleq=defaultdict(Counter);self.wordq=defaultdict(Counter)
        self.localq=defaultdict(Counter);self.rawqy=defaultdict(Counter)
        for r in records:
            word=tuple(r['word']);role=r['role'];b=r['previous_end']==self.y
            self.rawqy[role,b][word[0]==self.q]+=1
            canonical=self.canonical(word)
            if canonical is None:continue
            base,q=canonical;self.base_records.append((base,role))
            self.roleq[role][q]+=1;self.wordq[role,base[0]][q]+=1;self.localq[role,base[0],b][q]+=1
        self.base=WordPrior(self.base_records,alphabet,q_unit,forbidden_first=q_unit)

    def canonical(self,word):
        word=tuple(word)
        if not word:return None
        if word[0]!=self.q:return word,False
        if len(word)>1 and word[1]!=self.q:return word[1:],True
        return None

    def prefix_probability(self,role,first,b,local):
        counts=self.roleq.get(role,{})
        p=F(2*counts.get(True,0)+1,2*sum(counts.values())+2)
        counts=self.wordq.get((role,first),{})
        p=(counts.get(True,0)+20*p)/(sum(counts.values())+20)
        if local:
            counts=self.localq.get((role,first,b),{})
            p=(counts.get(True,0)+20*p)/(sum(counts.values())+20)
        return p

    def adjusted_q(self,role,b):
        mass=self.raw.first_mass(role);counts=self.rawqy.get((role,b),{})
        return (counts.get(True,0)+20*mass)/(sum(counts.values())+20)

    def probabilities(self,word,role,previous_end):
        word=tuple(word);raw=self.raw.probability(word,role)
        if not raw:raise ValueError('Supported nonempty unit word required')
        b=previous_end==self.y;mass=self.raw.first_mass(role);p=self.adjusted_q(role,b)
        rawqy=raw*(p/mass if word[0]==self.q else (1-p)/(1-mass))
        result=dict(RAW=raw,RAW_QY=rawqy);canonical=self.canonical(word)
        for local,name in ((False,'WORD_Q'),(True,'LOCAL_Q')):
            channel=F(0)
            if canonical is not None:
                base,q=canonical;p=self.prefix_probability(role,base[0],b,local)
                channel=self.base.probability(base,role)*(p if q else 1-p)
            result[name]=(raw+channel)/2
        return result

    def sample(self,name,rng,role,previous_end,cap=256):
        if name not in MODELS:raise ValueError(name)
        b=previous_end==self.y
        if name=='RAW':
            try:return self.raw.sample(rng,role,cap=cap)
            except GenerationCensor as error:
                error.stage='RAW';raise
        if name=='RAW_QY':
            flag=bernoulli(rng,self.adjusted_q(role,b))
            try:return self.raw.sample(rng,role,first_flag=flag,cap=cap)
            except GenerationCensor as error:
                error.stage='RAW_QY';raise
        if bernoulli(rng,F(1,2)):
            try:return self.raw.sample(rng,role,cap=cap)
            except GenerationCensor as error:
                error.stage='RAW_FALLBACK';raise
        try:base=self.base.sample(rng,role,cap=cap)
        except GenerationCensor as error:
            error.stage='LATENT_BASE';raise
        q=bernoulli(rng,self.prefix_probability(role,base[0],b,name=='LOCAL_Q'))
        word=(self.q,)+base if q else base
        if len(word)>cap:
            error=GenerationCensor(word[:cap],word[cap],word);error.stage='DECORATED_WORD';raise error
        return word

    def snapshot(self):
        return dict(q_unit=self.q,y_unit=self.y,raw=self.raw.snapshot(),base=self.base.snapshot(),
            roleq=[dict(role=r,counts={str(int(q)):n for q,n in c.items()}) for r,c in sorted(self.roleq.items())],
            wordq=[dict(role=r,first=f,counts={str(int(q)):n for q,n in c.items()}) for (r,f),c in sorted(self.wordq.items())],
            localq=[dict(role=r,first=f,b=b,counts={str(int(q)):n for q,n in c.items()}) for (r,f,b),c in sorted(self.localq.items())],
            rawqy=[dict(role=r,b=b,counts={str(int(q)):n for q,n in c.items()}) for (r,b),c in sorted(self.rawqy.items())])
