"""Stationary directed q/y law and its matched reversible symmetrization."""
from bisect import bisect_right
from collections import Counter
from itertools import product
from math import exp,fsum,log
from random import Random
import numpy as np
from tools import E1480 as profile
START,EOS=profile.prior.START,profile.prior.EOS
LAWS=('BASE','DIRECTED','REVERSIBLE')


def masses(b,audit,budget=lambda:None):
    letters=b.alphabet;n=len(letters);initial=np.array([float(b.initial[c]) for c in letters])
    first=[b.row((START,c)) for c in letters]
    end=np.array([fsum(initial[i]*float(first[i][EOS]) for i,c in enumerate(letters) if int(c=='y')==y) for y in (0,1)])
    alive=initial[:,None]*np.array([[float(r[c]) for c in letters] for r in first])
    rows=[[b.row((a,c)) for c in letters] for a in letters]
    stop=np.array([[float(r[EOS]) for r in rr] for rr in rows]);T=np.array([[[float(r[c]) for c in letters] for r in rr] for rr in rows])
    for length in range(2,2049):
        budget()
        if audit:
            end+=np.array([fsum(alive[a,j]*stop[a,j] for a in range(n) for j,c in enumerate(letters) if int(c=='y')==y) for y in (0,1)])
            alive=np.array([[fsum(alive[a,j]*T[a,j,k] for a in range(n)) for k in range(n)] for j in range(n)])
        else:
            stopped=np.sum(alive*stop,axis=0)
            end+=np.array([stopped[[int(c=='y')==y for c in letters]].sum() for y in (0,1)])
            alive=np.einsum('ab,abc->bc',alive,T)
        residual=float(alive.sum())
        if residual<=1e-16 and residual/float(end.min())<1e-10:break
    else:raise ArithmeticError('binary endpoint tail cap')
    error=abs(float(end.sum())+residual-1);assert error<1e-12 and float(end.min())>0
    end/=end.sum();starts=np.array([fsum(float(b.initial[c]) for c in letters if int(c=='q')==q) for q in (0,1)])
    assert float(starts.min())>0 and abs(float(starts.sum())-1)<1e-12
    return end,starts,dict(length=length,residual=residual,normalization_error=error,binary_relative_tail_bound=residual/float(end.min()),ending=end.tolist(),initial=starts.tolist())


def fit(counts,py,pq,audit):
    seed=np.array(counts,dtype=float)+16*py[:,None]*pq
    if audit:
        a,b=float(py[1]),float(pq[1]);lo=max(0.,a+b-1);hi=min(a,b)
        odds=log(seed[0,0])+log(seed[1,1])-log(seed[0,1])-log(seed[1,0])
        for _ in range(128):
            x=(lo+hi)/2
            if x==lo or x==hi:break
            h=np.array([[1-a-b+x,b-x],[a-x,x]])
            observed=log(h[0,0])+log(h[1,1])-log(h[0,1])-log(h[1,0])
            if observed<odds:lo=x
            else:hi=x
        x=(lo+hi)/2;H=np.array([[1-a-b+x,b-x],[a-x,x]])
    else:
        H=seed.copy()
        for _ in range(10000):
            H*=pq/H.sum(axis=0);H*=(py/H.sum(axis=1))[:,None]
            if float(np.max(np.abs(H.sum(axis=0)/pq-1)))<1e-14:break
        else:raise ArithmeticError('binary marginal calibration cap')
    F=H/(py[:,None]*pq)
    row=float(np.max(np.abs(F@pq-1)));column=float(np.max(np.abs(py@F-1)))
    scaling=np.log(H/seed);odds_error=abs(float(scaling[0,0]+scaling[1,1]-scaling[0,1]-scaling[1,0]))
    assert min(H.flatten())>0 and max(row,column)<=1e-12 and odds_error<=1e-9
    return H,F,dict(row_error=row,stationary_relative_error=column,log_odds_error=odds_error,input_counts=np.array(counts,dtype=int).tolist(),H=H.tolist(),F=F.tolist())


