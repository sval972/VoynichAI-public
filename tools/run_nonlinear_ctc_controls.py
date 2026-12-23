from pathlib import Path
from datetime import datetime,timezone
import sys
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.nonlinear_ctc import objective_gradients
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E152/v1');r=load('data/metadata/E152_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
rng=np.random.default_rng(152001);targets=[[],[1],[2],[1,2],[1,1]];records=[];arrays={}
for k in range(16):
 X=rng.normal(0,1,(5,3));X[:,-1]=1;p=dict(W1=rng.normal(0,.3,(3,4)),W2=rng.normal(0,.3,(5,3)));target=targets[k%5];loss,g=objective_gradients(X,p,target);numeric={name:np.zeros_like(W) for name,W in p.items()}
 for name in p:
  for index in np.ndindex(p[name].shape):
   a={n:v.copy() for n,v in p.items()};b={n:v.copy() for n,v in p.items()};a[name][index]+=1e-5;b[name][index]-=1e-5;numeric[name][index]=(objective_gradients(X,a,target)[0]-objective_gradients(X,b,target)[0])/(2e-5)
 errors={n:float(np.max(np.abs(g[n]-numeric[n]))) for n in p};records.append(dict(case=k,target_labels=target,loss=loss,normalizer=len(target) if target else len(X),gradient_entries=sum(W.size for W in p.values()),max_gradient_error=errors))
 arrays[f'{k}_X']=X
 for name in p:arrays[f'{k}_{name}']=p[name];arrays[f'{k}_gradient_{name}']=g[name];arrays[f'{k}_numeric_{name}']=numeric[name]
np.savez_compressed(O/'case_arrays.npz',**arrays);dump(O/'gradient_cases.json',records);summary=dict(cases=16,gradient_entries=sum(z['gradient_entries'] for z in records),maximum_gradient_error=max(max(z['max_gradient_error'].values()) for z in records),empty_target_cases=sum(not z['target_labels'] for z in records),primary_correctness_prediction_pass=all(max(z['max_gradient_error'].values())<2e-6 for z in records),source_data_used=False,model_fitted=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),source_data_used=False,model_fitted=False));print(summary)
