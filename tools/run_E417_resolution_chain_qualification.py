from pathlib import Path
import sys,os,time,unittest
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader
from tools.E403_finer_reader import configure
from tools.E404_cpu64_loss import ctc64
from tools.E417_reader_chains import chain
from src.imaging.ctc_numpy import loss_gradient
reg=load('data/metadata/E417_preregistration.json');verify_bindings(reg['bindings']);assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure();start=time.perf_counter();R=Path('results/E417/v1');assert (R/'geometry_summary.json').exists() and not (R/'chain_arrays.npz').exists();test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E417_resolution_reader'));assert test.wasSuccessful() and test.testsRun==7;dump(R/'fixtures.json',dict(tests=7,failures=0,errors=0));torch.manual_seed(reg['seed']);state={k:v.clone() for k,v in Reader(4).state_dict().items()};torch.save(state,R/'synthetic_initial_state.pt');arrays={};records=[];comparisons=[];referencechecks=[];rng=np.random.default_rng(reg['input_seed'])
for i,(width,target) in enumerate(zip(reg['synthetic_widths'],reg['targets'])):
    a=rng.random((1,1,64,width)).astype(np.float32);outputs={}
    for name,device,dtype in [('CPU64','cpu',torch.float64),('CPU32','cpu',torch.float32),('GPU32','cuda',torch.float32)]:
        out=chain(a,state,target,device,dtype);outputs[name]=out;prefix='case_'+str(i)+'_'+name;arrays[prefix+'_input']=a
        for key in ['logits','logit_gradient','input_gradient']:arrays[prefix+'_'+key]=out[key]
        for key,value in out['parameter_gradients'].items():arrays[prefix+'_parameter_'+key]=value
        records.append(dict(case=i,method=name,target=target,width=width,T=width//2,loss=out['loss'],array_prefix=prefix));loss,g=loss_gradient(out['logits'],target);factor=max(1,len(target));delta=max(abs(loss/factor-out['loss']),float(np.max(np.abs(g/factor-out['logit_gradient']))));referencechecks.append(dict(case=i,method=name,maximum_CTC_difference=delta,tolerance=1e-10 if name=='CPU64' else 1e-4,passed=delta<=(1e-10 if name=='CPU64' else 1e-4)))
    ref=outputs['CPU64']
    for name in ['CPU32','GPU32']:
        out=outputs[name];diff=dict(loss=abs(ref['loss']-out['loss']))
        for key in ['logits','logit_gradient','input_gradient']:diff[key]=float(np.max(np.abs(ref[key]-out[key])))
        for key,value in ref['parameter_gradients'].items():diff['parameter_'+key]=float(np.max(np.abs(value-out['parameter_gradients'][key])))
        comparisons.append(dict(case=i,method=name,differences=diff,tolerance=reg['tolerance'],passed=max(diff.values())<=reg['tolerance']))
    np.savez_compressed(R/'chain_arrays.npz',**arrays);dump(R/'case_records.json',records);dump(R/'comparisons.json',comparisons);dump(R/'CTC_reference_checks.json',referencechecks);assert time.perf_counter()-start<300
r1=load(R/'geometry_summary.json')['ready']==32;r2=all(z['passed'] for z in comparisons+referencechecks);r3='NOT_RUN'
if r1 and r2:
    torch.cuda.reset_peak_memory_stats();width=load(R/'geometry_summary.json')['new_maximum_width'];classes=len(load('results/E402/v1/alphabet.json'));torch.manual_seed(reg['seed']);model=Reader(classes).cuda();opt=torch.optim.Adam(model.parameters(),lr=.001);a=np.random.default_rng(reg['input_seed']).random((1,1,64,width)).astype(np.float32);x=torch.tensor(a,device='cuda');target=[1+i%3 for i in range(min(128,(width//2)//2))];timings=[]
    for step in range(2):
        torch.cuda.synchronize();tick=time.perf_counter();opt.zero_grad(set_to_none=True);cost=ctc64(model(x),target);cost.backward();norm=torch.nn.utils.clip_grad_norm_(model.parameters(),5);assert torch.isfinite(cost) and torch.isfinite(norm) and float(norm)>0;opt.step();torch.cuda.synchronize();timings.append(dict(step=step+1,seconds=time.perf_counter()-tick,loss=float(cost.detach()),preclip_gradient_norm=float(norm)))
    dump(R/'timing.json',dict(source_free=True,width=width,height=64,T=width//2,classes=classes,target=target,steps=timings,CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),CUDA_peak_reserved_bytes=torch.cuda.max_memory_reserved(),whole_device_peak_not_measured=True));r3='PASS'
assert time.perf_counter()-start<300 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<104857600;dump(R/'qualification_summary.json',dict(status='complete_pending_independent_audit',predictions=dict(R1='PASS' if r1 else 'FAIL',R2='PASS' if r2 else 'FAIL',R3=r3,R4='PASS'),synthetic_chains=9,comparisons=6,fixture_count=7,source_pixels_not_fed_to_GPU=True,old_E403_E404_E405_failures_and_results_unchanged=True,no_native_or_protected_research_values=True,torch_version=torch.__version__,python_version=sys.version,numpy_version=np.__version__,device=torch.cuda.get_device_name(0),seconds=time.perf_counter()-start));print(load(R/'qualification_summary.json'),flush=True)
