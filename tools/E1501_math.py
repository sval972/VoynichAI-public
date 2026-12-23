"""Nonstationary initial word law for matched directed/reversible transitions."""
from itertools import product
from math import exp,fsum,log
from random import Random
import numpy as np
from tools import E1500_math as previous
START,EOS=previous.START,previous.EOS
LAWS=('STATIONARY','START_REV','START_DIR')
fit=previous.fit


def masses(b,audit,budget=lambda:None):
    letters=b.alphabet;n=len(letters);initial=np.array([[float(b.initial[c]) if int(c=='q')==q else 0. for c in letters] for q in (0,1)])
    first=[b.row((START,c)) for c in letters]
    end=np.array([[fsum(initial[q,i]*float(first[i][EOS]) for i,c in enumerate(letters) if int(c=='y')==y) for y in (0,1)] for q in (0,1)])
    alive=initial[:,:,None]*np.array([[float(r[c]) for c in letters] for r in first])[None,:,:]
    rows=[[b.row((a,c)) for c in letters] for a in letters]
    stop=np.array([[float(r[EOS]) for r in rr] for rr in rows]);T=np.array([[[float(r[c]) for c in letters] for r in rr] for rr in rows])
    for length in range(2,2049):
        budget()
        if audit:
            end+=np.array([[fsum(alive[q,a,j]*stop[a,j] for a in range(n) for j,c in enumerate(letters) if int(c=='y')==y) for y in (0,1)] for q in (0,1)])
            alive=np.array([[[fsum(alive[q,a,j]*T[a,j,k] for a in range(n)) for k in range(n)] for j in range(n)] for q in (0,1)])
        else:
            stopped=np.sum(alive*stop[None,:,:],axis=1)
            end+=np.array([[stopped[q,[int(c=='y')==y for c in letters]].sum() for y in (0,1)] for q in (0,1)])
            alive=np.einsum('qab,abc->qbc',alive,T)
        residual=float(alive.sum())
        if residual<=1e-16 and residual/float(end.min())<1e-10:break
    else:raise ArithmeticError('joint binary endpoint tail cap')
    error=abs(float(end.sum())+residual-1);assert error<1e-12 and float(end.min())>0
    end/=end.sum();pq=initial.sum(axis=1);py=end.sum(axis=0)
    row_error=float(np.max(np.abs(end.sum(axis=1)/pq-1)));assert row_error<=1e-12
    return py,pq,dict(length=length,residual=residual,normalization_error=error,joint_relative_tail_bound=residual/float(end.min()),
        initial_q_relative_error=row_error,ending=py.tolist(),initial=pq.tolist(),joint=end.tolist())


def initial_parameters(counts,mass_certificate):
    M=np.array(mass_certificate['joint']);counts=np.array(counts,dtype=int);n=int(counts.sum());G=(counts+16*M)/(n+16)
    weights=G/M
    assert float(M.min())>0 and float(G.min())>0 and abs(float(G.sum())-1)<1e-12
    return dict(M=M,G=G,start_weights=weights),dict(input_counts=counts.tolist(),starts=n,G=G.tolist(),weights=weights.tolist())


def start_factor(w,params,law):return 1. if law=='STATIONARY' else float(params['start_weights'][int(w.startswith('q')),int(w.endswith('y'))])


def transition_factor(a,b,params,law):return previous.factor(a,b,params,'DIRECTED' if law=='START_DIR' else 'REVERSIBLE')


def prefixes(words,parameters,log_priors,law,audit):
    result=[0.]
    if audit:
        for k in range(1,len(words)+1):
            terms=[p+log(start_factor(words[0],d,law))+fsum(d['base'].word_log(w) for w in words[:k])+
                fsum(log(transition_factor(a,b,d,law)) for a,b in zip(words[:k],words[1:k])) for p,d in zip(log_priors,parameters,strict=True)]
            result.append(previous.profile.prior.logsum(terms))
    else:
        posterior=list(log_priors);cumulative=0.
        for j,w in enumerate(words):
            terms=[p+d['base'].word_log(w)+log(transition_factor(words[j-1],w,d,law) if j else start_factor(w,d,law)) for p,d in zip(posterior,parameters,strict=True)]
            normalizer=previous.profile.prior.logsum(terms);cumulative+=normalizer;result.append(cumulative)
            posterior=[x-normalizer for x in terms]
    return result


def draw_start(params,rng,audit):
    b=params['base'];pairs=list(product((0,1),repeat=2));q,y=previous.categorical(pairs,params['G'].flatten(),rng,audit)
    for _ in range(10000):
        word=previous.draw_initial(b,q,rng,audit)
        if int(word.endswith('y'))==y:return word
    raise ArithmeticError('joint initial flag rejection cap; preserve partial')


