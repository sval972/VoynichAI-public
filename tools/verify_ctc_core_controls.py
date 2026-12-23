from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,itertools,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E144/v1');r=load('data/metadata/E144_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_numpy','tests.test_qualified_lines'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 24 tests' in x.stderr

def independent(a,target):
 T,C=a.shape
 if T==0:return 0.,np.zeros_like(a)
 probabilities=[]
 for row in a:
  top=max(row);weights=[math.exp(float(v-top)) for v in row];den=math.fsum(weights);probabilities.append([w/den for w in weights])
 pathweights=[]
 for path in itertools.product(range(C),repeat=T):
  # Remove adjacent repetitions before removing blanks, independently by runs.
  runs=[key for key,group in itertools.groupby(path)];out=[k for k in runs if k!=0]
  if out==target:pathweights.append((path,math.prod(probabilities[t][k] for t,k in enumerate(path))))
 total=math.fsum(w for _,w in pathweights);assert total>0;posterior=np.array([[math.fsum(w for path,w in pathweights if path[t]==k)/total for k in range(C)] for t in range(T)]);return -math.log(total),np.array(probabilities)-posterior

records=load(O/'exhaustive_cases.json');expected=[]
for C in (2,3):
 for T in range(5):
  a=np.random.default_rng(14400+100*C+T).normal(0,1,(T,C))
  for L in range(4):
   for target in itertools.product(range(1,C),repeat=L):
    if T<L+sum(u==v for u,v in zip(target,target[1:])):continue
    expected.append((C,T,list(target)));rec=records[len(expected)-1];assert (rec['C'],rec['T'],rec['target'])==expected[-1];loss,g=independent(a,list(target));assert abs(loss-rec['loss'])<1e-10 and abs(loss-rec['exact_loss'])<1e-10 and rec['gradient_max_error']<1e-10 and rec['gradient_row_sum_max']<1e-10
assert len(records)==len(expected)
num=load(O/'numerical_gradients.json');rng=np.random.default_rng(194144);targets=[[],[1],[2],[1,2],[2,1],[1,1],[2,2]];entries=0
for k,rec in enumerate(num):
 a=rng.normal(0,2,(4,3));t=targets[k%7];loss,g=independent(a,t);assert rec['case']==k and rec['target']==t and abs(loss-rec['loss'])<1e-10 and rec['max_error']<2e-6
 for index in np.ndindex(a.shape):
  plus=a.copy();minus=a.copy();plus[index]+=1e-5;minus[index]-=1e-5;numeric=(independent(plus,t)[0]-independent(minus,t)[0])/(2e-5);assert abs(numeric-g[index])<2e-6;entries+=1
ext=load(O/'extreme_cases.json');assert len(ext)==8 and all(z['loss_error']<1e-8 and z['gradient_max_error']<1e-8 and math.isfinite(z['loss']) for z in ext)
s=load(O/'summary.json');assert s['exhaustive_cases']==len(expected) and s['numerical_gradient_cases']==len(num)==30 and s['numerical_gradient_entries']==entries==360 and s['extreme_cases']==8 and s['primary_correctness_prediction_pass'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=24,exhaustive_cases=len(expected),independent_probability_product_verification=True,numerical_gradients_independently_checked=entries,extreme_log_domain_controls=8,prior_unique_hash_checks=len(prior),source_data_used=False,model_fitted=False));print(load(O/'validation.json'))
