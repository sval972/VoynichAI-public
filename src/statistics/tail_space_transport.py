"""Frozen protected projection and original count-inside-fold leaf ensemble."""
import math
from src.statistics.noninitial_transport import project as old_project,evaluate as old_evaluate,MODELS
from src.statistics.shared_count_transport import logmean
from src.statistics.hidden_spaces import bootstrap

def project(lines,scope,split,alphabet):
    old=old_project(lines,scope,split,alphabet);rows=[]
    for r in old:
        G=r['tail'].replace(' ','')
        if len(G)>4096 or len(G)!=r['observed_glyphs']:raise ValueError('Complete supported visible record, no clipping')
        rows.append({**{k:v for k,v in r.items() if k!='tail'},'G_tail':G})
    return rows

def evaluate_group(rows,folds):
    result=old_evaluate(rows,folds);count=logmean([r['common_count_log_probability'] for r in result['folds']]);conditional={m:lp-count for m,lp in result['full_observed_record_log_probabilities'].items()};gain=(conditional[MODELS[0]]-conditional[MODELS[1]])/math.log(2)
    if abs(gain-result['gain_bits'])>1e-9:raise ArithmeticError('Common count marginal cancels only after fold mixture')
    logweights=[r['common_count_log_probability']-math.log(5)-count for r in result['folds']];assert abs(math.fsum(math.exp(x) for x in logweights)-1)<1e-11
    return dict(**result,ensemble_count_log_probability=count,conditional_visible_record_log_probabilities=conditional,conditional_gain_bits=gain,count_conditioned_fold_log_prior=logweights)

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_TAIL_SPACE_TRANSPORT_SUPPORTED'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_TAIL_SPACE_TRANSPORT_SUPPORTED'
    return 'TAIL_SPACE_TRANSPORT_UNRESOLVED'
