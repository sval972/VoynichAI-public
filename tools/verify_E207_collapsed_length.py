from pathlib import Path
import sys,itertools,math,hashlib,time,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E207/v1');r=load('data/metadata/E207_preregistration.json');assert not (O/'validation.json').exists();assert all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];start=time.perf_counter();torch.set_num_threads(1);q=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_expected_length'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 15 tests' in q.stderr

def probabilities(a):
 b=a-a.max(1,keepdims=True);p=np.exp(b);return p/p.sum(1,keepdims=True)
def explicit(a):
 p=probabilities(a);T,K=p.shape;e=sum(sum(p[t,k] for k in range(1,K)) for t in range(T))-sum(p[t,k]*p[t-1,k] for t in range(1,T) for k in range(1,K));der=np.zeros_like(p)
 for t in range(T):
  for k in range(1,K):der[t,k]=1-(p[t-1,k] if t else 0)-(p[t+1,k] if t+1<T else 0)
 return e,p*(der-(p*der).sum(1,keepdims=True))
count=0;err=0.;finiteerr=0.;cases=load(O/'short_cases.json');assert len(cases)==30
for index,z in enumerate(cases):
 T=1+index//6;seed=207003+index%6;a=np.random.default_rng(seed+100*T).normal(0,2,(T,3));np.testing.assert_array_equal(a,z['logits']);assert z['T']==T and z['seed']==seed and z['target_length']==min(T,2);p=probabilities(a);e=0.;g=np.zeros_like(a);mass=0.
 for path in itertools.product(range(3),repeat=T):
  prob=math.prod(p[t,k] for t,k in enumerate(path));N=sum(1 for k,_ in itertools.groupby(path) if k!=0);mass+=prob;e+=prob*N;score=-p.copy()
  for t,k in enumerate(path):score[t,k]+=1
  g+=prob*N*score;count+=1
 assert abs(mass-1)<=1e-12;pen=(e-z['target_length'])**2/max(z['target_length'],1)**2;pg=2*(e-z['target_length'])/max(z['target_length'],1)**2*g
 delta=max(abs(e-z['expected_length']),abs(pen-z['penalty']),float(np.max(np.abs(g-z['length_gradient']))),float(np.max(np.abs(pg-z['penalty_gradient']))));assert delta<=1e-12;err=max(err,delta);x,y=explicit(a);assert abs(x-e)<=1e-12 and np.max(np.abs(y-g))<=1e-12
 for j,d in enumerate(z['directions']):
  dr=np.random.default_rng(seed+10000*j+T).normal(size=a.shape);dr/=np.linalg.norm(dr);np.testing.assert_array_equal(dr,d['direction']);h=1e-6;ep,_=explicit(a+h*dr);em,_=explicit(a-h*dr);v=((ep-z['target_length'])**2-(em-z['target_length'])**2)/(2*h*max(z['target_length'],1)**2);ag=float(np.sum(pg*dr));delta=max(abs(v-ag),abs(v-d['central_difference']),abs(ag-d['autograd']));assert delta<=2e-8;finiteerr=max(finiteerr,delta)
assert count==2178
long=load(O/'long_cases.json');gpuerr=0.
for T,z in zip((8,32,128),long):
 a=np.random.default_rng(207003+T).normal(0,2,(T,32));np.testing.assert_array_equal(a,z['logits']);e,g=explicit(a);assert abs(e-z['expected_length'])<=1e-12 and np.max(np.abs(g-z['gradient']))<=1e-12;ef,gf=explicit(a.astype(np.float32).astype(float));assert abs(ef-z['GPU_float32_input_CPUdouble_expected_length'])<=1e-12 and np.max(np.abs(gf.astype(np.float32)-z['GPU_float32_input_gradient']))==0;delta=max(abs(e-ef),float(np.max(np.abs(g-z['GPU_float32_input_gradient']))));assert delta<=2e-6;gpuerr=max(gpuerr,delta)
for z in load(O/'integration_cases.json'):
 a=np.array(z['logits']);target=z['target'];t=torch.tensor(a,dtype=torch.float64,requires_grad=True);base=torch.nn.functional.ctc_loss(t.log_softmax(1)[:,None],torch.tensor(target,dtype=torch.long),torch.tensor([4]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False)*(1/len(target) if target else 1);bg=torch.autograd.grad(base,t)[0].numpy();e,g=explicit(a);pen=(e-len(target))**2/max(len(target),1)**2;pg=2*(e-len(target))/max(len(target),1)**2*g;assert float(base)==z['old_CTC'];np.testing.assert_array_equal(bg,z['old_gradient']);assert abs(float(base)+.25*pen-z['combined'])<=1e-12 and np.max(np.abs(bg+.25*pg-z['combined_gradient']))<=1e-12
for path,N in [((1,1),1),((1,0,1),2),((1,2),2),((0,0),0)]:assert sum(1 for k,_ in itertools.groupby(path) if k!=0)==N
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=15,exhaustive_paths=count,short_cases=30,independent_score_function_gradient=True,maximum_enumeration_difference=err,finite_directions=60,maximum_central_difference_error=finiteerr,long_cases=3,maximum_float32_transfer_difference=gpuerr,zero_weight_objective_and_gradients_exact=True,integration_cases=4,shared_Torch_CTC_for_integration=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start));print(load(O/'validation.json'))
