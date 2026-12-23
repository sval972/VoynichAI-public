from pathlib import Path
import sys,os,time,unittest
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E403_finer_reader import FinerReader,configure,chain
reg=load('data/metadata/E403_preregistration.json');verify_bindings(reg['bindings']);assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure();start=time.perf_counter()
R=Path('results/E403/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E403_finer_reader'));assert test.wasSuccessful();torch.manual_seed(403001)
records=load('results/E402/v1/training_records.json');geometry=[]
for z in records:
    w=z['view_size'][0];target=z['target_codepoints'];minimum=len(target)+sum(a==b for a,b in zip(target,target[1:]));geometry.append(dict(row_index=z['row_index'],old_status=z['status'],old_T=z['T'],finer_T=w,minimum_T=minimum,nonempty=bool(target),finer_feasible=bool(target) and w>=minimum,views_targets_unchanged=True))
dump(R/'geometry.json',geometry);arrays={};comparisons=[];case_records=[]
for i,(w,target) in enumerate([(17,[1,2]),(28,[1,1,2]),(41,[])]):
    rng=np.random.default_rng(403001+i);a=rng.random((1,1,32,w)).astype(np.float32);torch.manual_seed(403001);base=FinerReader(4);state=base.state_dict();outputs={}
    for name,device,dtype in [('CPU64','cpu',torch.float64),('GPU64','cuda',torch.float64),('GPU32','cuda',torch.float32)]:
        out=chain(a,state,target,device,dtype);outputs[name]=out;prefix='case_'+str(i)+'_'+name;arrays[prefix+'_input']=a
        for k in ['logits','logit_gradient','input_gradient']:arrays[prefix+'_'+k]=out[k]
        for k,v in out['parameter_gradients'].items():arrays[prefix+'_parameter_'+k]=v
        case_records.append(dict(case=i,method=name,target=target,width=w,loss=out['loss'],array_prefix=prefix))
    ref=outputs['CPU64']
    for name,tolerance in [('GPU64',1e-10),('GPU32',1e-4)]:
        out=outputs[name];differences=dict(loss=abs(out['loss']-ref['loss']))
        for k in ['logits','logit_gradient','input_gradient']:differences[k]=float(np.max(np.abs(out[k]-ref[k])))
        for k,v in out['parameter_gradients'].items():differences['parameter_'+k]=float(np.max(np.abs(v-ref['parameter_gradients'][k])))
        comparisons.append(dict(case=i,method=name,tolerance=tolerance,differences=differences,pass_at_fixed_tolerance=max(differences.values())<=tolerance))
    np.savez_compressed(R/'chain_arrays.npz',**arrays);dump(R/'case_records.json',case_records);dump(R/'comparisons.json',comparisons)
    if time.perf_counter()-start>300:raise TimeoutError('qualification cap300')
assert all(x['pass_at_fixed_tolerance'] for x in comparisons),'Frozen numeric tolerance failure; no precision rescue'
torch.cuda.reset_peak_memory_stats();classes=len(load('results/E402/v1/alphabet.json'));w=max(x['view_size'][0] for x in records);torch.manual_seed(403001);model=FinerReader(classes).cuda();opt=torch.optim.Adam(model.parameters(),lr=0.001);a=np.random.default_rng(403099).random((1,1,32,w)).astype(np.float32);x=torch.tensor(a,device='cuda');target=[1+i%min(classes-1,3) for i in range(min(128,w//2))];timings=[]
for step in range(2):
    torch.cuda.synchronize();tick=time.perf_counter();opt.zero_grad(set_to_none=True);logits=model(x);lp=logits.float().cpu().log_softmax(2);cost=torch.nn.functional.ctc_loss(lp,torch.tensor(target),torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/len(target);cost.backward();norm=torch.nn.utils.clip_grad_norm_(model.parameters(),5);assert torch.isfinite(cost) and torch.isfinite(norm) and float(norm)>0;opt.step();torch.cuda.synchronize();timings.append(dict(step=step+1,seconds=time.perf_counter()-tick,loss=float(cost.detach()),preclip_gradient_norm=float(norm)))
dump(R/'timing.json',dict(source_free=True,width=w,classes=classes,steps=timings,CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),CUDA_peak_reserved_bytes=torch.cuda.max_memory_reserved(),whole_device_peak_not_measured=True))
summary=dict(status='complete_pending_independent_validation',predictions=dict(H1='PASS' if all(z['finer_feasible'] for z in geometry) else 'FAIL',H2='PASS',H3='PASS',H4='PASS'),nominal_TRAIN_geometry_records=32,synthetic_full_chains=9,GPU_comparisons=6,fixture_tests=test.testsRun,torch_version=torch.__version__,torch_cuda_version=torch.version.cuda,python_version=sys.version,numpy_version=np.__version__,device=torch.cuda.get_device_name(0),GPU_CTC_used=False,no_real_source_pixels_fed_to_GPU=True,no_native_or_protected_research_values_used=True,no_learning_reading_or_generalization_result=True,seconds=time.perf_counter()-start);dump(R/'summary.json',summary);print(summary,flush=True)
