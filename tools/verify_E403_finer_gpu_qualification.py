from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.ctc_numpy import loss_gradient
reg=load('data/metadata/E403_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E403/v1');records=load('results/E402/v1/training_records.json');geometry=load(R/'geometry.json');assert len(geometry)==len(records)==32
for z,g in zip(records,geometry):
    target=z['target_codepoints'];minimum=len(target)+sum(x==y for x,y in zip(target,target[1:]));assert g['minimum_T']==minimum and g['finer_T']==z['view_size'][0] and g['finer_feasible']==(len(target)>0 and g['finer_T']>=minimum) and g['old_status']==z['status']
arrays=dict(np.load(R/'chain_arrays.npz'));cases=load(R/'case_records.json');by={(z['case'],z['method']):z for z in cases};assert len(cases)==9;max_ctc_difference=0.
for z in cases:
    prefix=z['array_prefix'];a=arrays[prefix+'_logits'];loss,grad=loss_gradient(a,z['target']);d=max(abs(loss/max(1,len(z['target']))-z['loss']),float(np.max(np.abs(grad/max(1,len(z['target']))-arrays[prefix+'_logit_gradient']))));tol=1e-4 if z['method']=='GPU32' else 1e-10;assert d<=tol;max_ctc_difference=max(max_ctc_difference,d)
cmp=load(R/'comparisons.json');assert len(cmp)==6
for z in cmp:
    ref=by[z['case'],'CPU64'];other=by[z['case'],z['method']];p,q=ref['array_prefix'],other['array_prefix'];expected=dict(loss=abs(ref['loss']-other['loss']))
    for name in ['logits','logit_gradient','input_gradient']:expected[name]=float(np.max(np.abs(arrays[p+'_'+name]-arrays[q+'_'+name])))
    for key in arrays:
        if key.startswith(p+'_parameter_'):name=key[len(p+'_parameter_'):];expected['parameter_'+name]=float(np.max(np.abs(arrays[key]-arrays[q+'_parameter_'+name])))
    assert expected==z['differences'] and z['pass_at_fixed_tolerance']==(max(expected.values())<=z['tolerance'])
timing=load(R/'timing.json');assert len(timing['steps'])==2 and timing['source_free'] and all(z['seconds']>0 and z['preclip_gradient_norm']>0 for z in timing['steps']);summary=load(R/'summary.json');assert summary['predictions']==dict(H1='PASS',H2='PASS',H3='PASS',H4='PASS')
dump(R/'independent_validation.json',dict(status='pass',geometry_records=32,synthetic_chains=9,GPU_comparisons=6,all_saved_cross_device_maxima_exact=True,all_losses_logit_gradients_independently_recomputed=True,maximum_CPU_CTC_difference=max_ctc_difference,predictions=summary['predictions'],no_real_source_GPU_or_native_or_protected_research_values=True,old_E402_failure_unchanged=True));print(dict(status='pass',geometry_records=32,synthetic_chains=9,GPU_comparisons=6,max_CTC_difference=max_ctc_difference))
