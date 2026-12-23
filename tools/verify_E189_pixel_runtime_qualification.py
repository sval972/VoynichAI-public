from pathlib import Path
import sys,subprocess,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import CASES,case_logits,configure
import numpy as np,torch
import torch.nn.functional as F
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.recurrent_numerical_audit import graph_loss_gradient
from src.imaging.pixel_chain_reference import fixture,reference
O=Path('results/E189/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E189_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
for p,z in load('logs/runtime_torch260_cu124/raw_wheel_manifest.json')['wheels'].items():assert sha(p)==z['sha256'],p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_pixel_chain_reference','tests.test_recurrent_numerical_audit','tests.test_torch_pixel_chain'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 12 tests' in q.stderr;prior=prior_checks();assert torch.__version__=='2.6.0+cu124';configure(torch);s=load(O/'summary.json');saved=np.load(O/'numerical_arrays.npz',allow_pickle=False);keys=set();max_double=0.;max_single=0.;ctc_checks=0
for i,z in enumerate(s['ctc_cases']):
 a,target=case_logits(i);assert z['case']==i and z['target']==target and z['frames']==len(a);x=torch.tensor(a,dtype=torch.float64,requires_grad=True);lp=x.log_softmax(1).reshape(len(a),1,32);value=F.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([len(a)]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False)
 if i==11:
  assert np.isinf(float(value.detach())) and z==dict(case=i,frames=len(a),target=target,expected_infeasible=True,Torch_infinity=True,NumPy_rejection=True,zero_infinity_erases_loss_and_gradient=True)
  for f in (loss_gradient,graph_loss_gradient):
   try:f(a,target);raise AssertionError('Expected infeasibility rejection')
   except ValueError:pass
  zero=F.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([len(a)]),torch.tensor([len(target)]),reduction='sum',zero_infinity=True);zero.backward();assert float(zero.detach())==0 and np.all(x.grad.numpy()==0);continue
 value.backward();loss=float(value.detach());g=x.grad.numpy();p=f'CTC_{i:02d}_';keys.update((p+'logits',p+'gradient'));np.testing.assert_array_equal(saved[p+'logits'],a);np.testing.assert_array_equal(saved[p+'gradient'],g);l0,g0=loss_gradient(a,target);l1,g1=graph_loss_gradient(a,target);difference=max(abs(loss-l0),abs(loss-l1),float(np.max(np.abs(g-g0))),float(np.max(np.abs(g-g1))));assert difference<=1e-10 and z==dict(case=i,frames=len(a),target=target,loss=loss,maximum_difference=difference,pass_at_1e_10=True);ctc_checks+=1;max_double=max(max_double,difference)
X,P=fixture();chainchecks=0
for z in s['pixel_chains']:
 dtype=torch.float64 if z['dtype']=='torch.float64' else torch.float32;tol=1e-10 if dtype==torch.float64 else 1e-5;assert z['tolerance']==tol;target=z['target'];id=z['id'];device=z['device'];x=torch.tensor(X,device=device,dtype=dtype,requires_grad=True);parameters={k:torch.tensor(a,device=device,dtype=dtype,requires_grad=True) for k,a in P.items()};c=F.conv2d(x,parameters['kernel'],parameters['conv_bias'],stride=(1,2),padding=1);h=torch.tanh(c);e=h[0].permute(2,0,1).reshape(3,8);a=e@parameters['linear']+parameters['linear_bias'];cpu=a.to('cpu',dtype=torch.float64);value=F.ctc_loss(cpu.log_softmax(1).reshape(3,1,32),torch.tensor(target,dtype=torch.int64),torch.tensor([3]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/3);value.backward();expected=reference(X,P,target);difference={'loss':abs(z['loss']-expected['loss'])};assert abs(float(value.detach())-z['loss'])<=tol
 for k,v in [('conv',c),('logits',a),('input_gradient',x.grad)]:
  key=id+'_'+k;keys.add(key);actual=v.detach().cpu().double().numpy();np.testing.assert_allclose(actual,saved[key],atol=tol,rtol=0);difference[k]=float(np.max(np.abs(saved[key]-expected[k])))
 for k,p in parameters.items():
  key=id+'_gradient_'+k;keys.add(key);actual=p.grad.detach().cpu().double().numpy();np.testing.assert_allclose(actual,saved[key],atol=tol,rtol=0);difference['gradient_'+k]=float(np.max(np.abs(saved[key]-expected['gradients'][k])))
 assert difference==z['differences'] and max(difference.values())<=tol and z['pass_at_fixed_tolerance'];chainchecks+=1
 if dtype==torch.float64:max_double=max(max_double,max(difference.values()))
 else:max_single=max(max_single,max(difference.values()))
assert set(saved.files)==keys and ctc_checks==11 and chainchecks==6 and len(s['ctc_cases'])==12;assert s['CPU_CTC_only'] and s['source_free_only'] and s['no_GPU_CTC_or_general_training_qualification'];saved.close();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=12,finite_CTC_cases_verified=11,expected_infeasibility_policy_cases=1,pixel_chains_recomputed=6,saved_numeric_arrays_verified=len(keys),maximum_double_reference_difference=max_double,maximum_float32_reference_difference=max_single,prior_unique_hash_checks=len(prior),CPU_CTC_only=True,GPU_pixel_operations_fixed_cases_only=True,source_free_only=True));print(load(O/'validation.json'))
