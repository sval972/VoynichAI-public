"""Frozen decoder diagnostics; source targets score outputs and never guide search."""
from src.imaging.ctc_numpy import greedy_decode,loss_gradient,edit_distance
from src.imaging.ctc_prefix_beam import prefix_beam

def audit_logits(logits,target,beam_size):
 greedy=greedy_decode(logits);result=prefix_beam(logits,beam_size);selected=result['labels'];exact=-loss_gradient(logits,selected)[0];greedy_exact=-loss_gradient(logits,greedy)[0];target_exact=-loss_gradient(logits,target)[0]
 if result['stored_log_probability']>exact+1e-8:raise ValueError('stored pruned probability exceeds exact sequence probability')
 return dict(result=result,greedy_labels=greedy,exact_selected_log_probability=exact,exact_greedy_log_probability=greedy_exact,exact_target_log_probability=target_exact,selected_minus_greedy_log_probability=exact-greedy_exact,edit_errors=edit_distance(target,selected),greedy_edit_errors=edit_distance(target,greedy),target_length=len(target),decoded_length=len(selected))