def factor(a,b,params,law):
    F=params['F'];forward=float(F[int(a.endswith('y')),int(b.startswith('q'))])
    if law=='BASE':return 1.
    if law=='DIRECTED':return forward
    assert law=='REVERSIBLE'
    return .5*(forward+float(F[int(b.endswith('y')),int(a.startswith('q'))]))


def prefixes(words,parameters,log_priors,law,audit):
    result=[0.]
    if audit:
        for k in range(1,len(words)+1):
            terms=[p+fsum(d['base'].word_log(w) for w in words[:k])+fsum(log(factor(a,b,d,law)) for a,b in zip(words[:k],words[1:k])) for p,d in zip(log_priors,parameters,strict=True)]
            result.append(profile.prior.logsum(terms))
    else:
        posterior=list(log_priors);cumulative=0.
        for j,w in enumerate(words):
            terms=[p+d['base'].word_log(w)+(log(factor(words[j-1],w,d,law)) if j else 0.) for p,d in zip(posterior,parameters,strict=True)]
            normalizer=profile.prior.logsum(terms);cumulative+=normalizer;result.append(cumulative)
            posterior=[x-normalizer for x in terms]
    return result


def categorical(options,ps,rng,audit):
    cdf=[];total=0.
    for p in ps:total+=float(p);cdf.append(total)
    assert abs(total-1)<1e-12;cdf[-1]=1.;u=rng.random()
    i=next(i for i,p in enumerate(cdf) if u<p) if audit else bisect_right(cdf,u)
    return options[i]


def draw_initial(b,flag,rng,audit):
    letters=[c for c in b.alphabet if int(c=='q')==flag];mass=fsum(float(b.initial[c]) for c in letters)
    word=categorical(letters,[float(b.initial[c])/mass for c in letters],rng,audit)
    for _ in range(128):
        h=(START,word) if len(word)==1 else tuple(word[-2:]);key=('E1500',)+h
        if key not in b.cdfs:
            row=b.row(h);b.cdfs[key]=tuple(row),tuple(float(x) for x in row.values())
        options,ps=b.cdfs[key];c=categorical(options,ps,rng,audit)
        if c==EOS:return word
        assert len(word)<128,'conditional initial word cap; preserve partial'
        word+=c
    raise AssertionError('conditional initial word cap')


def draw_next(previous,params,law,rng,audit):
    b=params['base']
    if law=='BASE':return b.draw(rng)
    reverse=law=='REVERSIBLE' and rng.random()>=.5
    if reverse:
        q=int(previous.startswith('q'));y=categorical((0,1),params['H'][:,q]/params['pq'][q],rng,audit)
        for _ in range(10000):
            word=b.draw(rng)
            if int(word.endswith('y'))==y:return word
        raise ArithmeticError('terminal-y rejection cap; preserve partial')
    y=int(previous.endswith('y'));q=categorical((0,1),params['H'][y]/params['py'][y],rng,audit)
    return draw_initial(b,q,rng,audit)


def draw_tail(seeds,params,law,audit):
    words=[]
    for seed in seeds:
        rng=Random(seed);words.append(draw_next(words[-1],params,law,rng,audit) if words else params['base'].draw(rng))
    return words


