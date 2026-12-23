"""One fixed monotone Gamma/class dependence; original marginals preserved."""
import math
from fractions import Fraction as F
import numpy as np
from src.statistics.productive_q_words import EOS
from src.statistics.continuous_line import logsum

def complement(lp):
    if lp>=0:raise ArithmeticError('Strict nondegenerate tail')
    return math.log(-math.expm1(lp)) if lp>-.6931471805599453 else math.log1p(-math.exp(lp))

def gamma_logs(a,y):
    if type(a)!=int or not 1<=a<=65536 or not 0<y<math.inf:raise ValueError('Frozen Gamma numerical support')
    if y<a+1:
        term=1.;total=1.
        for j in range(1,10001):
            term*=y/(a+j);total+=term
            if term<=1e-15*total:break
        else:raise ArithmeticError('Lower Gamma series cap')
        lp=a*math.log(y)-y-math.lgamma(a+1)+math.log(total);lq=complement(lp)
    else:
        terms=[0.];v=0.
        for j in range(1,a):v+=math.log(y)-math.log(j);terms.append(v)
        lq=-y+logsum(terms);lp=complement(lq)
    if abs(logsum([lp,lq]))>1e-12:raise ArithmeticError('Gamma log-tail normalization')
    return lp,lq

def quantile(q):
    q=F(q)
    if not 0<q<1:raise ValueError('Nondegenerate frozen prior')
    lo=0.;hi=64.
    for _ in range(100):
        mid=(lo+hi)/2
        cdf=-math.expm1(-mid)-mid*math.exp(-mid)
        if cdf<float(q):lo=mid
        else:hi=mid
    z=(lo+hi)/2;error=abs((-math.expm1(-z)-z*math.exp(-z))-float(q))
    if error>1e-13:raise ArithmeticError('Quantile prior conservation')
    return z

def orientation(profiles):
    means={};sufficient={}
    for cls,snapshot in profiles.items():
        space=sum(r['counts'].get(' ',0) for r in snapshot['c2']);eos=sum(r['counts'].get(EOS,0) for r in snapshot['c2'])
        if eos<=0:raise ValueError('Fitting profile line support')
        means[cls]=1+F(space,eos);sufficient[cls]=dict(spaces=space,EOS=eos,mean_K=str(means[cls]))
    low='A' if means['A']<=means['B'] else 'B'
    return dict(low=low,high='B' if low=='A' else 'A',sufficient=sufficient)

def evaluate(ks,ells,prior,mu,orientation_record):
    prior=F(prior);beta=2/F(mu);low=orientation_record['low'];high=orientation_record['high'];qlow=prior if low=='A' else 1-prior;z=quantile(qlow);threshold=z/float(beta);a=2+sum(k-3 for k in ks);b=beta+len(ks)
    if not ks or len(ks)!=len(ells) or any(type(k)!=int or k<3 for k in ks):raise ValueError('Original complete counts/line scores')
    lp,lq=gamma_logs(a,float(b)*threshold);weights={low:lp,high:lq};fixed={'A':math.log(float(prior)),'B':math.log(float(1-prior))};sums={c:math.fsum(x[c] for x in ells) for c in ('A','B')};old=logsum([fixed[c]+sums[c] for c in ('A','B')]);new=logsum([weights[c]+sums[c] for c in ('A','B')]);gain=(new-old)/math.log(2)
    return dict(low_class=low,high_class=high,prior_low=str(qlow),unit_threshold=z,lambda_threshold=threshold,posterior_shape=a,posterior_rate=str(b),posterior_log_weights=weights,component_sums=sums,INDEPENDENT_conditional_log_probability=old,MONOTONE_conditional_log_probability=new,gain_bits=gain)

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups)));vs=np.array([g['gain_bits'] for g in groups]);draws=vs[ix].mean(axis=1)
    return dict(indices=ix.tolist(),draws=draws.tolist(),summary=dict(mean=float(vs.mean()),low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975)),negative_groups=int(np.sum(vs<0)),equal_group_bits_per_glyph=math.fsum(g['gain_bits']/g['glyphs'] for g in groups)/len(groups),pooled_bits_per_glyph=math.fsum(vs.tolist())/sum(g['glyphs'] for g in groups)))

def decision(summaries):
    if len(summaries)!=2:raise ValueError('Both witnesses')
    return 'MONOTONE_COUNT_STYLE_CRITERION_'+('MET' if all(s['mean']>.10 and s['low']>0 for s in summaries) else 'NOT_MET')
