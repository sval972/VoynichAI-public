"""Independent Decimal Poisson-prefix Gamma tails and whole-group evaluation."""
import math
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from src.statistics.productive_q_words import EOS

def tails(a,y):
    if type(a)!=int or not 1<=a<=65536 or not 0<y<math.inf:raise ValueError('Frozen numerical support')
    precision=max(80,math.ceil(max(0,y+math.lgamma(a+1)-a*math.log(y))/math.log(10))+80)
    if precision>5000:raise ArithmeticError('Frozen Decimal precision cap')
    with localcontext() as ctx:
        ctx.prec=precision;v=D.from_float(y);term=D(1);total=term
        for j in range(1,a):term=term*v/j;total+=term
        q=(-v).exp()*total;p=1-q
        if not 0<p<1 or not 0<q<1:
            # The dominant Decimal probability may round to one, but its log
            # is then below the precision resolution; retain the small tail.
            if p==1 and 0<q<1:return 0.,float(q.ln())
            if q==1 and 0<p<1:return float(p.ln()),0.
            raise ArithmeticError('Nonpositive Decimal tail')
        return float(p.ln()),float(q.ln())

def orient(models):
    sufficient={}
    for cls,model in models.items():
        ws=0;ns=0
        for row in model['c2']:
            for u,n in row['counts'].items():
                if u==' ':ws+=n
                if u==EOS:ns+=n
        assert ns>0;sufficient[cls]=dict(spaces=ws,EOS=ns,mean_K=str(F(ns+ws,ns)))
    low=min(('A','B'),key=lambda c:(F(sufficient[c]['mean_K']),c));return dict(low=low,high='B' if low=='A' else 'A',sufficient=sufficient)

def add(xs):
    m=max(xs);return m+math.log(math.fsum(math.exp(x-m) for x in xs))

def evaluate(ks,ells,prior,mu,orientation,threshold):
    prior=F(prior);low=orientation['low'];high=orientation['high'];q=prior if low=='A' else 1-prior;ql,_=tails(2,threshold);assert abs(math.exp(ql)-float(q))<=1e-13;beta=2/F(mu);t=threshold/float(beta);a=2+sum(k-3 for k in ks);rate=beta+len(ks);pl,ph=tails(a,float(rate)*t);weights={low:pl,high:ph};sums={c:math.fsum(x[c] for x in ells) for c in ('A','B')};old=add([math.log(float(prior))+sums['A'],math.log(float(1-prior))+sums['B']]);new=add([weights[c]+sums[c] for c in ('A','B')]);return dict(low_class=low,high_class=high,prior_low=str(q),unit_threshold=threshold,lambda_threshold=t,posterior_shape=a,posterior_rate=str(rate),posterior_log_weights=weights,component_sums=sums,INDEPENDENT_conditional_log_probability=old,MONOTONE_conditional_log_probability=new,gain_bits=(new-old)/math.log(2))

def count_log(ks,mu):
    beta=2/F(mu);s=sum(k-3 for k in ks);return math.lgamma(2+s)-math.lgamma(2)+2*math.log(float(beta))-(2+s)*math.log(float(beta+len(ks)))-math.fsum(math.lgamma(k-2) for k in ks)
