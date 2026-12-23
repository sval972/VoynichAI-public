"""Infinite alphabet-only word language, certified absorption and conditioning."""
from math import exp,fsum,log
import numpy as np
from tools import E1495_grammar as finite


class Conditional:
    def __init__(self,baseline,allowed,audit,budget=lambda:None):
        self.baseline,self.allowed=baseline,tuple(sorted(allowed));self.cdfs={};self.row_error=0.
        alphabet=self.allowed;n=len(alphabet);index={c:i for i,c in enumerate(alphabet)}
        contexts=[(a,b) for a in alphabet for b in alphabet];M=np.eye(n*n);target=np.empty(n*n)
        rows=[baseline.row(h) for h in contexts];minimum_exit=1.
        for j,((a,b),row) in enumerate(zip(contexts,rows,strict=True)):
            budget();target[j]=float(row[finite.EOS]);weights=[float(row[c]) for c in alphabet]
            minimum_exit=min(minimum_exit,1-fsum(weights))
            for c,p in zip(alphabet,weights,strict=True):M[j,index[b]*n+index[c]]-=p
        assert minimum_exit>0
        H=np.linalg.lstsq(M,target,rcond=None)[0] if audit else np.linalg.solve(M,target)
        residual=float(np.max(np.abs(M@H-target)))
        duration=np.linalg.lstsq(M,np.ones(n*n),rcond=None)[0] if audit else np.linalg.solve(M,np.ones(n*n))
        assert float(duration.min())>0
        size=n*n;eps=np.finfo(float).eps;gamma=(size+3)*eps/(1-(size+3)*eps)
        norm=float(np.max(np.sum(np.abs(M),axis=1)))
        duration_residual=float(np.max(np.abs(M@duration-1)))+gamma*(norm*float(np.max(np.abs(duration)))+1)
        assert duration_residual<1
        inverse_bound=min(1/minimum_exit,float(duration.max())/(1-duration_residual))
        residual_allowance=gamma*(norm*float(np.max(np.abs(H)))+float(np.max(np.abs(target))))
        bound=(residual+residual_allowance)*inverse_bound
        assert 0<float(H.min()) and float(H.max())<=1
        assert bound<1e-10 and bound/float(H.min())<1e-10
        self.H={h:float(x) for h,x in zip(contexts,H,strict=True)}
        for a in alphabet:
            row=baseline.row((finite.START,a))
            self.H[finite.START,a]=float(row[finite.EOS])+fsum(float(row[c])*self.H[a,c] for c in alphabet)
        self.Z=fsum(float(baseline.initial[a])*self.H[finite.START,a] for a in alphabet)
        assert 0<self.Z<1
        min_stop=min(float(baseline.row(h)[finite.EOS])/value for h,value in self.H.items());assert min_stop>0
        self.certificate=dict(Z=self.Z,minimum_exit=minimum_exit,residual=residual,residual_roundoff_allowance=residual_allowance,
            inverse_norm_bound=inverse_bound,expected_duration_supersolution_residual=duration_residual,absolute_solution_error_bound=bound,
            relative_solution_error_bound=bound/float(H.min()),minimum_conditional_stop=min_stop,
            H=[dict(context=list(h),value=x) for h,x in sorted(self.H.items())],alphabet=list(alphabet),epsilon_mass=0.)

    def probabilities(self,h):
        row=self.baseline.initial if not h else self.baseline.row(h)
        choices=[];weights=[]
        if h:choices.append(finite.EOS);weights.append(float(row[finite.EOS]))
        for c in self.allowed:
            following=(finite.START,c) if not h else (h[-1],c)
            choices.append(c);weights.append(float(row[c])*self.H[following])
        denominator=self.Z if not h else self.H[h];ps=[w/denominator for w in weights]
        error=abs(fsum(ps)-1);self.row_error=max(self.row_error,error);assert error<1e-10
        return choices,ps

    def draw(self,rng):
        word='';h=()
        for _ in range(129):
            if h not in self.cdfs:
                options,ps=self.probabilities(h);cdf=[];total=0.
                for p in ps:total+=p;cdf.append(total)
                assert abs(total-1)<1e-10;cdf[-1]=1.;self.cdfs[h]=options,cdf
            options,cdf=self.cdfs[h];u=rng.random();c=options[next(i for i,p in enumerate(cdf) if u<p)]
            if c==finite.EOS:return word
            assert len(word)<128,'Alphabet-conditioned word cap; preserve partial, no replacement'
            word+=c;h=(finite.START,c) if not h else (h[-1],c)
        raise AssertionError('Alphabet-conditioned word cap')