def draw_tail(seeds,params,law,audit):
    words=[]
    for seed in seeds:
        rng=Random(seed)
        if not words:word=params['base'].draw(rng) if law=='STATIONARY' else draw_start(params,rng,audit)
        else:word=previous.draw_next(words[-1],params,'DIRECTED' if law=='START_DIR' else 'REVERSIBLE',rng,audit)
        words.append(word)
    return words


def selfcheck(audit):
    checks=previous.selfcheck(audit)
    from tools.E1499_math import parts
    vocabulary=('aa','qa','ay','qy');weights=[.25,.1,.25,.4];M=[[.25,.25],[.1,.4]];py=np.array([.35,.65]);pq=np.array([.5,.5])
    H,F,_=fit([[24,3],[4,30]],py,pq,audit);start,certificate=initial_parameters([[40,0],[0,0]],dict(joint=M))
    class Finite:
        def __init__(self,ps):self.ps=ps
        def word_log(self,w):return log(self.ps[vocabulary.index(w)])
    p=dict(base=Finite(weights),H=H,F=F,py=py,pq=pq,**start)
    M2=[[.1,.3],[.2,.4]];py2=np.array([.3,.7]);pq2=np.array([.4,.6]);H2,F2,_=fit([[24,3],[4,30]],py2,pq2,audit)
    start2,_=initial_parameters([[40,0],[0,0]],dict(joint=M2))
    p2=dict(base=Finite([.1,.2,.3,.4]),H=H2,F=F2,py=py2,pq=pq2,**start2)
    assert abs(fsum(weights[i]*start_factor(w,p,'START_REV') for i,w in enumerate(vocabulary))-1)<1e-12
    assert all(start_factor(w,p,'START_REV')==start_factor(w,p,'START_DIR') for w in vocabulary)
    # An empty start cohort is the exact S=B boundary in this estimator.
    boundary,_=initial_parameters([[0,0],[0,0]],dict(joint=M));assert float(np.max(np.abs(boundary['start_weights']-1)))<1e-12
    totals={law:[] for law in LAWS};currents={law:[] for law in LAWS};initials={law:{w:[] for w in vocabulary} for law in LAWS}
    for words in product(vocabulary,repeat=3):
        for law in LAWS:
            x=prefixes(words,[p,p2],[log(.4),log(.6)],law,audit);y=prefixes(words,[p,p2],[log(.4),log(.6)],law,not audit)
            assert max(abs(a-b) for a,b in zip(x,y,strict=True))<1e-12
            density=exp(x[-1]);totals[law].append(density);initials[law][words[0]].append(density)
            currents[law].append(density*parts([vocabulary.index(w) for w in words])[2])
        assert abs(prefixes(words,[p],[0.],'START_DIR',audit)[1]-prefixes(words,[p],[0.],'START_REV',audit)[1])<1e-12
    assert all(abs(fsum(xs)-1)<1e-12 for xs in totals.values())
    assert abs(fsum(currents['STATIONARY']))<1e-12 and fsum(currents['START_REV'])>0
    for w in vocabulary:assert abs(fsum(initials['START_REV'][w])-fsum(initials['START_DIR'][w]))<1e-12
    class Geometric:
        alphabet=('a','q','y');initial={'a':.5,'q':.3,'y':.2}
        def __init__(self,audit):self.audit=audit;self.cdfs={}
        def row(self,h):return {EOS:.3,'a':.35,'q':.21,'y':.14}
        def draw(self,rng):
            w=previous.categorical(self.alphabet,self.initial.values(),rng,self.audit)
            for _ in range(128):
                row=self.row(());c=previous.categorical(tuple(row),row.values(),rng,self.audit)
                if c==EOS:return w
                w+=c
            raise AssertionError('owned geometric cap')
    b=Geometric(audit);y,q,cert=masses(b,audit);assert float(np.max(np.abs(np.array(cert['joint'])-[[.542,.158],[.258,.042]])))<1e-12
    H,F,_=fit([[24,3],[4,30]],y,q,audit);start,_=initial_parameters([[10,2],[3,4]],cert)
    pp=dict(base=b,H=H,F=F,py=y,pq=q,**start);peer=dict(pp,base=Geometric(not audit))
    for seed in range(100):
        seeds=[Random(seed*10+j).getrandbits(64) for j in range(6)]
        for law in LAWS:assert draw_tail(seeds,pp,law,audit)==draw_tail(seeds,peer,law,not audit)
    # Exact rejection-branch probability is G_s * [B(w)/M_s].
    for i,w in enumerate(vocabulary):
        q,y=int(w.startswith('q')),int(w.endswith('y'))
        branch=start_factor(w,p,'START_REV')*weights[i]
        assert abs(branch-p['G'][q,y]*weights[i]/p['M'][q,y])<1e-12
    return checks|dict(initial_word_law_normalized=True,common_nonstationary_start=True,joint_absorption_analytic=True,
        initial_q_conserved=True,nonstationary_R_positive_current=True,stationary_R_zero_current=True,
        nonstationary_complete_prefixes=True,common_initial_score=True,joint_conditional_generation=True,baseline_start_boundary=True)
