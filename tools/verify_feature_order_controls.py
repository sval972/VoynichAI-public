from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,subprocess,hashlib,itertools
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.ctc_numpy import loss_gradient
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E146/v1');r=load('data/metadata/E146_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_feature_order_controls','tests.test_line_ctc_control','tests.test_ctc_numpy'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 31 tests' in x.stderr
features=np.load('results/E145/v1/features.npz');weights=np.load('results/E145/v1/checkpoints/epoch_060.npz');alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];labelmap={c:i for i,c in enumerate(alphabet) if c is not None};rows={z['index']:z for z in load('results/E143/v1/line_contract.json') if z['eligibility']['eligible']};orders=load(O/'row_orders.json');lookup={};assert len(orders)==1008
for rec in orders:
 X=features[f'line_{rec["index"]:03d}'];T=len(X);kind=rec['kind'];draw=rec['draw']
 if kind=='original':o=list(range(T))
 elif kind=='reverse':o=list(reversed(range(T)))
 elif kind=='rotate':n=T//2;o=list(range(T-n,T))+list(range(T-n))
 elif kind=='permutation':
  digest=hashlib.sha256(f'E146-v1|{draw}|{rec["index"]}'.encode()).digest();o=np.random.default_rng(int.from_bytes(digest[:8],'big')).permutation(T).tolist()
 elif kind=='mean':o=None
 else:raise AssertionError('unknown kind')
 assert rec['order']==o and rec['T']==T and rec['mean_preserved'] and rec['exact_feature_multiset_preserved']==(kind!='mean');Y=np.tile(np.mean(X,axis=0),(T,1)) if o is None else X[o];assert np.allclose(Y.mean(axis=0),X.mean(axis=0),atol=1e-12) and np.all(Y[:,-1]==1)
 if o is not None:assert sorted(o)==list(range(T))
 lookup[(kind,draw,rec['index'])]=Y

def edit(a,b):
 previous=np.arange(len(b)+1,dtype=int)
 for i,x in enumerate(a,1):
  current=np.zeros(len(b)+1,dtype=int);current[0]=i
  for j,y in enumerate(b,1):current[j]=min(previous[j]+1,current[j-1]+1,previous[j-1]+(x!=y))
  previous=current
 return int(previous[-1])
outputs=load(O/'outputs.json');assert len(outputs)==2016
for out in outputs:
 c=rows[out['index']];X=lookup[(out['kind'],out['draw'],out['index'])];W=weights[out['arm']+'_W'];path=np.argmax(X@W,axis=1).tolist();pred=[alphabet[k] for k,group in itertools.groupby(path) if k!=0];target=c['eligibility']['codepoints'];assert out['target_codepoints']==target and out['predicted_codepoints']==pred and out['edit_errors']==edit(target,pred) and out['target_length']==len(target) and out['predicted_length']==len(pred);loss,_=loss_gradient(X@W,[labelmap[n] for n in target]);assert abs(loss-out['CTC_loss'])<1e-9
metrics=load(O/'metrics.json');assert len(metrics)==96
for m in metrics:
 subset=[z for z in outputs if (z['kind'],z['draw'],z['arm'],z['role'])==(m['kind'],m['draw'],m['arm'],m['role'])];n=sum(z['target_length'] for z in subset);e=sum(z['edit_errors'] for z in subset);assert m['lines']==len(subset) and m['edit_errors']==e and m['target_codepoints']==n and m['CER']==e/n and m['exact_lines']==sum(z['edit_errors']==0 for z in subset) and abs(m['CTC_loss_per_target']-sum(z['CTC_loss'] for z in subset)/n)<1e-9
s=load(O/'summary.json');p=[m['edit_errors'] for m in metrics if m['kind']=='permutation' and m['arm']=='paired' and m['role']=='development'];assert p==s['permutation_paired_development_errors'] and np.median(p)==s['permutation_median_errors']==328 and s['original_strictly_better_than_permutation_draws']==2 and s['original_paired_development_errors']==329 and s['reverse_paired_development_errors']==332 and s['mean_paired_development_errors']==359 and not s['primary_ordering_prediction_pass'];original=load('results/E145/v1/summary.json')
for m in metrics:
 if m['kind']=='original':assert m['edit_errors']==original['final'][m['arm']][m['role']]['edit_errors']
assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=31,feature_counterfactuals=1008,outputs_recomputed=2016,metric_aggregates=96,prior_unique_hash_checks=len(prior),primary_scientific_prediction_pass=False,model_fitted=False,new_native_data=False));print(load(O/'validation.json'))
