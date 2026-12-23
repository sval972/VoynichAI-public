"""Checkpointable continuation of the already qualified sparse-rule EM updates."""
from copy import deepcopy
from math import isfinite
from src.statistics.sparse_spelling_rule_channel import fit_rule_choices

def continue_sparse_fit(decoder,observations,iterations=60,prefix_trace=(),checkpoint=None):
    if not isinstance(iterations,int) or isinstance(iterations,bool) or iterations<1:raise ValueError('positive integer total EM budget required')
    trace=deepcopy(list(prefix_trace));R=len(decoder.channel.rules)
    if trace:
        if [r['iteration'] for r in trace]!=list(range(len(trace))) or len(trace)-1>iterations:raise ValueError('consecutive prefix within total budget required')
        if trace[0]['theta']!=[0.]*R:raise ValueError('declared zero initialization required')
        for row in trace:
            if len(row['theta'])!=R or any(not isfinite(t) or abs(t)>40 for t in row['theta']):raise ValueError('valid prefix parameter dimensions and bounds required')
        theta=trace[-1]['theta'];current=decoder.expectation(observations,theta)
        if current['log_likelihood']!=trace[-1]['log_likelihood'] or current['penalized_objective']!=trace[-1]['penalized_objective']:raise ValueError('checkpoint endpoint does not reproduce exactly for these inputs')
    else:
        theta=[0.]*R;current=decoder.expectation(observations,theta);trace=[dict(iteration=0,theta=theta,log_likelihood=current['log_likelihood'],penalized_objective=current['penalized_objective'])]
    def publish():
        if checkpoint is not None:checkpoint(dict(theta=theta,trace=trace,iterations_completed=trace[-1]['iteration'],ridge=1.,fixed_background=decoder.channel.background))
    publish();delta=trace[-1].get('max_theta_change',0.)
    for it in range(trace[-1]['iteration']+1,iterations+1):
        fitted=fit_rule_choices(current['context_counts'],current['chosen_rules'],decoder.channel.base);new=fitted['theta'];following=decoder.expectation(observations,new);delta=max([0.]+[abs(a-b) for a,b in zip(theta,new)])
        trace.append(dict(iteration=it,theta=new,log_likelihood=following['log_likelihood'],penalized_objective=following['penalized_objective'],max_theta_change=delta,M_step_gradient=fitted['max_abs_gradient'],M_step_iterations=len(fitted['trace'])-1));theta=new;current=following;publish()
    return dict(theta=theta,trace=trace,final_statistics=current,iterations=iterations,ridge=1.,fixed_background=decoder.channel.background,parameter_change_at_end=delta)
