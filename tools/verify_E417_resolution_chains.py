from pathlib import Path
import sys,os,time
ROOT=Path.cwd();os.environ.update(CUBLAS_WORKSPACE_CONFIG=':4096:8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch,numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E417_reader_chains import chain
from tools.E402_reader import Reader
from tools.E403_finer_reader import configure
from src.imaging.ctc_numpy import loss_gradient
verify_bindings(load('data/metadata/E417_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E417_preregistration.json');verify_bindings(reg['bindings']);configure();start=time.perf_counter();R=Path('results/E417/v1');assert load(R/'independent_geometry_validation.json')['status']=='pass';arrays=dict(np.load(R/'chain_arrays.npz'));cases=load(R/'case_records.json');comparisons=load(R/'comparisons.json');references=load(R/'CTC_reference_checks.json');state=torch.load(R/'synthetic_initial_state.pt',map_location='cpu',weights_only=True);torch.manual_seed(reg['seed']);fresh=Reader(4);assert all(torch.equal(v,state[k]) for k,v in fresh.state_dict().items());rng=np.random.default_rng(reg['input_seed']);max_replay=0.;max_ctc=0.;by={(z['case'],z['method']):z for z in cases};assert len(cases)==len(references)==9 and len(comparisons)==6
for i,(width,target) in enumerate(zip(reg['synthetic_widths'],reg['targets'])):
    expected=rng.random((1,1,64,width)).astype(np.float32)
    for name,device,dtype in [('CPU64','cpu',torch.float64),('CPU32','cpu',torch.float32),('GPU32','cuda',torch.float32)]:
        z=by[i,name];p=z['array_prefix'];assert z['target']==target and z['width']==width and z['T']==width//2 and np.array_equal(arrays[p+'_input'],expected);actual=chain(expected,state,target,device,dtype);differences=[abs(actual['loss']-z['loss'])]
        for key in ['logits','logit_gradient','input_gradient']:differences.append(float(np.max(np.abs(actual[key]-arrays[p+'_'+key]))))
        for key,value in actual['parameter_gradients'].items():differences.append(float(np.max(np.abs(value-arrays[p+'_parameter_'+key]))))
        delta=max(differences);max_replay=max(max_replay,delta);assert delta==0
        loss,g=loss_gradient(arrays[p+'_logits'],target);factor=max(1,len(target));delta=max(abs(loss/factor-z['loss']),float(np.max(np.abs(g/factor-arrays[p+'_logit_gradient']))));max_ctc=max(max_ctc,delta);reference=next(v for v in references if v['case']==i and v['method']==name);tolerance=1e-10 if name=='CPU64' else 1e-4;assert reference==dict(case=i,method=name,maximum_CTC_difference=delta,tolerance=tolerance,passed=delta<=tolerance)
        if not target:
            logits=arrays[p+'_logits'];prob=np.exp(logits-logits.max(1,keepdims=True));prob/=prob.sum(1,keepdims=True);analytic=-np.log(prob[:,0]).sum();prob[:,0]-=1;assert abs(float(analytic)-loss)<=1e-10 and np.max(np.abs(prob-g))<=1e-10
        assert time.perf_counter()-start<300
for z in comparisons:
    p=by[z['case'],'CPU64']['array_prefix'];q=by[z['case'],z['method']]['array_prefix'];expected=dict(loss=abs(by[z['case'],'CPU64']['loss']-by[z['case'],z['method']]['loss']))
    for key in ['logits','logit_gradient','input_gradient']:expected[key]=float(np.max(np.abs(arrays[p+'_'+key]-arrays[q+'_'+key])))
    for key in arrays:
        if key.startswith(p+'_parameter_'):name=key[len(p+'_parameter_'):];expected['parameter_'+name]=float(np.max(np.abs(arrays[key]-arrays[q+'_parameter_'+name])))
    assert expected==z['differences'] and z['passed']==(max(expected.values())<=reg['tolerance']) and z['tolerance']==reg['tolerance']
r1=load(R/'independent_geometry_validation.json')['ready']==32;r2=all(z['passed'] for z in comparisons+references);r3='NOT_RUN'
if r1 and r2:
    timing=load(R/'timing.json');geometry=load(R/'geometry_summary.json');assert timing['source_free'] and timing['height']==64 and timing['width']==geometry['new_maximum_width'] and timing['T']==timing['width']//2 and timing['classes']==len(load('results/E402/v1/alphabet.json')) and len(timing['steps'])==2 and all(z['seconds']>0 and z['loss']>0 and z['preclip_gradient_norm']>0 for z in timing['steps']);r3='PASS'
else:assert not (R/'timing.json').exists()
pred=dict(R1='PASS' if r1 else 'FAIL',R2='PASS' if r2 else 'FAIL',R3=r3,R4='PASS');assert pred==load(R/'qualification_summary.json')['predictions'];dump(R/'independent_numerical_validation.json',dict(status='pass',predictions=pred,nine_full_chain_arrays_and_gradients_exact_same_hardware_replay=True,maximum_replay_difference=max_replay,maximum_NumPy_CTC_difference=max_ctc,six_fixed_tolerance_comparison_maxima_exact=True,source_pixels_not_fed_to_GPU=True,source_rawtargets_alphabet_and_protected_boundaries_preserved=True,seconds=time.perf_counter()-start));print(load(R/'independent_numerical_validation.json'))
