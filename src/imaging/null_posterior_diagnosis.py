"""Frozen-score null diagnostics; scores are not calibrated reading confidence."""
import numpy as np
from src.imaging.ctc_numpy import greedy_decode,loss_gradient
from src.imaging.ctc_prefix_beam import prefix_beam

def bounded(logits):
 a=np.asarray(logits,dtype=np.float64)
 if a.ndim!=2 or not 1<=len(a)<=512 or not 1<=a.shape[1]<=30 or not np.isfinite(a).all() or np.max(np.abs(a))>10000:raise ValueError('bounded finite T1..512,C1..30 scores required')
 return a

def repeat_scores(logits,repetitions):
 a=bounded(logits)
 if not isinstance(repetitions,(int,np.integer)) or repetitions not in (1,2,4,8) or repetitions*len(a)>512:raise ValueError('frozen repetition/length cap')
 return np.tile(a,(int(repetitions),1))

def null_score(logits,mode):
 a=bounded(logits);top=a.max(axis=1,keepdims=True);lp=a-top-np.log(np.exp(a-top).sum(axis=1,keepdims=True));empty=float(lp[:,0].sum());path=a.argmax(axis=1);greedy=greedy_decode(a);N=int((path!=0).sum());R=int(((path[1:]==path[:-1])&(path[1:]!=0)).sum());assert len(greedy)==N-R
 if mode=='greedy':pred=greedy;beam=None
 elif mode=='beam32':beam=prefix_beam(a,32);pred=beam['labels']
 else:raise ValueError('greedy/beam32 mode required')
 selected=-loss_gradient(a,pred)[0]
 if beam is not None and beam['stored_log_probability']>selected+1e-8:raise ValueError('pruned mass exceeds exact sequence probability')
 return dict(T=len(a),C=a.shape[1],mode=mode,predicted_labels=pred,decoded_length=len(pred),greedy_labels=greedy,nonblank_argmax_frames=N,neighboring_equal_nonblank_frames=R,empty_log_probability=empty,exact_selected_log_probability=selected,selected_minus_empty_log_probability=selected-empty,all_frames_argmax_blank=N==0,beam=beam)
