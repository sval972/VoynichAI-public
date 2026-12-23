"""Frozen profile lifetime comparison with fresh common Gamma-Poisson counts."""
import math
from fractions import Fraction as F
from src.statistics.shared_word_extent import nb_log
from src.statistics.persistent_profiles import mixtures
from src.statistics.cross_line_collision import cohort as collision, comparison as compare_c
from src.statistics.free_positional_adequacy import position, cohort as onset, compare as compare_d

MODELS=('GROUP_STYLE','IID_STYLE')

def counts(rng,groups,mu):
    out={}
    for group,identities in groups.items():
        before=rng.bit_generator.state
        lam=float(rng.gamma(2.,float(F(mu))/2))
        ks=[3+int(rng.poisson(lam)) for _ in identities]
        out[group]=dict(lambda_draw=lam,K=ks,rng_before=before,rng_after=rng.bit_generator.state)
    return out

def count_log(ks,mu):
    beta=2/F(mu);past=0;terms=[]
    for i,k in enumerate(ks):
        if not isinstance(k,int) or k<3:raise ValueError('Generated positive word budgets')
        terms.append(nb_log(k-3,2+past,beta+i));past+=k-3
    return math.fsum(terms)

def densities(records,prior,mu,model):
    if model not in MODELS:raise ValueError('Frozen lifetime')
    prior=F(prior);selected=[r['class'] for r in records]
    if model=='GROUP_STYLE' and len(set(selected))!=1:raise ValueError('One group class')
    clslog=lambda c:math.log(float(prior if c=='A' else 1-prior))
    class_log=clslog(selected[0]) if model=='GROUP_STYLE' else math.fsum(map(clslog,selected))
    count=count_log([r['sample']['k'] for r in records],mu)
    style=mixtures([r['component_log_probabilities'] for r in records],prior)[model]
    path=count+class_log+math.fsum(r['component_log_probabilities'][r['class']] for r in records)
    marginal=count+style
    if path>marginal+1e-8:raise ArithmeticError('Latent path exceeds integrated density')
    return dict(count_log_probability=count,integrated_style_log_probability=style,full_group_log_probability=marginal,selected_classpath_log_probability=path)

def statistics(groups):
    return dict(C=collision(groups),D=onset({g:[position(x) for x in xs] for g,xs in groups.items()}))

def compare(actual,cohorts):
    return dict(C=compare_c(actual['C'],[x['C'] for x in cohorts]),D=compare_d(actual['D'],[x['D'] for x in cohorts]))

def decision(configs):
    if len(configs)!=2:raise ValueError('Two separate views')
    def entry(c,m,key):
        x=c[m][key];return x['reference']['C'] if key=='C' else x['D']
    joint=all(e['low']<=e['observed']<=e['high'] and abs(e['observed']-e['median'])<=margin for c in configs for key,margin in (('C',.001),('D',.10)) for e in [entry(c,'GROUP_STYLE',key)])
    contrast=all(c['GROUP_STYLE']['C']['flag']=='NOT_FLAGGED_BY_THIS_CHECK' and c['IID_STYLE']['C']['flag']=='UNDER' and entry(c,'GROUP_STYLE','C')['median']>entry(c,'IID_STYLE','C')['median'] for c in configs)
    return dict(outcome='GROUP_JOINT_CALIBRATION_CRITERION_'+('MET' if joint else 'NOT_MET'),recurrence_contrast='RECURRENCE_PROFILE_CONTRAST_'+('SUPPORTED' if contrast else 'NOT_MET'))
