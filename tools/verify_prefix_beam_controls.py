from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,itertools,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.ctc_numpy import loss_gradient
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E149/v1');r=load('data/metadata/E149_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['code'].items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_prefix_beam','tests.test_ctc_numpy'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 22 tests' in x.stderr

def distribution(a):
 T,C=a.shape;prob=[]
 for row in a:
  top=max(row);w=[math.exp(float(v-top)) for v in row];den=math.fsum(w);prob.append([v/den for v in w])
 groups={}
 for path in itertools.product(range(C),repeat=T):
  seq=tuple(k for k,g in itertools.groupby(path) if k!=0);groups.setdefault(seq,[]).append(math.prod(prob[t][k] for t,k in enumerate(path)))
 return {seq:math.fsum(values) for seq,values in groups.items()}
cases=load(O/'exhaustive_cases.json');assert len(cases)==10;count=0
for rec in cases:
 C,T=rec['C'],rec['T'];a=np.random.default_rng(14900+100*C+T).normal(0,1,(T,C));d=distribution(a);assert abs(math.fsum(d.values())-1)<1e-12;result=rec['beam'];assert not result['pruned_frames'] and not result['probabilities_are_pruned_lower_bounds'] and len(result['hypotheses'])==len(d);count+=len(d)
 for h in result['hypotheses']:assert abs(math.log(d[tuple(h['labels'])])-h['stored_log_probability'])<1e-10
 assert abs(math.log(max(d.values()))-result['stored_log_probability'])<1e-10 and abs(math.exp(result['retained_log_mass'])-1)<1e-10
pruning=load(O/'pruning_cases.json');a=np.random.default_rng(15205).normal(0,1,(5,3));d=distribution(a);assert [z['beam_size'] for z in pruning]==[1,2,4,8]
for rec in pruning:
 result=rec['result'];assert result['pruned_frames']>0 and result['probabilities_are_pruned_lower_bounds'] and math.exp(result['retained_log_mass'])<=1+1e-10
 for h in result['hypotheses']:assert h['stored_log_probability']<=math.log(d[tuple(h['labels'])])+1e-10
for rec in load(O/'extreme_cases.json'):
 a=rec['scale']*np.array([[1,-1,.5],[-1,1,-.5],[1,-1,.5],[-1,1,-.5]],float)
 for h in rec['result']['hypotheses']:assert abs(loss_gradient(a,h['labels'])[0]+h['stored_log_probability'])<1e-8
contrast=load(O/'known_contrast.json');assert contrast['labels']==[1] and abs(math.exp(contrast['stored_log_probability'])-.64)<1e-12;s=load(O/'summary.json');assert s['exhaustive_logit_cases']==10 and s['exact_sequence_probabilities']==count and s['pruning_cases']==4 and s['extreme_cases']==2 and s['primary_correctness_prediction_pass'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=22,exhaustive_logit_cases=10,exact_sequence_probabilities=count,pruning_lower_bound_cases=4,extreme_cases=2,primary_scientific_prediction_pass=True,prior_unique_hash_checks=len(prior),model_fitted=False,source_data_used=False));print(load(O/'validation.json'))
