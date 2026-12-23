"""Whole-leaf-marginal-matched calibration control within excluded cohorts."""
import math
from fractions import Fraction as F
import numpy as np
from src.statistics.continuous_line import logsum

def fold_score(groups,prior):
    p=F(prior)
    if not groups or not 0<p<1 or any(type(g['observed_words'])is not int or g['observed_words']<1 for g in groups):raise ValueError('Nonempty conditional cohort/positive words/prior')
    la,lb=math.log(float(p)),math.log(float(1-p));leafs=[logsum([la+g['class_log_sums']['A'],lb+g['class_log_sums']['B']]) for g in groups];common=math.fsum(g['common_count_log_probability'] for g in groups);group=common+math.fsum(leafs);cohort=common+logsum([la+math.fsum(g['class_log_sums']['A'] for g in groups),lb+math.fsum(g['class_log_sums']['B'] for g in groups)]);gain=(group-cohort)/math.log(2)
    if len(groups)==1 and abs(gain)>1e-10:raise ArithmeticError('Whole-leaf marginal mismatch')
    return dict(groups=len(groups),observed_words=sum(g['observed_words'] for g in groups),common_count_log_probability=common,group_log_probability=group,cohort_log_probability=cohort,gain_bits=gain)

def score(groups,priors):
    if not groups or any(type(g['fold'])is not int or g['fold']not in range(5) for g in groups):raise ValueError('Every original group stays in one of five excluded folds')
    fs={str(f):fold_score([g for g in groups if g['fold']==f],priors[str(f)]) for f in range(5)};words=sum(x['observed_words'] for x in fs.values());bits=math.fsum(x['gain_bits'] for x in fs.values());return dict(folds=fs,observed_words=words,gain_bits=bits,pooled_bits_per_word=bits/words,negative_folds=sum(x['gain_bits']<0 for x in fs.values()))

def bootstrap(groups,priors,seed):
    by={str(f):sorted([g for g in groups if g['fold']==f],key=lambda g:g['group']) for f in range(5)};rng=np.random.Generator(np.random.PCG64(seed));indices={f:rng.integers(0,len(gs),size=(2000,len(gs))).tolist() for f,gs in by.items()};draws=[]
    for draw in range(2000):
        sample=[by[f][i] for f in by for i in indices[f][draw]];draws.append(score(sample,priors)['pooled_bits_per_word'])
    return dict(indices=indices,draws=draws,range=dict(low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975))))

def decision(configs):
    if len(configs)!=2:raise ValueError('Both original witness views required')
    if all(c['point']['pooled_bits_per_word']>.01 and c['range']['low']>0 for c in configs):return 'LEAF_SPECIFIC_SHAPE_INFORMATION_BEYOND_COHORT'
    if all(c['point']['pooled_bits_per_word']<.01 and c['range']['high']<.01 for c in configs):return 'COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN'
    return 'UNRESOLVED_LEAF_VS_COHORT_SHAPE'
