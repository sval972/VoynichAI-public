"""Matched stationary star/chain word processes; finite anchor integration."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import exp,expm1,fsum,log,log1p
from random import Random
from tools import E1539 as science
from tools.E1545 import word_probability

NEG=-float('inf');S=F(1,12);C=1-S;ETA=S*S
LS,LC,LETA,LC2=map(lambda x:log(float(x)),(S,C,ETA,1-ETA))
LTD=LS-LC;ROLE=science.old.prior.ROLE


def lsum(values):
    values=list(values);top=max(values,default=NEG)
    return top if top==NEG else top+log(fsum(exp(x-top) for x in values))


def lexpm1(x):
    assert x>=0
    return NEG if x==0 else x+log1p(-exp(-x)) if x>50 else log(expm1(x))


def midpoint(interval):
    lo,hi=map(float,interval);assert 0<lo<=hi
    return lo+(hi-lo)/2


class QKernel:
    def __init__(self,base,q,audit,lengths):
        self.base,self.q,self.audit,self.lengths=base,q,audit,lengths;self.alphabet=base.alphabet
        self.qmass=sum((p for c,p in base.initial.items() if (c=='q')==bool(q)),F());assert 0<self.qmass<=1
        self.lq=log(float(self.qmass));self.logs={};self.moves_cache={};self.stays={};self.r1cache={};self.r2cache={};self.exact_cache={};self.minimum_raw_stay=1.
    def logp(self,w):
        assert bool(w.startswith('q'))==bool(self.q)
        if w not in self.logs:self.logs[w]=self.base.word_log(w)-self.lq
        return self.logs[w]
    def pL(self,L):
        p=self.lengths[L];assert p>0;return p
    def degree(self,w):return (len(w)-1)*(len(self.alphabet)-1)+(0 if self.q else len(self.alphabet)-2)
    def moves(self,w):
        if w not in self.moves_cache:
            self.moves_cache[w]=[(j,c) for j,old in enumerate(w) if not(j==0 and self.q) for c in self.alphabet if c!=old and not(j==0 and c=='q')]
        return self.moves_cache[w]
    def neighbors(self,w):return [w]+[w[:j]+c+w[j+1:] for j,c in self.moves(w)]
    def stay(self,w):
        if w not in self.stays:
            moves=self.moves(w)
            if not moves:value=1.
            elif self.audit:
                value=1-fsum(exp(min(0.,self.logp(w[:j]+c+w[j+1:])-self.logp(w))) for j,c in moves)/len(moves)
            else:value=1-fsum(exp(min(0.,self.base.change(w,j,c))) for j,c in moves)/len(moves)
            self.minimum_raw_stay=min(self.minimum_raw_stay,value);assert -1e-12<=value<=1
            self.stays[w]=max(0.,value)
        return self.stays[w]
    def r1(self,a,b):
        if len(a)!=len(b) or a.startswith('q')!=b.startswith('q'):return NEG
        key=tuple(sorted((a,b)))
        if key not in self.r1cache:
            if a==b:
                p=self.stay(a);value=log(p)-self.logp(a) if p else NEG
            elif sum(x!=y for x,y in zip(a,b,strict=True))==1:
                D=self.degree(a);assert D==self.degree(b) and D>0;value=-log(D)-max(self.logp(a),self.logp(b))
            else:value=NEG
            self.r1cache[key]=value
        return self.r1cache[key]
    def r2(self,a,b):
        if len(a)!=len(b) or a.startswith('q')!=b.startswith('q'):return NEG
        key=tuple(sorted((a,b)))
        if key not in self.r2cache:
            changed=[j for j,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
            if len(changed)>2:value=NEG
            else:
                if self.audit:mids=[m for m in self.neighbors(a) if sum(x!=y for x,y in zip(m,b,strict=True))<=1]
                elif not changed:mids=self.neighbors(a)
                elif len(changed)==1:
                    j=changed[0];mids=[a[:j]+c+a[j+1:] for c in self.alphabet if not(j==0 and c=='q')]
                else:mids=[a[:j]+b[j]+a[j+1:] for j in changed]
                terms=[]
                for m in mids:
                    x,y=self.r1(a,m),self.r1(m,b)
                    if x!=NEG and y!=NEG:terms.append(self.logp(m)+x+y)
                value=lsum(terms)
            self.r2cache[key]=value
        return self.r2cache[key]
    def step(self,w,rng):
        n=len(self.alphabet);front=0 if self.q else n-2;D=front+(len(w)-1)*(n-1)
        if not D:return w
        u=rng.randrange(D)
        if u<front:j=0;cs=[c for c in self.alphabet if c!=w[0] and c!='q'];c=cs[u]
        else:u-=front;j=1+u//(n-1);cs=[c for c in self.alphabet if c!=w[j]];c=cs[u%(n-1)]
        v=w[:j]+c+w[j+1:]
        def exact(x):
            if hasattr(self.base,'P'):return self.base.P[x]
            if x not in self.exact_cache:self.exact_cache[x]=word_probability(self.base,x,self.audit)
            return self.exact_cache[x]
        ratio=exact(v)/exact(w)
        return v if ratio>=1 or rng.randrange(ratio.denominator)<ratio.numerator else w
    def draw(self,rng):
        if hasattr(self.base,'draw_q'):return self.base.draw_q(self.q,rng)
        if self.audit:units=self.base.model.sample(rng,ROLE,flag=bool(self.q),cap=256)
        else:units=self.base.model.sample(rng,ROLE,q_unit='q',first_flag=bool(self.q),cap=256)
        w=''.join(units);assert bool(w.startswith('q'))==bool(self.q);return w


class Star:
    def __init__(self,kernel,audit):
        self.kernel,self.audit=kernel,audit;self.counts=Counter();self.logg={};self.C={};self.obslogs=0.;self.n=0
    def add(self,w):
        self.n+=1;self.counts[w]+=1;self.obslogs+=self.kernel.logp(w)
        for a in self.kernel.neighbors(w):
            self.logg.setdefault(a,0.)
            r=self.kernel.r1(a,w)
            if r==NEG:continue
            if self.audit:
                value=fsum(n*lsum((0.,LTD+self.kernel.r1(a,v))) for v,n in self.counts.items())
                self.logg[a]=value
            else:
                old=self.logg.get(a,0.);increment=self.kernel.logp(a)+old+LTD+r;L=len(a)
                self.C[L]=lsum((self.C.get(L,NEG),increment));self.logg[a]=old+lsum((0.,LTD+r))
        if self.audit:
            cs=defaultdict(list)
            for a,g in self.logg.items():
                if g:cs[len(a)].append(self.kernel.logp(a)+lexpm1(g))
            self.C={L:lsum(vs) for L,vs in cs.items()}
    def prefix(self):return self.obslogs+self.n*LC+lsum((0.,*self.C.values()))
    def joint_lengths(self,lengths):
        future=Counter(lengths)
        for w,n in self.counts.items():future[len(w)]-=n
        assert all(n>=0 for n in future.values())
        lens={L:n for L,n in future.items() if n};gl={L:n*lsum((0.,LTD-log(self.kernel.pL(L)))) for L,n in lens.items()}
        terms=[0.]+[log(self.kernel.pL(L))+lexpm1(g) for L,g in gl.items()]+[c+gl.get(L,0.) for L,c in self.C.items()]
        return self.obslogs+fsum(n*log(self.kernel.pL(L)) for L,n in lens.items())+len(lengths)*LC+lsum(terms)


def star_prefixes(words,kernels,audit):
    lengths={h:[len(w) for w in words if int(w.startswith('q'))==h] for h in (0,1)};states={h:Star(kernels[h],audit) for h in (0,1)};fullL=fsum(states[h].joint_lengths(lengths[h]) for h in (0,1));out=[0.];givenL=[0.];maxanchors=0
    for w in words:
        h=int(w.startswith('q'));states[h].add(w);out.append(fsum(s.prefix() for s in states.values()));givenL.append(fsum(states[h].joint_lengths(lengths[h]) for h in (0,1))-fullL);maxanchors=max(maxanchors,sum(len(s.logg) for s in states.values()))
    assert abs(givenL[-1]-(out[-1]-fullL))<1e-7
    return dict(q=out,L=givenL,length_joint=fullL,max_anchor_states=maxanchors)


def chain_length_log(lengths,kernel):
    if not lengths:return 0.
    return log(kernel.pL(lengths[0]))+fsum(lsum((LC2+log(kernel.pL(b)),LETA if a==b else NEG)) for a,b in zip(lengths,lengths[1:]))


def chain_prefixes(words,kernels):
    lengths={h:[len(w) for w in words if int(w.startswith('q'))==h] for h in (0,1)};fullL=fsum(chain_length_log(lengths[h],kernels[h]) for h in (0,1));last={};q=[0.];L=[0.]
    for w in words:
        h=int(w.startswith('q'));k=kernels[h];p=k.logp(w)
        if h not in last:factor=0.;den=log(k.pL(len(w)))
        else:factor=lsum((LC2,LETA+k.r2(last[h],w)));den=lsum((LC2+log(k.pL(len(w))),LETA if len(last[h])==len(w) else NEG))
        q.append(q[-1]+p+factor);L.append(L[-1]+p+factor-den);last[h]=w
    assert abs(L[-1]-(q[-1]-fullL))<1e-7
    return dict(q=q,L=L,length_joint=fullL)


def iid_prefixes(words,kernels):
    q=[0.];L=[0.];lenlog=0.
    for w in words:
        k=kernels[int(w.startswith('q'))];lp=k.logp(w);ll=log(k.pL(len(w)));q.append(q[-1]+lp);L.append(L[-1]+lp-ll);lenlog+=ll
    return dict(q=q,L=L,length_joint=lenlog)


def mixture_prefixes(components,logweights,audit):
    norm=lsum(logweights);weights=[w-norm for w in logweights];n=len(components[0]);assert len(components)==len(weights)==2 and all(len(c)==n for c in components)
    if not audit:return [lsum(w+c[j] for w,c in zip(weights,components,strict=True)) for j in range(n)]
    out=[0.];posterior=weights
    for j in range(1,n):
        terms=[w+c[j]-c[j-1] for w,c in zip(posterior,components,strict=True)];step=lsum(terms);out.append(out[-1]+step);posterior=[x-step for x in terms]
    return out


def draw_tail(qbits,kernels,model,rng):
    assert model in ('STAR','CHAIN','IID');anchors={};last={};out=[]
    for h in qbits:
        k=kernels[h]
        if model=='STAR':
            if h not in anchors:anchors[h]=k.draw(rng)
            w=k.step(anchors[h],rng) if rng.randrange(12)==0 else k.draw(rng)
        elif model=='CHAIN' and h in last and rng.randrange(144)==0:w=k.step(k.step(last[h],rng),rng)
        else:w=k.draw(rng)
        last[h]=w;out.append(w)
    assert [int(w.startswith('q')) for w in out]==qbits
    return out


class Finite:
    alphabet=('a','b','q')
    def __init__(self,reverse=False):
        self.words=[''.join(cs) for n in (1,2) for cs in __import__('itertools').product(self.alphabet,repeat=n)];weights=list(range(1,len(self.words)+1));weights=weights[::-1] if reverse else weights;total=sum(weights);self.P={w:F(n,total) for w,n in zip(self.words,weights,strict=True)};self.initial={c:sum((p for w,p in self.P.items() if w.startswith(c)),F()) for c in self.alphabet}
    def word_log(self,w):return log(float(self.P[w]))
    def change(self,w,j,c):return self.word_log(w[:j]+c+w[j+1:])-self.word_log(w)
    def draw_q(self,q,rng):
        ps={w:p for w,p in self.P.items() if int(w.startswith('q'))==q};den=sum(ps.values(),F());ps={w:p/den for w,p in ps.items()};D=__import__('math').lcm(*(p.denominator for p in ps.values()));u=rng.randrange(D)
        for w,p in ps.items():
            u-=int(p*D)
            if u<0:return w
        raise AssertionError('finite exact CDF')


def finite_reference(base,q):
    words=[w for w in base.words if int(w.startswith('q'))==q];mass=sum((base.P[w] for w in words),F());P={w:base.P[w]/mass for w in words};K={}
    for a in words:
        neighbors=[b for b in words if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1];row={b:F() for b in words}
        if not neighbors:row[a]=F(1)
        else:
            for b in neighbors:row[b]=min(F(1),P[b]/P[a])/len(neighbors)
            row[a]=1-sum(row.values())
        K[a]=row;assert sum(row.values())==1
    K2={a:{b:sum((K[a][m]*K[m][b] for m in words),F()) for b in words} for a in words}
    return words,P,K,K2


def selfcheck():
    from itertools import product
    checks=0;longer_difference=F();prefix_delta=0.;draws=0
    for reverse in (False,True):
        base=Finite(reverse);refs={h:finite_reference(base,h) for h in (0,1)};kernels=[]
        for audit in (False,True):
            ks={}
            for h,(words,P,K,K2) in refs.items():
                lengths={L:float(sum((p for w,p in P.items() if len(w)==L),F())) for L in (1,2)};k=QKernel(base,h,audit,lengths);ks[h]=k
                for a in words:
                    assert sum((P[v]*K[v][a] for v in words),F())==P[a]
                    for b in words:
                        assert P[a]*K[a][b]==P[b]*K[b][a]
                        for method,truth in ((k.r1,K[a][b]/P[b]),(k.r2,K2[a][b]/P[b])):
                            got=method(a,b);assert (got==NEG and truth==0) or abs(exp(got)-float(truth))<1e-10;checks+=1
            kernels.append(ks)
        for qbits in (list(qs) for n in range(1,4) for qs in product((0,1),repeat=n)):
            totals={m:F() for m in ('STAR','CHAIN','IID')};Ltotals=defaultdict(lambda:{m:F() for m in totals})
            for ws in product(*(refs[h][0] for h in qbits)):
                prob={m:F(1) for m in totals}
                for h in (0,1):
                    obs=[w for w in ws if int(w.startswith('q'))==h]
                    if not obs:continue
                    words,P,K,K2=refs[h];star=sum((P[a]*__import__('math').prod(C*P[w]+S*K[a][w] for w in obs) for a in words),F());chain=P[obs[0]]*__import__('math').prod((1-ETA)*P[w]+ETA*K2[v][w] for v,w in zip(obs,obs[1:]));iid=__import__('math').prod(P[w] for w in obs)
                    prob['STAR']*=star;prob['CHAIN']*=chain;prob['IID']*=iid
                if max(Counter(qbits).values())<=2:assert prob['STAR']==prob['CHAIN']
                else:longer_difference=max(longer_difference,abs(prob['STAR']-prob['CHAIN']))
                for m,p in prob.items():totals[m]+=p;Ltotals[tuple(map(len,ws))][m]+=p
                for audit,ks in zip((False,True),kernels,strict=True):
                    arrays=dict(STAR=star_prefixes(ws,ks,audit),CHAIN=chain_prefixes(ws,ks),IID=iid_prefixes(ws,ks))
                    for m,d in arrays.items():prefix_delta=max(prefix_delta,abs(d['q'][-1]-log(float(prob[m]))));assert prefix_delta<1e-9
            assert all(p==1 for p in totals.values())
            for Ls,normalizers in Ltotals.items():
                for audit,ks in zip((False,True),kernels,strict=True):
                    sums={m:0. for m in totals}
                    for ws in product(*([w for w in refs[h][0] if len(w)==L] for h,L in zip(qbits,Ls,strict=True))):
                        arrays=dict(STAR=star_prefixes(ws,ks,audit),CHAIN=chain_prefixes(ws,ks),IID=iid_prefixes(ws,ks))
                        for m,d in arrays.items():assert abs(d['length_joint']-log(float(normalizers[m])))<1e-9;sums[m]+=exp(d['L'][-1])
                    assert all(abs(v-1)<1e-9 for v in sums.values())
        for model in ('STAR','CHAIN','IID'):
            a,b=[draw_tail([0,0,1,0,1,1],ks,model,Random(1563000)) for ks in kernels];assert a==b;draws+=1
    assert longer_difference>0
    aa=[[0.,-1.,-3.],[0.,-2.,-2.5]];x,y=[mixture_prefixes(aa,[log(.4),log(.6)],q) for q in (False,True)];assert max(abs(a-b) for a,b in zip(x,y))<1e-12
    return dict(status='PASS',source_payload_reads=0,exact_kernel_pair_checks=checks,all_q_prefix_normalization_through3=True,entire_length_vector_conditional_normalization=True,same_singleword_and_two_word_laws=True,positive_longer_dependence_counterexample=str(longer_difference),max_exact_prefix_log_delta=prefix_delta,independent_sampling_replays=draws,class_mixture_replay=True)