def selfcheck(audit):
    # Finite words include all four paired flags; row laws are checked exactly.
    vocabulary=('aa','qa','ay','qy');weights=[.25,.1,.25,.4];py=np.array([.35,.65]);pq=np.array([.5,.5])
    counts=np.array([[24,3],[4,30]]);H,F,certificate=fit(counts,py,pq,audit)
    HH,FF,_=fit(counts,py,pq,not audit);assert float(np.max(np.abs(F-FF)))<1e-12
    class Finite:
        def __init__(self,ps):self.ps=dict(zip(vocabulary,ps,strict=True))
        def word_log(self,w):return log(self.ps[w])
    params=dict(base=Finite(weights),H=H,F=F,py=py,pq=pq)
    matrices={law:[[weights[j]*factor(a,b,params,law) for j,b in enumerate(vocabulary)] for a in vocabulary] for law in LAWS}
    for T in matrices.values():
        assert max(abs(fsum(row)-1) for row in T)<1e-12
        assert max(abs(fsum(weights[i]*T[i][j] for i in range(4))-weights[j]) for j in range(4))<1e-12
    D,R=matrices['DIRECTED'],matrices['REVERSIBLE']
    for i,j in product(range(4),repeat=2):
        assert abs(weights[i]*R[i][j]-weights[j]*R[j][i])<1e-12
        assert abs(weights[i]*R[i][j]-.5*(weights[i]*D[i][j]+weights[j]*D[j][i]))<1e-12
        # Exact law of initial-q and terminal-y conditional generation branches.
        a,b=vocabulary[i],vocabulary[j];forward=H[int(a.endswith('y')),int(b.startswith('q'))]/py[int(a.endswith('y'))]*weights[j]/pq[int(b.startswith('q'))]
        reverse=H[int(b.endswith('y')),int(a.startswith('q'))]/pq[int(a.startswith('q'))]*weights[j]/py[int(b.endswith('y'))]
        assert abs(forward-D[i][j])<1e-12 and abs(.5*(forward+reverse)-R[i][j])<1e-12
    independent=fit(20*py[:,None]*pq,py,pq,audit)[1];assert float(np.max(np.abs(independent-1)))<1e-12
    # Different second profile for full-mixture/prefix and reversal-law checks.
    second=[.1,.2,.3,.4];py2=np.array([.3,.7]);pq2=np.array([.4,.6]);H2,F2,_=fit(counts,py2,pq2,audit)
    parameters=[params,dict(base=Finite(second),H=H2,F=F2,py=py2,pq=pq2)];priors=[log(.4),log(.6)]
    totals={law:[] for law in LAWS}
    for words in product(vocabulary,repeat=3):
        for law in LAWS:
            x=prefixes(words,parameters,priors,law,audit);y=prefixes(words,parameters,priors,law,not audit)
            assert max(abs(a-b) for a,b in zip(x,y,strict=True))<1e-12
            assert abs(x[1]-prefixes(words,parameters,priors,'BASE',audit)[1])<1e-12
            if law!='DIRECTED':assert abs(x[-1]-prefixes(words[::-1],parameters,priors,law,audit)[-1])<1e-12
            totals[law].append(exp(x[-1]))
    assert all(abs(fsum(xs)-1)<1e-12 for xs in totals.values())
    class Geometric:
        alphabet=('a','q','y')
        initial={'a':.5,'q':.3,'y':.2}
        def __init__(self,audit):self.audit=audit;self.cdfs={}
        def row(self,h):return {EOS:.3,'a':.35,'q':.21,'y':.14}
        def draw(self,rng):
            w=categorical(self.alphabet,self.initial.values(),rng,self.audit)
            for _ in range(128):
                c=categorical(tuple(self.row(())),self.row(()).values(),rng,self.audit)
                if c==EOS:return w
                w+=c
            raise AssertionError('owned geometric cap')
    b=Geometric(audit);end,start,cert=masses(b,audit)
    assert float(np.max(np.abs(end-[.8,.2])))<1e-12 and float(np.max(np.abs(start-[.7,.3])))<1e-12
    H,F,_=fit(counts,end,start,audit);peer_b=Geometric(not audit);p=dict(base=b,H=H,F=F,py=end,pq=start);peer=dict(p,base=peer_b)
    for seed in range(100):
        seeds=[Random(10*seed+j).getrandbits(64) for j in range(6)]
        for law in LAWS:assert draw_tail(seeds,p,law,audit)==draw_tail(seeds,peer,law,not audit)
    return dict(binary_absorption_analytic=True,independent_table_IPF_odds=True,normalized_word_rows=True,
        stationary_word_marginals=True,reversible_detailed_balance=True,symmetrized_word_pair_flow_equal=True,
        exact_conditional_generation_branches=True,independence_boundary=True,complete_tail_normalization=True,
        direct_sequential_mixture_prefixes=True,first_tail_word_zero_contrast=True,reversible_tail_density=True,
        independent_generation_replay=True)
