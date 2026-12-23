"""Independent E1112 probability/sampling oracle from independently checked counts."""
from collections import Counter
from fractions import Fraction as F
from math import lcm

S='<START>';END='<EOS>'

class OracleCensor(Exception):
    def __init__(self,prefix,next_unit,full_word=None,stage='UNSPECIFIED'):
        self.prefix=tuple(prefix);self.next_unit=next_unit;self.full_word=full_word;self.stage=stage

def decision(rng,p):
    if p==0:return False
    if p==1:return True
    return rng.randrange(p.denominator)<p.numerator

def choose(rng,items,probabilities,cache,key):
    if key not in cache:
        assert sum(probabilities)==1
        denominator=lcm(*(p.denominator for p in probabilities));cum=[];running=0
        for p in probabilities:
            running+=p.numerator*(denominator//p.denominator);cum.append(running)
        assert running==denominator
        cache[key]=cum,denominator
    cumulative,denominator=cache[key];ticket=rng.randrange(denominator)
    return items[next(i for i,v in enumerate(cumulative) if ticket<v)]

class OraclePrior:
    def __init__(self,snapshot,q):
        self.q=q;lm=snapshot['lm'];self.alphabet=tuple(lm['alphabet']);self.options=(*self.alphabet,END)
        self.forbidden=lm['forbidden_first'];self.total=lm['total']
        self.zero={r['role']:r['counts'] for r in lm['c0']}
        self.one={(r['role'],r['previous']):r['counts'] for r in lm['c1']}
        self.two={(r['role'],tuple(r['context'])):r['counts'] for r in lm['c2']}
        self.lex={r['role']:{tuple(w):n for w,n in r['entries']} for r in snapshot['words']}
        self.rowcache={};self.firstcache={};self.masscache={};self.probcache={};self.drawcache={};self.lexcache={}

    def vector(self,role,state):
        key=role,tuple(state)
        if key not in self.rowcache:
            d0=self.zero.get(role,{});d1=self.one.get((role,state[-1]),{});d2=self.two.get(key,{})
            n0,n1,n2=sum(d0.values()),sum(d1.values()),sum(d2.values())
            answer=[]
            for unit in self.options:
                u=F(10*d0.get(unit,0)+1,10*n0+len(self.options))
                v=F(d1.get(unit,0),n1+20)+F(20,n1+20)*u
                answer.append(F(d2.get(unit,0),n2+20)+F(20,n2+20)*v)
            assert sum(answer)==1 and min(answer)>0
            self.rowcache[key]=tuple(answer)
        return self.rowcache[key]

    def first(self,role,flag=None):
        key=role,flag
        if key not in self.firstcache:
            vector=self.vector(role,(S,S));units=[];prob=[]
            for unit,p in zip(self.options,vector):
                if unit==END or unit==self.forbidden:continue
                if flag is not None and (unit==self.q)!=flag:continue
                units.append(unit);prob.append(p)
            total=sum(prob);assert total>0
            self.firstcache[key]=tuple(units),tuple(p/total for p in prob)
        return self.firstcache[key]

    def lm_probability(self,word,role):
        word=tuple(word)
        if not word or word[0]==self.forbidden or not set(word)<=set(self.alphabet):return F(0)
        units,prob=self.first(role);value=prob[units.index(word[0])];state=(S,word[0])
        for unit in (*word[1:],END):
            value*=self.vector(role,state)[self.options.index(unit)]
            state=(state[-1],unit)
        return value

    def probability(self,word,role):
        key=tuple(word),role
        if key not in self.probcache:
            lm=self.lm_probability(word,role);lex=self.lex.get(role,{})
            self.probcache[key]=(lm+F(lex.get(tuple(word),0),sum(lex.values())))/2 if lex else lm
        return self.probcache[key]

    def mass(self,role,flag):
        key=role,flag
        if key not in self.masscache:
            units,ps=self.first(role)
            lm=sum((p for unit,p in zip(units,ps) if (unit==self.q)==flag),F(0));lex=self.lex.get(role,{})
            self.masscache[key]=(lm+F(sum(n for w,n in lex.items() if (w[0]==self.q)==flag),sum(lex.values())))/2 if lex else lm
        return self.masscache[key]

    def sample(self,rng,role,flag=None,cap=256):
        key=role,flag;lex=self.lex.get(role,{})
        if key not in self.lexcache:
            words=tuple(sorted(w for w in lex if flag is None or (w[0]==self.q)==flag))
            selected=sum(lex[w] for w in words)
            weight=F(1,2) if lex else F(0)
            if flag is not None and lex:
                units,ps=self.first(role)
                lm_mass=sum((p for unit,p in zip(units,ps) if (unit==self.q)==flag),F(0))
                lex_mass=F(selected,sum(lex.values()));weight=lex_mass/(lex_mass+lm_mass)
            self.lexcache[key]=words,tuple(F(lex[w],selected) for w in words),weight
        words,prob,weight=self.lexcache[key]
        if decision(rng,weight):
            word=choose(rng,words,prob,self.drawcache,('LEX',role,flag))
            if len(word)>cap:raise OracleCensor(word[:cap],word[cap],word)
            return word
        units,prob=self.first(role,flag)
        first=choose(rng,units,prob,self.drawcache,('INITIAL',role,flag));word=[first];state=(S,first)
        while True:
            unit=choose(rng,self.options,self.vector(role,state),self.drawcache,('BODY',role,state))
            if unit==END:return tuple(word)
            if len(word)>=cap:raise OracleCensor(word,unit)
            word.append(unit);state=(state[-1],unit)

class OracleModel:
    def __init__(self,snapshot):
        self.q=snapshot['q_unit'];self.y=snapshot['y_unit']
        self.raw=OraclePrior(snapshot['raw'],self.q);self.base=OraclePrior(snapshot['base'],self.q)
        self.pooled={r['role']:r['counts'] for r in snapshot['roleq']}
        self.context={(r['role'],r['first']):r['counts'] for r in snapshot['wordq']}
        self.local={(r['role'],r['first'],r['b']):r['counts'] for r in snapshot['localq']}
        self.adjust={(r['role'],r['b']):r['counts'] for r in snapshot['rawqy']}

    def prefix(self,role,first,b,local):
        pooled=self.pooled.get(role,{})
        prior=F(2*pooled.get('1',0)+1,2*sum(pooled.values())+2)
        c=self.context.get((role,first),{});word=(c.get('1',0)+20*prior)/(sum(c.values())+20)
        if not local:return word
        c=self.local.get((role,first,b),{})
        return (c.get('1',0)+20*word)/(sum(c.values())+20)

    def adjusted(self,role,b):
        counts=self.adjust.get((role,b),{})
        return (counts.get('1',0)+20*self.raw.mass(role,True))/(sum(counts.values())+20)

    def density(self,word,role,previous):
        word=tuple(word);base=None;flag=False;b=previous==self.y
        if word and word[0]!=self.q:base=word
        elif len(word)>1 and word[1]!=self.q:base=word[1:];flag=True
        raw=self.raw.probability(word,role);mass=self.raw.mass(role,True);p=self.adjusted(role,b)
        answer=dict(RAW=raw,RAW_QY=raw*(p/mass if word[0]==self.q else (1-p)/(1-mass)))
        for name,local in (('WORD_Q',False),('LOCAL_Q',True)):
            value=F(0)
            if base is not None:
                p=self.prefix(role,base[0],b,local)
                value=self.base.probability(base,role)*(p if flag else 1-p)
            answer[name]=F(1,2)*raw+F(1,2)*value
        return answer

    def sample(self,name,rng,role,previous,cap=256):
        b=previous==self.y
        if name in ('RAW','RAW_QY'):
            flag=decision(rng,self.adjusted(role,b)) if name=='RAW_QY' else None
            try:return self.raw.sample(rng,role,flag,cap)
            except OracleCensor as error:error.stage=name;raise
        if decision(rng,F(1,2)):
            try:return self.raw.sample(rng,role,cap=cap)
            except OracleCensor as error:error.stage='RAW_FALLBACK';raise
        try:base=self.base.sample(rng,role,cap=cap)
        except OracleCensor as error:error.stage='LATENT_BASE';raise
        q=decision(rng,self.prefix(role,base[0],b,name=='LOCAL_Q'));word=(self.q,)+base if q else base
        if len(word)>cap:raise OracleCensor(word[:cap],word[cap],word,'DECORATED_WORD')
        return word