class Component:
    def __init__(self,baseline,allowed,counts,audit,budget=lambda:None):
        self.baseline,self.alphabet,self.allowed=baseline,baseline.alphabet,frozenset(allowed)
        self.conditional=Conditional(baseline,allowed,audit,budget);z=self.conditional.Z
        n=sum(counts.values());u=sum(c for w,c in counts.items() if not set(w)<=self.allowed)
        self.escape=min(1.,(u+1-z)/((n+1)*(1-z)))
        self.certificate=self.conditional.certificate|dict(tokens=n,rejected=u,escape=self.escape,conditional_row_error=0.)
    def word_log(self,w):
        factor=self.escape+(1-self.escape)/self.conditional.Z if set(w)<=self.allowed else self.escape
        return self.baseline.word_log(w)+log(factor)
    def draw(self,rng):
        if rng.random()<self.escape:return self.baseline.draw(rng)
        word=self.conditional.draw(rng);self.certificate['conditional_row_error']=self.conditional.row_error;return word


def selfcheck(audit):
    p=finite.prior;counts=p.Counter(a=5,aa=3,ab=2,bb=4,x=1)
    baseline=p.prior.ProfileLaw(counts,counts,('a','b','x'),audit)
    c=Conditional(baseline,('a',),audit);row=baseline.row(('a','a'));first=baseline.row((finite.START,'a'))
    h=float(row[finite.EOS])/(1-float(row['a']))
    exact=float(baseline.initial['a'])*(float(first[finite.EOS])+float(first['a'])*h)
    assert abs(exact-c.Z)<1e-12
    for length in range(1,8):
        word='a'*length;prob=1.;context=()
        for letter in word:
            options,ps=c.probabilities(context);prob*=ps[options.index(letter)];context=(finite.START,letter) if not context else (context[-1],letter)
        options,ps=c.probabilities(context);prob*=ps[options.index(finite.EOS)]
        assert abs(prob-exp(baseline.word_log(word))/exact)<1e-12
    both=Conditional(baseline,('a','b'),audit);peer=Conditional(baseline,('a','b'),not audit)
    assert max(abs(both.H[h]-peer.H[h]) for h in both.H)<1e-12
    for seed in range(100):
        x=both.draw(p.Random(seed));assert x and set(x)<=set('ab') and x==peer.draw(p.Random(seed))
    component=Component(baseline,('a','b'),counts,audit)
    assert component.certificate['rejected']==1 and 0<component.escape<=1
    boundary=Component(baseline,('a','b'),p.Counter(x=10),audit);assert boundary.escape==1
    large_counts=p.Counter({'ab'*20+'s':4000,'abc'*10+'q':3000,'pqrs':2000,'x':1})
    large=p.prior.ProfileLaw(large_counts,large_counts,tuple('abcdefghijklmnopqrstuvwxy'),audit)
    stress=Conditional(large,tuple('abcdefghijklmnopqrs'),audit)
    assert stress.certificate['relative_solution_error_bound']<1e-10
    return dict(analytic_infinite_absorption=True,independent_LU_SVD=True,residual_inverse_bound=True,
        full_size_rare_stop_supersolution_bound=True,
        transformed_word_factors=True,positive_stopping=True,independent_conditional_sampling=True,
        escape_membership_and_boundary=True)
