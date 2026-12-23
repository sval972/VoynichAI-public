"""Fixed nonlinear evaluation, preserving exact source/export and generated empty targets."""
from src.imaging.nonlinear_ctc import forward
from src.imaging.ctc_numpy import greedy_decode,loss_gradient,edit_distance
from src.imaging.ctc_prefix_beam import prefix_beam
from src.imaging.line_ctc_control import decode

def score_example(row,parameters,mode):
 logits,_,_=forward(row['features'],parameters)
 if mode=='greedy':pred=greedy_decode(logits);beam=None
 elif mode=='beam32':beam=prefix_beam(logits,32);pred=beam['labels']
 else:raise ValueError('frozen greedy/beam32mode required')
 target=row['target_labels'];reference_loss=loss_gradient(logits,target)[0];pred_log_probability=-loss_gradient(logits,pred)[0]
 if beam is not None and beam['stored_log_probability']>pred_log_probability+1e-8:raise ValueError('invalid stored posterior bound')
 return dict(index=row['index'],role=row['role'],mode=mode,target_codepoints=decode(target),predicted_codepoints=decode(pred),target_length=len(target),decoded_length=len(pred),edit_errors=edit_distance(target,pred),reference_CTC_loss=reference_loss,exact_selected_log_probability=pred_log_probability,beam=beam)

def aggregate(outputs):
 n=sum(z['target_length'] for z in outputs);e=sum(z['edit_errors'] for z in outputs)
 return dict(lines=len(outputs),target_codepoints=n,decoded_codepoints=sum(z['decoded_length'] for z in outputs),edit_errors=e,CER=e/n if n else None,exact_lines=sum(z['edit_errors']==0 for z in outputs),nonempty_outputs=sum(z['decoded_length']>0 for z in outputs),CTC_loss_per_target=sum(z['reference_CTC_loss'] for z in outputs)/n if n else None)
