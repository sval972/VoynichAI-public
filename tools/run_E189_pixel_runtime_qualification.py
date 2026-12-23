from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import CASES,case_logits,configure
import numpy as np,torch
import torch.nn.functional as F
from tools.run_positional_inventory import load,dump,sha
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.recurrent_numerical_audit import graph_loss_gradient
from src.imaging.pixel_chain_reference import fixture,reference
from src.imaging.torch_pixel_chain import chain
from src.imaging.native_checkpoint_io import native_verified_npz
O=Path('results/E189/v1');r=load('data/metadata/E189_preregistration.json');assert not (O/'summary.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
for p,z in load('logs/runtime_torch260_cu124/raw_wheel_manifest.json')['wheels'].items():assert sha(p)==z['sha256'],p
assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure(torch);start=time.perf_counter();saved={};ctc=[]
for i in range(len(CASES)):
 a,target=case_logits(i);t=torch.tensor(a,dtype=torch.float64,requires_grad=True);lp=t.log_softmax(1).reshape(len(a),1,32);y=torch.tensor(target,dtype=torch.int64);value=F.ctc_loss(lp,y,torch.tensor([len(a)]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False)
 if i==11:
  assert np.isinf(float(value.detach()));rejected=[]
  for f in (loss_gradient,graph_loss_gradient):
   try:f(a,target);rejected.append(False)
   except ValueError:rejected.append(True)
  assert all(rejected);zero=F.ctc_loss(lp,y,torch.tensor([len(a)]),torch.tensor([len(target)]),reduction='sum',zero_infinity=True);zero.backward();assert float(zero.detach())==0 and np.all(t.grad.numpy()==0);ctc.append(dict(case=i,frames=len(a),target=target,expected_infeasible=True,Torch_infinity=True,NumPy_rejection=True,zero_infinity_erases_loss_and_gradient=True));continue
 value.backward();loss=float(value.detach());g=t.grad.numpy();a0,g0=loss_gradient(a,target);a1,g1=graph_loss_gradient(a,target);difference=max(abs(loss-a0),abs(loss-a1),float(np.max(np.abs(g-g0))),float(np.max(np.abs(g-g1))));assert difference<=1e-10;ctc.append(dict(case=i,frames=len(a),target=target,loss=loss,maximum_difference=difference,pass_at_1e_10=True));saved[f'CTC_{i:02d}_logits']=a;saved[f'CTC_{i:02d}_gradient']=g
X,P=fixture();chains=[]
for device,dtype,tolerance in [('cpu',torch.float64,1e-10),('cuda',torch.float64,1e-10),('cuda',torch.float32,1e-5)]:
 for target in ((2,2),()):
  id=device+'_'+str(dtype).split('.')[-1]+'_'+('repeat' if target else 'empty');z=chain(X,P,target,device,dtype);expected=reference(X,P,target);differences={'loss':abs(z['loss']-expected['loss'])}
  for k in ('conv','logits','input_gradient'):differences[k]=float(np.max(np.abs(z[k]-expected[k])));saved[id+'_'+k]=z[k]
  for k,g in z['gradients'].items():differences['gradient_'+k]=float(np.max(np.abs(g-expected['gradients'][k])));saved[id+'_gradient_'+k]=g
  passed=max(differences.values())<=tolerance;assert passed,(id,differences);chains.append(dict(id=id,device=device,dtype=str(dtype),target=list(target),loss=z['loss'],differences=differences,tolerance=tolerance,pass_at_fixed_tolerance=passed));print(chains[-1],flush=True)
native_verified_npz(O/'numerical_arrays.npz',saved);dump(O/'summary.json',dict(ctc_cases=ctc,pixel_chains=chains,finite_CTC_cases=11,expected_infeasible_cases=1,all_finite_and_pixel_checks_pass=True,CPU_CTC_only=True,GPU_pixel_operations_qualified_for_fixed_cases=True,no_GPU_CTC_or_general_training_qualification=True,source_free_only=True));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,torch_version=torch.__version__,torch_cuda_version=torch.version.cuda,device=torch.cuda.get_device_name(0),CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),CPU_threads=torch.get_num_threads()));print(dict(status='complete',seconds=time.perf_counter()-start),flush=True)
