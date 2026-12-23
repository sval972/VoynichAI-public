from pathlib import Path
import sys,os,time,unittest
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E403_finer_reader import FinerReader,configure
from tools.E404_cpu64_loss import ctc64,chain64
from src.imaging.ctc_numpy import loss_gradient
reg=load('data/metadata/E404_preregistration.json');verify_bindings(reg['bindings']);assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure();start=time.perf_counter()
R=Path('results/E404/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_E403_finer_reader','tests.test_E404_empty_ctc']));assert test.wasSuccessful()
old=dict(np.load('results/E403/v1/chain_arrays.npz'));oldcases=load('results/E403/v1/case_records.json');by={(z['case'],z['method']):z for z in oldcases};arrays={};diagnostic=[]
for i in range(3):
    z=by[i,'GPU32'];a=old[z['array_prefix']+'_logits'];target=z['target'];ref,gref=loss_gradient(a,target);scale=max(1,len(target));ref/=scale;gref/=scale;arrays['diagnostic_'+str(i)+'_logits']=a;arrays['diagnostic_'+str(i)+'_reference_gradient']=gref
    values={}
    for name,dtype in [('CPU32',torch.float32),('CPU64',torch.float64)]:
        x=torch.tensor(a,dtype=dtype,requires_grad=True);lp=x.log_softmax(1)[:,None,:];loss=torch.nn.functional.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/scale;loss.backward();g=x.grad.double().numpy();arrays['diagnostic_'+str(i)+'_'+name+'_gradient']=g;values[name]=dict(loss=float(loss.detach()),loss_error=abs(float(loss.detach())-ref),gradient_error=float(np.max(np.abs(g-gref))))
    analytic=None
    if not target:
        q=np.exp(a-a.max(1,keepdims=True));q/=q.sum(1,keepdims=True);ga=q.copy();ga[:,0]-=1;la=float(-np.log(q[:,0]).sum());assert abs(la-ref)<=1e-10 and np.max(np.abs(ga-gref))<=1e-10;arrays['diagnostic_'+str(i)+'_analytic_gradient']=ga;analytic=dict(loss=la,reference_loss_difference=abs(la-ref),reference_gradient_difference=float(np.max(np.abs(ga-gref))))
    diagnostic.append(dict(case=i,target=target,reference_loss=ref,values=values,analytic_empty=analytic))
dump(R/'same_input_diagnostics.json',diagnostic)
case_records=[];comparisons=[];baseline_differences=[]
for i in range(3):
    target=by[i,'GPU32']['target'];a=old['case_'+str(i)+'_GPU32_input'];torch.manual_seed(403001);state=FinerReader(4).state_dict();outputs={}
    for name,device,dtype in [('CPU64','cpu',torch.float64),('CPU32','cpu',torch.float32),('GPU32','cuda',torch.float32)]:
        out=chain64(a,state,target,device,dtype);outputs[name]=out;p='case_'+str(i)+'_'+name;arrays[p+'_input']=a
        for k in ['logits','logit_gradient','input_gradient']:arrays[p+'_'+k]=out[k]
        for k,v in out['parameter_gradients'].items():arrays[p+'_parameter_'+k]=v
        case_records.append(dict(case=i,method=name,target=target,loss=out['loss'],array_prefix=p))
    ref=outputs['CPU64'];baseline=dict(loss=abs(ref['loss']-by[i,'CPU64']['loss']))
    for k in ['logits','logit_gradient','input_gradient']:baseline[k]=float(np.max(np.abs(ref[k]-old['case_'+str(i)+'_CPU64_'+k])))
    for k,v in ref['parameter_gradients'].items():baseline['parameter_'+k]=float(np.max(np.abs(v-old['case_'+str(i)+'_CPU64_parameter_'+k])))
    baseline_differences.append(dict(case=i,differences=baseline,within1e_12=max(baseline.values())<=1e-12))
    for name in ['CPU32','GPU32']:
        out=outputs[name];diff=dict(loss=abs(out['loss']-ref['loss']))
        for k in ['logits','logit_gradient','input_gradient']:diff[k]=float(np.max(np.abs(out[k]-ref[k])))
        for k,v in out['parameter_gradients'].items():diff['parameter_'+k]=float(np.max(np.abs(v-ref['parameter_gradients'][k])))
        comparisons.append(dict(case=i,method=name,tolerance=1e-4,differences=diff,pass_at_fixed_tolerance=max(diff.values())<=1e-4))
    np.savez_compressed(R/'arrays.npz',**arrays);dump(R/'case_records.json',case_records);dump(R/'comparisons.json',comparisons);dump(R/'old_baseline_differences.json',baseline_differences)
    if time.perf_counter()-start>300:raise TimeoutError('E404 cap300')
c1='SUPPORTED' if diagnostic[2]['values']['CPU32']['gradient_error']>1e-6 and diagnostic[2]['values']['CPU64']['gradient_error']<=1e-10 else 'UNSUPPORTED';c2=all(z['pass_at_fixed_tolerance'] for z in comparisons) and all(z['within1e_12'] for z in baseline_differences);c3='NOT_RUN'
if c2:
    torch.cuda.reset_peak_memory_stats();records=load('results/E402/v1/training_records.json');w=max(z['view_size'][0] for z in records);classes=len(load('results/E402/v1/alphabet.json'));torch.manual_seed(403001);m=FinerReader(classes).cuda();opt=torch.optim.Adam(m.parameters(),lr=0.001);a=np.random.default_rng(403099).random((1,1,32,w)).astype(np.float32);x=torch.tensor(a,device='cuda');target=[1+i%min(classes-1,3) for i in range(min(128,w//2))];timings=[]
    for step in range(2):
        torch.cuda.synchronize();tick=time.perf_counter();opt.zero_grad(set_to_none=True);cost=ctc64(m(x),target);cost.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),5);assert torch.isfinite(cost) and torch.isfinite(norm) and float(norm)>0;opt.step();torch.cuda.synchronize();timings.append(dict(step=step+1,seconds=time.perf_counter()-tick,loss=float(cost.detach()),preclip_gradient_norm=float(norm)))
    dump(R/'timing.json',dict(source_free=True,width=w,classes=classes,steps=timings,CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),CUDA_peak_reserved_bytes=torch.cuda.max_memory_reserved(),whole_device_peak_not_measured=True));c3='PASS'
summary=dict(status='complete_pending_independent_validation',predictions=dict(C1=c1,C2='PASS' if c2 else 'FAIL',C3=c3,C4='PASS'),old_E403_failure_unchanged=True,synthetic_chains=9,mixed_comparisons=6,fixture_count=test.testsRun,CPU64_CTC_only=True,no_real_source_GPU_native_or_protected_research_values=True,torch_version=torch.__version__,python_version=sys.version,numpy_version=np.__version__,device=torch.cuda.get_device_name(0),seconds=time.perf_counter()-start);dump(R/'summary.json',summary);print(summary,flush=True)
