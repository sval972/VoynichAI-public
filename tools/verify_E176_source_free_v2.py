"""Independently audit every source-free recurrent case; no manuscript inputs."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,math,time,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.recurrent_numerical_audit import graph_loss_gradient,scalar_forward,scalar_backward,exhaustive_log_probability
from src.imaging.bidirectional_ctc32 import objective_bidirectional32,KEYS
O=Path('results/E176/v2');assert not (O/'validation.json').exists();r=load('data/metadata/E176_preregistration.json');amendment=load('data/metadata/E176_execution_amendment_v2.json');assert sha(__file__)==amendment['verifier_sha256'];assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 148 tests' in q.stderr
sources=load(O/'sources.json');records=load(O/'cases.json');assert len(sources)==21 and len(records)==78;expect=[(D,H,T,s) for D,H,T in r['grid'] for s in r['seeds']];assert [(z['D'],z['H'],z['T'],z['seed']) for z in sources]==expect;expected_cases=[];base={};forward_max=gradient_max=input_max=loss_max=direction_max=0.;gradcoords=inputcoords=exhaustive=0;started=time.perf_counter();checks=[]
def initial(D,H,seed):
 rng=np.random.default_rng(seed);P={}
 for direction in ('f','b'):
  P['W'+direction]=rng.normal(0,1/math.sqrt(D-1),(D,H));P['W'+direction][-1]=0;P['U'+direction]=rng.normal(0,.1/math.sqrt(H),(H,H))
 P['Wo']=rng.normal(0,1/math.sqrt(2*H),(2*H+1,32));P['Wo'][-1]=0;return P
for source in sources:
 i=source['source_id'];D,H,T,seed=source['D'],source['H'],source['T'],source['seed'];assert sha(source['path'])==source['sha256'];saved=np.load(source['path']);X=np.random.default_rng(seed).normal(0,.2,(T,D));X[:,-1]=1;P=initial(D,H,seed+1000);assert set(saved.files)==set(KEYS)|{'X'};np.testing.assert_array_equal(X,saved['X'])
 for k in KEYS:np.testing.assert_array_equal(P[k],saved[k])
 logits,cache=scalar_forward(X,P);base[i]=(X,P,logits,cache)
 for target in [[],[30]]+([[31,31],[30,31,30]] if T>=3 else []):expected_cases.append((i,target))
assert [(z['source_id'],z['target']) for z in records]==expected_cases
for index,z in enumerate(records):
 assert z['case']==index and sha(z['path'])==z['sha256'];X,P,logits,cache=base[z['source_id']];T=len(X);target=z['target'];saved=np.load(z['path']);fd=float(np.max(np.abs(logits-saved['logits'])));forward_max=max(forward_max,fd);assert fd<=1e-10;loss,g=graph_loss_gradient(logits,target);factor=4/T if not target else 1/len(target);loss*=factor;ld=abs(loss-z['normalized_objective']);loss_max=max(loss_max,ld);assert ld<=1e-8;G,dx=scalar_backward(g*factor,cache,P);rng=np.random.default_rng(1764000+index);directions={k:rng.normal(size=P[k].shape) for k in KEYS};norm=math.sqrt(sum(float((v*v).sum()) for v in directions.values()));directions={k:v/norm for k,v in directions.items()};parameter_analytic=sum(float((G[k]*directions[k]).sum()) for k in KEYS);input_direction=rng.normal(size=X.shape);input_direction[:,-1]=0;input_direction/=np.linalg.norm(input_direction);np.testing.assert_array_equal(input_direction,saved['input_direction'])
 for k in KEYS:
  np.testing.assert_array_equal(directions[k],saved['direction_'+k]);delta=float(np.max(np.abs(G[k]-saved['gradient_'+k])));gradient_max=max(gradient_max,delta);assert delta<=1e-10;gradcoords+=G[k].size
 delta=float(np.max(np.abs(dx-saved['input_gradient'])));input_max=max(input_max,delta);assert delta<=1e-10;inputcoords+=dx.size;input_analytic=float((dx*input_direction).sum());eps=1e-5
 def value(xx,pp):return graph_loss_gradient(scalar_forward(xx,pp)[0],target)[0]*factor
 pn=(value(X,{k:P[k]+eps*directions[k] for k in KEYS})-value(X,{k:P[k]-eps*directions[k] for k in KEYS}))/(2*eps);xn=(value(X+eps*input_direction,P)-value(X-eps*input_direction,P))/(2*eps);direction_error=max(abs(parameter_analytic-pn)/max(1,abs(parameter_analytic),abs(pn)),abs(input_analytic-xn)/max(1,abs(input_analytic),abs(xn)));direction_max=max(direction_max,direction_error);assert direction_error<=1e-6;assert abs(z['parameter_direction_analytic']-parameter_analytic)<=1e-10 and abs(z['input_direction_analytic']-input_analytic)<=1e-10 and abs(z['parameter_direction_numeric']-pn)<=1e-6 and abs(z['input_direction_numeric']-xn)<=1e-6
 expected_error=max(abs(z['parameter_direction_analytic']-z['parameter_direction_numeric'])/max(1,abs(z['parameter_direction_analytic']),abs(z['parameter_direction_numeric'])),abs(z['input_direction_analytic']-z['input_direction_numeric'])/max(1,abs(z['input_direction_analytic']),abs(z['input_direction_numeric'])));assert expected_error==z['maximum_normalized_direction_error']<=1e-6
 if T<=3:assert abs(exhaustive_log_probability(logits,target)+loss/factor)<=1e-10;exhaustive+=1
 checks.append(dict(case=index,maximum_forward_difference=fd,normalized_loss_difference=ld,independent_direction_error=direction_error));
 if (index+1)%6==0:print(dict(cases_verified=index+1,total=78,seconds=time.perf_counter()-started),flush=True)
T=load(O/'timing.json');assert len(T)==6 and [(z['D'],z['H'],z['T']) for z in T]==[(D,H,t) for D,H in ((41,24),(81,18)) for t in (16,128,512)];replayed=0
for z in T:
 assert sha(z['state_path'])==z['state_sha256'] and sha(z['continuation_path'])==z['continuation_sha256'] and z['warmups']==3 and z['measured_updates']==5 and len(z['seconds_per_update'])==5 and all(v>0 for v in z['seconds_per_update']) and z['mean_seconds_per_update']==float(np.mean(z['seconds_per_update'])) and z['maximum_seconds_per_update']==max(z['seconds_per_update']);D,H,t=z['D'],z['H'],z['T'];saved=np.load(z['state_path']);X=np.random.default_rng(1769000+D+t).normal(0,.2,(t,D));X[:,-1]=1;np.testing.assert_array_equal(X,saved['X']);P=initial(D,H,1768000+D+t);m={k:np.zeros_like(v) for k,v in P.items()};v={k:np.zeros_like(a) for k,a in P.items()}
 for k in KEYS:np.testing.assert_array_equal(P[k],saved['initial_'+k])
 for step in range(1,10):
  target=[30,31,30] if step%2 else [];loss,G=objective_bidirectional32(X,P,target);norm=math.sqrt(sum(float((a*a).sum()) for a in G.values()));G={k:a*(5/norm) if norm>5 else a for k,a in G.items()}
  for k,g in G.items():m[k]=.9*m[k]+.1*g;v[k]=.999*v[k]+.001*g*g;P[k]-=.01*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)
  if step in (8,9):
   reference=saved if step==8 else np.load(z['continuation_path']);assert int(reference['steps'])==step
   for k in KEYS:np.testing.assert_array_equal(P[k],reference[k]);np.testing.assert_array_equal(m[k],reference['m_'+k]);np.testing.assert_array_equal(v[k],reference['v_'+k])
  replayed+=1
s=load(O/'summary.json');assert s==dict(source_free=True,input_initializations=21,objective_cases=78,directional_checks=156,maximum_normalized_direction_error=max(z['maximum_normalized_direction_error'] for z in records),timing_conditions=6,full_Adam_resume_exact=True,manuscript_data_read=False,manuscript_models_trained=0,numerical_prediction_pass=True);prior=prior_checks();dump(O/'independent_case_checks.json',checks);dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=148,independent_initializations=21,independent_scalar_cases=78,parameter_gradient_coordinates=gradcoords,input_gradient_coordinates=inputcoords,graph_probabilities=78,exhaustive_target_masses=exhaustive,directional_checks=156,maximum_forward_difference=forward_max,maximum_normalized_loss_difference=loss_max,maximum_parameter_gradient_difference=gradient_max,maximum_input_gradient_difference=input_max,maximum_normalized_direction_error=direction_max,optimizer_updates_replayed=replayed,full_states_exact=True,prior_unique_hash_checks=len(prior),manuscript_data_read=False));print(load(O/'validation.json'),flush=True)
