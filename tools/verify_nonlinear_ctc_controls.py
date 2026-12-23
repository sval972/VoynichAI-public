from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,itertools,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E152/v1');r=load('data/metadata/E152_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_nonlinear_ctc','tests.test_ctc_numpy'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 24 tests' in x.stderr

def independent_objective(X,W1,W2,target):
 hidden=np.tanh(np.dot(X,W1));logits=np.dot(np.concatenate((hidden,np.ones((len(X),1))),axis=1),W2);prob=[]
 for row in logits:
  top=max(row);weights=[math.exp(float(v-top)) for v in row];den=math.fsum(weights);prob.append([v/den for v in weights])
 values=[]
 for path in itertools.product(range(logits.shape[1]),repeat=len(X)):
  seq=[k for k,group in itertools.groupby(path) if k!=0]
  if seq==target:values.append(math.prod(prob[t][k] for t,k in enumerate(path)))
 return -math.log(math.fsum(values))/(len(target) if target else len(X))
records=load(O/'gradient_cases.json');arrays=np.load(O/'case_arrays.npz');rng=np.random.default_rng(152001);targets=[[],[1],[2],[1,2],[1,1]];entries=0;maximum=0
for k,rec in enumerate(records):
 X=rng.normal(0,1,(5,3));X[:,-1]=1;W1=rng.normal(0,.3,(3,4));W2=rng.normal(0,.3,(5,3));target=targets[k%5];assert np.array_equal(X,arrays[f'{k}_X']) and np.array_equal(W1,arrays[f'{k}_W1']) and np.array_equal(W2,arrays[f'{k}_W2']) and rec['target_labels']==target and rec['normalizer']==(len(target) if target else 5);assert abs(independent_objective(X,W1,W2,target)-rec['loss'])<1e-10
 p={'W1':W1,'W2':W2}
 for name,W in p.items():
  for index in np.ndindex(W.shape):
   plus={n:v.copy() for n,v in p.items()};minus={n:v.copy() for n,v in p.items()};plus[name][index]+=1e-5;minus[name][index]-=1e-5;numeric=(independent_objective(X,plus['W1'],plus['W2'],target)-independent_objective(X,minus['W1'],minus['W2'],target))/(2e-5);error=abs(numeric-arrays[f'{k}_gradient_{name}'][index]);assert error<2e-6 and abs(numeric-arrays[f'{k}_numeric_{name}'][index])<1e-8;maximum=max(maximum,error);entries+=1
s=load(O/'summary.json');assert len(records)==s['cases']==16 and entries==s['gradient_entries']==432 and s['empty_target_cases']==4 and s['primary_correctness_prediction_pass'] and s['maximum_gradient_error']<2e-6;assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=24,nonlinear_cases=16,parameter_derivatives_independently_checked=432,independent_exhaustive_path_objective=True,maximum_independent_gradient_error=maximum,empty_objective_cases=4,prior_unique_hash_checks=len(prior),source_data_used=False,model_fitted=False));print(load(O/'validation.json'))
