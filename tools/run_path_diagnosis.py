from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,itertools
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.path_diagnosis import path_counts,optimal_operation_ranges
from tools.run_positional_inventory import load,dump,sha

def enumerate_alignments(a,b):
 records=[]
 def visit(i,j,d,ins,s):
  if i==len(a) and j==len(b):records.append((d+ins+s,(d,ins,s)));return
  if i<len(a):visit(i+1,j,d+1,ins,s)
  if j<len(b):visit(i,j+1,d,ins+1,s)
  if i<len(a) and j<len(b):visit(i+1,j+1,d,ins,s+(a[i]!=b[j]))
 visit(0,0,0,0,0);best=min(c for c,v in records);vectors=[v for c,v in records if c==best];return best,[[min(v[k] for v in vectors),max(v[k] for v in vectors)] for k in range(3)]
O=Path('results/E147/v1');r=load('data/metadata/E147_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
sequences=[list(t) for L in range(4) for t in itertools.product((1,2),repeat=L)];controls=[]
for a in sequences:
 for b in sequences:
  rec=optimal_operation_ranges(a,b);cost,ranges=enumerate_alignments(a,b);assert rec['edit_distance']==cost and [rec[k] for k in ['deletions','insertions','substitutions']]==ranges;controls.append(dict(reference=a,prediction=b,result=rec,exact_ranges=ranges))
dump(O/'exhaustive_controls.json',controls);features=np.load('results/E145/v1/features.npz');W=np.load('results/E145/v1/checkpoints/epoch_060.npz')['paired_W'];alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];outputs={(z['kind'],z['draw'],z['index']):z for z in load('results/E146/v1/outputs.json') if z['arm']=='paired'};records=[];original_counts={}
for order in load('results/E146/v1/row_orders.json'):
 i=order['index'];X=features[f'line_{i:03d}'];Y=np.tile(X.mean(axis=0),(len(X),1)) if order['order'] is None else X[order['order']];path=np.argmax(Y@W,axis=1).tolist();counts,pred=path_counts(path);out=outputs[(order['kind'],order['draw'],i)];pred_cp=[alphabet[k] for k in pred];assert pred_cp==out['predicted_codepoints'];ranges=optimal_operation_ranges(out['target_codepoints'],pred_cp);assert ranges['edit_distance']==out['edit_errors']
 if order['kind']=='original':original_counts[i]=counts['class_counts']
 preserves=order['kind']=='mean' or counts['class_counts']==original_counts[i];assert preserves
 records.append(dict(kind=order['kind'],draw=order['draw'],index=i,role=out['role'],path_labels=path,path_counts=counts,codepoint_target_length=out['target_length'],edit_operations=ranges,original_path_class_counts_preserved=order['kind']!='mean' and preserves))
dump(O/'path_diagnosis.json',records);aggregates=[]
for kind,draw in [('original',None),('reverse',None),('rotate',None),('mean',None)]+[('permutation',d) for d in range(20)]:
 for role in ('fit','development'):
  subset=[z for z in records if (z['kind'],z['draw'],z['role'])==(kind,draw,role)];aggregates.append(dict(kind=kind,draw=draw,role=role,lines=len(subset),target_length=sum(z['codepoint_target_length'] for z in subset),decoded_length=sum(z['path_counts']['decoded_length'] for z in subset),nonblank_frames=sum(z['path_counts']['nonblank_frames'] for z in subset),adjacent_repeated_nonblank=sum(z['path_counts']['adjacent_repeated_nonblank'] for z in subset),edit_errors=sum(z['edit_operations']['edit_distance'] for z in subset),length_lower_bound_sum=sum(z['edit_operations']['length_lower_bound'] for z in subset),marginal_operation_ranges={k:[sum(z['edit_operations'][k][v] for z in subset) for v in (0,1)] for k in ['deletions','insertions','substitutions']},extrema_are_marginal=True))
dump(O/'aggregates.json',aggregates);original=next(z for z in aggregates if z['kind']=='original' and z['role']=='development');perm=[z for z in aggregates if z['kind']=='permutation' and z['role']=='development'];median=float(np.median([z['decoded_length'] for z in perm]));summary=dict(exhaustive_alignment_cases=len(controls),path_records=len(records),original_development=original,permutation_median_decoded_length=median,permutation_decoded_lengths=[z['decoded_length'] for z in perm],primary_length_prediction_pass=original['decoded_length']<359 and median>original['decoded_length'],refitting=False,interpretation='Greedy collapse and ordering both affect edits; marginal ranges are not a unique semantic alignment.');dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),model_fitted=False,new_native_data=False));print(summary)
