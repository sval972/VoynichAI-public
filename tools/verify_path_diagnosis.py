from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,subprocess,itertools
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E147/v1');r=load('data/metadata/E147_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_path_diagnosis','tests.test_feature_order_controls','tests.test_ctc_numpy'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 28 tests' in x.stderr
# Independent full attainable operation-vector sets, not marginal propagation.
def ranges(a,b):
 n=len(a);m=len(b);cost=np.zeros((n+1,m+1),dtype=int);vectors=[[set() for _ in range(m+1)] for _ in range(n+1)];vectors[0][0]={(0,0,0)}
 for i in range(n+1):
  for j in range(m+1):
   if i==j==0:continue
   paths=[]
   if i:paths.append((i-1,j,(1,0,0)))
   if j:paths.append((i,j-1,(0,1,0)))
   if i and j:paths.append((i-1,j-1,(0,0,int(a[i-1]!=b[j-1]))))
   best=min(int(cost[u,v])+sum(delta) for u,v,delta in paths);cost[i,j]=best
   for u,v,delta in paths:
    if int(cost[u,v])+sum(delta)!=best:continue
    vectors[i][j]|={tuple(p[k]+delta[k] for k in range(3)) for p in vectors[u][v]}
 final=vectors[-1][-1];assert all(sum(p)==cost[-1,-1] for p in final);return int(cost[-1,-1]),[[min(p[k] for p in final),max(p[k] for p in final)] for k in range(3)]
controls=load(O/'exhaustive_controls.json');assert len(controls)==225
for c in controls:
 cost,bounds=ranges(c['reference'],c['prediction']);assert cost==c['result']['edit_distance'] and bounds==c['exact_ranges']==[c['result'][k] for k in ['deletions','insertions','substitutions']]
features=np.load('results/E145/v1/features.npz');W=np.load('results/E145/v1/checkpoints/epoch_060.npz')['paired_W'];alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];orders={(z['kind'],z['draw'],z['index']):z for z in load('results/E146/v1/row_orders.json')};outputs={(z['kind'],z['draw'],z['index']):z for z in load('results/E146/v1/outputs.json') if z['arm']=='paired'};records=load(O/'path_diagnosis.json');assert len(records)==1008;original_hist={}
for rec in records:
 key=(rec['kind'],rec['draw'],rec['index']);order=orders[key];X=features[f'line_{rec["index"]:03d}'];Y=np.tile(X.mean(axis=0),(len(X),1)) if order['order'] is None else X[order['order']];path=np.argmax(Y@W,axis=1).tolist();assert path==rec['path_labels'];counts=rec['path_counts'];hist={str(k):v for k,v in sorted(Counter(path).items())};nonblank=sum(k!=0 for k in path);repeated=sum(path[t]!=0 and path[t]==path[t-1] for t in range(1,len(path)));decoded=[k for k,g in itertools.groupby(path) if k!=0];assert counts['class_counts']==hist and counts['frames']==len(path) and counts['blank_frames']==len(path)-nonblank and counts['nonblank_frames']==nonblank and counts['adjacent_repeated_nonblank']==repeated and counts['decoded_length']==len(decoded)==nonblank-repeated
 if rec['kind']=='original':original_hist[rec['index']]=hist
 elif rec['kind']!='mean':assert hist==original_hist[rec['index']] and rec['original_path_class_counts_preserved']
 out=outputs[key];prediction=[alphabet[k] for k in decoded];assert prediction==out['predicted_codepoints'];cost,bounds=ranges(out['target_codepoints'],prediction);ops=rec['edit_operations'];assert ops['edit_distance']==cost==out['edit_errors'] and [ops[k] for k in ['deletions','insertions','substitutions']]==bounds and ops['length_lower_bound']==abs(len(out['target_codepoints'])-len(prediction)) and ops['extrema_are_marginal']
aggregates=load(O/'aggregates.json');assert len(aggregates)==48
for a in aggregates:
 subset=[z for z in records if (z['kind'],z['draw'],z['role'])==(a['kind'],a['draw'],a['role'])];assert a['decoded_length']==sum(z['path_counts']['decoded_length'] for z in subset) and a['nonblank_frames']==sum(z['path_counts']['nonblank_frames'] for z in subset) and a['adjacent_repeated_nonblank']==sum(z['path_counts']['adjacent_repeated_nonblank'] for z in subset) and a['edit_errors']==sum(z['edit_operations']['edit_distance'] for z in subset) and a['length_lower_bound_sum']==sum(z['edit_operations']['length_lower_bound'] for z in subset)
 for k in ('deletions','insertions','substitutions'):assert a['marginal_operation_ranges'][k]==[sum(z['edit_operations'][k][v] for z in subset) for v in (0,1)]
s=load(O/'summary.json');original=s['original_development'];assert original==next(z for z in aggregates if z['kind']=='original' and z['role']=='development') and original['decoded_length']==47 and original['nonblank_frames']==62 and original['adjacent_repeated_nonblank']==15 and original['edit_errors']==329 and original['length_lower_bound_sum']==312 and original['marginal_operation_ranges']==dict(deletions=[312,312],insertions=[0,0],substitutions=[17,17]);assert s['permutation_median_decoded_length']==float(np.median([z['decoded_length'] for z in aggregates if z['kind']=='permutation' and z['role']=='development']))==62 and s['primary_length_prediction_pass'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=28,exhaustive_alignment_cases=225,source_paths_recomputed=1008,operation_ranges_independently_checked=1008,aggregate_records=48,prior_unique_hash_checks=len(prior),model_fitted=False,new_native_data=False));print(load(O/'validation.json'))
