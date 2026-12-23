from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.ctc_numpy import loss_gradient
verify_bindings(load('data/metadata/E403_negative_audit_freeze_v2.json')['bindings']);reg=load('data/metadata/E403_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E403/v1');records=load('results/E402/v1/training_records.json');geometry=load(R/'geometry.json');assert len(records)==len(geometry)==32
for z,g in zip(records,geometry):
    cp=z['target_codepoints'];minimum=len(cp)+sum(a==b for a,b in zip(cp,cp[1:]));assert g['minimum_T']==minimum and g['finer_T']==z['view_size'][0] and g['finer_feasible']==(len(cp)>0 and g['finer_T']>=minimum) and g['old_status']==z['status']
arrays=dict(np.load(R/'chain_arrays.npz'));cases=load(R/'case_records.json');by={(z['case'],z['method']):z for z in cases};assert len(cases)==9;local=[]
for z in cases:
    p=z['array_prefix'];loss,g=loss_gradient(arrays[p+'_logits'],z['target']);scale=max(1,len(z['target']));local.append(dict(case=z['case'],method=z['method'],loss_difference=abs(loss/scale-z['loss']),logit_gradient_difference=float(np.max(np.abs(g/scale-arrays[p+'_logit_gradient'])))))
comparisons=load(R/'comparisons.json');assert len(comparisons)==6
for z in comparisons:
    a,b=by[z['case'],'CPU64'],by[z['case'],z['method']];p,q=a['array_prefix'],b['array_prefix'];expected=dict(loss=abs(a['loss']-b['loss']))
    for k in ['logits','logit_gradient','input_gradient']:expected[k]=float(np.max(np.abs(arrays[p+'_'+k]-arrays[q+'_'+k])))
    for key in arrays:
        if key.startswith(p+'_parameter_'):k=key[len(p+'_parameter_'):];expected['parameter_'+k]=float(np.max(np.abs(arrays[key]-arrays[q+'_parameter_'+k])))
    assert expected==z['differences'] and z['pass_at_fixed_tolerance']==(max(expected.values())<=z['tolerance'])
failed=[dict(case=z['case'],method=z['method'],maximum_difference=max(z['differences'].values()),maximum_field=max(z['differences'],key=z['differences'].get),tolerance=z['tolerance']) for z in comparisons if not z['pass_at_fixed_tolerance']]
assert len(failed)==1 and failed[0]['case']==2 and failed[0]['method']=='GPU32';assert not (R/'timing.json').exists() and not (R/'summary.json').exists()
out=dict(status='pass',geometry_records=32,finer_feasible=sum(z['finer_feasible'] for z in geometry),synthetic_chains=9,GPU_comparisons=6,passed_comparisons=5,failed_comparisons=failed,all_saved_maxima_exactly_recomputed=True,local_CPU_CTC_diagnostics=local,predictions=dict(H1='PASS',H2='FAIL',H3='NOT_RUN',H4='PASS'),timing_and_long_training_not_run_after_failed_gate=True,original_positive_only_auditor_not_run_preserved=True,no_native_protected_or_real_source_GPU_use=True)
dump(R/'negative_independent_validation.json',out);print(dict(status='pass',predictions=out['predictions'],failed_comparisons=failed))
