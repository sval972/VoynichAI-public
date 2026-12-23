"""Unambiguous acyclic production counts and a normalized nonempty word law."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import exp,fsum,log,log1p
from random import Random
from tools import E1495 as previous
grammar=previous.grammar


def combine(a,b):return a+b


class Structure:
    def __init__(self,rules,root,audit):
        self.rules,self.root,self.audit=rules,root,audit;self.cache={};self.order=[];active=set();done=set();self.bounds={};self.derivations={}
        def visit(nt):
            assert nt in rules and nt not in active
            if nt in done:return
            active.add(nt);lows=[];highs=[];counts=[]
            for rhs in rules[nt]:
                lo=hi=0;count=1
                for t in rhs:
                    assert isinstance(t,str) and t
                    if t[0].isupper():
                        visit(t);lo+=self.bounds[t][0];hi+=self.bounds[t][1];count*=self.derivations[t]
                    else:lo+=len(t);hi+=len(t)
                lows.append(lo);highs.append(hi);counts.append(count)
            assert lows
            self.bounds[nt]=(min(lows),max(highs));self.derivations[nt]=sum(counts)
            active.remove(nt);done.add(nt);self.order.append(nt)
        visit(root)
        for nt in sorted(rules):visit(nt)
        self.alphabet=frozenset(c for rhss in rules.values() for rhs in rhss for t in rhs if not t[0].isupper() for c in t)

    def parse(self,word):
        if word in self.cache:return self.cache[word]
        if not set(word)<=self.alphabet or not self.bounds[self.root][0]<=len(word)<=self.bounds[self.root][1]:return None
        result=self._bottom_up(word) if self.audit else self._recursive(word)
        n,counts=result
        if n>1:raise ValueError('Ambiguous source production derivation; refuse rather than choose')
        value=tuple((nt,i,k) for (nt,i),k in sorted(counts.items())) if n else None
        self.cache[word]=value;return value

    def _recursive(self,word):
        @lru_cache(None)
        def ntparse(nt,start,end):
            if not self.bounds[nt][0]<=end-start<=self.bounds[nt][1]:return 0,Counter()
            total=0;chosen=Counter()
            for alt,rhs in enumerate(self.rules[nt]):
                @lru_cache(None)
                def seq(at,cursor):
                    if at==len(rhs):return (1,Counter()) if cursor==end else (0,Counter())
                    token=rhs[at]
                    if not token[0].isupper():
                        following=cursor+len(token)
                        return seq(at+1,following) if following<=end and word.startswith(token,cursor) else (0,Counter())
                    number=0;first=Counter();lo,hi=self.bounds[token]
                    for stop in range(cursor+lo,min(end,cursor+hi)+1):
                        n,head=ntparse(token,cursor,stop)
                        if not n:continue
                        m,tail=seq(at+1,stop)
                        if not m:continue
                        if not number:first=combine(head,tail)
                        number=min(2,number+n*m)
                        if number==2:break
                    return number,first
                number,derivation=seq(0,start)
                if number:
                    if not total:chosen=derivation.copy();chosen[nt,alt]+=1
                    total=min(2,total+number)
                    if total==2:break
            return total,chosen
        return ntparse(self.root,0,len(word))

    def _bottom_up(self,word):
        chart={};n=len(word)
        for nt in self.order:
            table={}
            for start in range(n+1):
                for alt,rhs in enumerate(self.rules[nt]):
                    states={start:(1,Counter())}
                    for token in rhs:
                        following={}
                        for cursor,(number,counts) in states.items():
                            if token[0].isupper():
                                options=[(end,m,more) for end,(m,more) in chart[token].get(cursor,{}).items()]
                            else:
                                end=cursor+len(token);options=[(end,1,Counter())] if end<=n and word.startswith(token,cursor) else []
                            for end,m,more in options:
                                old=following.get(end)
                                following[end]=(min(2,(old[0] if old else 0)+number*m),old[1] if old else combine(counts,more))
                        states=following
                    for end,(number,counts) in states.items():
                        old=table.get((start,end));chosen=old[1] if old else counts.copy()
                        if old is None:chosen[nt,alt]+=1
                        table[start,end]=(min(2,(old[0] if old else 0)+number),chosen)
            by_start=defaultdict(dict)
            for (start,end),value in table.items():by_start[start][end]=value
            chart[nt]=by_start
        return chart[self.root].get(0,{}).get(n,(0,Counter()))


class RuleLaw:
    def __init__(self,structure,counts,audit,budget=lambda:None):
        self.structure,self.audit=structure,audit;self.counts={nt:[0]*len(rhss) for nt,rhss in structure.rules.items()};self.logs={}
        accepted=rejected=0;parsed=[]
        for w,c in sorted(counts.items()):
            budget();assert w and type(c) is int and c>0
            derivation=structure.parse(w)
            if derivation is None:rejected+=c;continue
            accepted+=c;parsed.append([w,c,list(derivation)])
            for nt,i,n in derivation:self.counts[nt][i]+=c*n
        self.ps={nt:[Fraction(c+1,sum(xs)+len(xs)) for c in xs] for nt,xs in self.counts.items()}
        epsilon={}
        for nt in structure.order:
            terms=[]
            for p,rhs in zip(self.ps[nt],structure.rules[nt],strict=True):
                probability=float(p)
                for t in rhs:probability*=epsilon[t] if t[0].isupper() else 0.
                terms.append(probability)
            epsilon[nt]=fsum(terms)
        self.epsilon=epsilon[structure.root];assert 0<=self.epsilon<1
        self.log_nonempty=log1p(-self.epsilon)
        self.certificate=dict(accepted_tokens=accepted,rejected_tokens=rejected,rule_counts=self.counts,
            probabilities={nt:[str(p) for p in ps] for nt,ps in self.ps.items()},epsilon_probability=self.epsilon,
            nonempty_probability=1-self.epsilon,parse_digest=previous.sha256(previous.encode(parsed)).hexdigest())

    def word_log(self,word):
        assert word
        if word not in self.logs:
            derivation=self.structure.parse(word)
            self.logs[word]=-float('inf') if derivation is None else fsum(n*log(float(self.ps[nt][i])) for nt,i,n in derivation)-self.log_nonempty
        return self.logs[word]

    def choose(self,nt,rng):
        u=rng.random();total=0.
        for i,p in enumerate(self.ps[nt]):
            total+=float(p)
            if u<total or i==len(self.ps[nt])-1:return self.structure.rules[nt][i]
        raise AssertionError('production probabilities')

    def draw(self,rng):
        def expand(nt):return ''.join(expand(t) if t[0].isupper() else t for t in self.choose(nt,rng))
        for _ in range(10000):
            if self.audit:
                stack=[self.structure.root];pieces=[]
                while stack:
                    t=stack.pop()
                    if t[0].isupper():stack.extend(reversed(self.choose(t,rng)))
                    else:pieces.append(t)
                word=''.join(pieces)
            else:word=expand(self.structure.root)
            assert len(word)<=self.structure.bounds[self.structure.root][1]
            if word:return word
        raise ArithmeticError('nonempty grammar rejection cap; preserve partial')


class Component:
    def __init__(self,hard,production):
        self.hard,self.production=hard,production;self.baseline=hard.baseline;self.escape=hard.escape;self.alphabet=hard.alphabet
        self.certificate=production.certificate|dict(escape=self.escape,fitted_accepted_mass=hard.certificate['fitted_accepted_mass'],
            outside_density_identical=True,coverage_identical=True)
    def word_log(self,w):
        b=log(self.escape)+self.baseline.word_log(w)
        if self.escape==1:return b
        return previous.prior.prior.prior.logsum((b,log1p(-self.escape)+self.production.word_log(w)))
    def draw(self,rng):return self.baseline.draw(rng) if rng.random()<self.escape else self.production.draw(rng)


def selfcheck(audit):
    rules={'S':[['P','A','A'],[]],'P':[['q'],[]],'A':[['a'],['b']]}
    s=Structure(rules,'S',audit);peer=Structure(rules,'S',not audit);counts=Counter(aa=4,qaa=2,ab=3,qbb=1,x=2)
    law=RuleLaw(s,counts,audit);other=RuleLaw(peer,counts,not audit);language=grammar.direct_language(rules,'S')
    assert len(language)==s.derivations['S']==9
    for length in range(5):
        for chars in product('abqx',repeat=length):
            word=''.join(chars);assert s.parse(word)==peer.parse(word)
            assert (s.parse(word) is not None)==(word in language)
    assert law.counts['A']==[15,5] and law.counts['P']==[3,7] and law.counts['S']==[10,0]
    assert law.ps['A']==[Fraction(8,11),Fraction(3,11)] and abs(law.epsilon-1/12)<1e-12
    assert abs(fsum(exp(law.word_log(w)) for w in language if w)-1)<1e-12
    assert law.word_log('x')==-float('inf')
    for seed in range(200):assert law.draw(Random(seed))==other.draw(Random(seed)) in language-{''}
    ambiguous={'S':[['A'],['a']],'A':[['a']]}
    try:Structure(ambiguous,'S',audit).parse('a')
    except ValueError:pass
    else:raise AssertionError('ambiguous grammar must be refused')
    # Full finite mixture check with an outside form, independent of order2 B.
    vocabulary=sorted(language-{''})+['x'];weights={w:(i+1)/sum(range(1,len(vocabulary)+1)) for i,w in enumerate(vocabulary)}
    class Finite:
        alphabet=('a','b','q','x')
        def word_log(self,w):return log(weights[w])
        def draw(self,rng):
            u=rng.random();total=0.
            for w,p in weights.items():
                total+=p
                if u<total:return w
            return vocabulary[-1]
    class Hard:
        baseline=Finite();escape=.4;alphabet=Finite.alphabet
        Z=1-weights['x'];certificate=dict(fitted_accepted_mass=1-.4*weights['x'])
        def word_log(self,w):return self.baseline.word_log(w)+log(self.escape+(1-self.escape)/self.Z if w!='x' else self.escape)
        def draw(self,rng):
            if rng.random()<self.escape:return self.baseline.draw(rng)
            u=rng.random();total=0.
            for w,p in weights.items():
                if w=='x':continue
                total+=p/self.Z
                if u<total:return w
            return vocabulary[-2]
    hard=Hard();component=Component(hard,law)
    assert abs(fsum(exp(component.word_log(w)) for w in vocabulary)-1)<1e-12
    assert component.word_log('x')==hard.word_log('x')
    assert abs(fsum(exp(component.word_log(w)) for w in vocabulary if w!='x')-hard.certificate['fitted_accepted_mass'])<1e-12
    for seed in range(500):
        a=hard.draw(Random(seed));b=component.draw(Random(seed));assert (a in language)==(b in language)
        if a=='x':assert a==b
    component2=Component(hard,RuleLaw(s,Counter(ba=4,qab=10,qbb=2),audit))
    mixture=previous.prior.prior.MixtureLaw([component,component2],Fraction(2,5),audit)
    total=[]
    for ws in product(vocabulary,repeat=2):
        x=previous.full_prefix(ws,mixture,audit);y=previous.full_prefix(ws,mixture,not audit)
        assert max(abs(a-b) for a,b in zip(x,y,strict=True))<1e-12;total.append(exp(x[-1]))
    assert abs(fsum(total)-1)<1e-12
    return dict(independent_unique_parses=True,ambiguous_derivation_refused=True,epsilon_and_repeated_nonterminal=True,
        exact_token_multiplicity=True,exact_fraction_production_probabilities=True,DAG_epsilon_and_nonempty_normalization=True,
        exhaustive_finite_word_mass=True,recursive_stack_generation_replay=True,mixture_coverage_equal=True,
        outside_density_equal=True,pathwise_membership_equal=True,complete_mixture_prefixes=True)
