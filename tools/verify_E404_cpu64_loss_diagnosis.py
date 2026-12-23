from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.ctc_numpy import loss_gradient
reg=load('data/metadata/E404_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E404/v1');a=dict(np.load(R/'arrays.npz'));old=dict(np.load('results/E403/v1/chain_arrays.npz'));diag=load(R/'same_input_diagnostics.json')
for z in diag:
    p='diagnostic_'+str(z['case']);logits=a[p+'_logits'];loss,g=loss_gradient(logits,z['target']);factor=max(1,len(z['target']));assert abs(loss/factor-z['reference_loss'])<=1e-12 and np.array_equal(g/factor,a[p+'_reference_gradient'])
    for name in ['CPU32','CPU64']:assert z['values'][name]['gradient_error']==float(np.max(np.abs(a[p+'_'+name+'_gradient']-g/factor)))
    if not z['target']:
        q=np.exp(logits-logits.max(1,keepdims=True));q/=q.sum(1,keepdims=True);q[:,0]-=1;assert np.max(np.abs(q-g))<=1e-10 and np.array_equal(q,a[p+'_analytic_gradient'])
cases=load(R/'case_records.json');by={(z['case'],z['method']):z for z in cases};cmp=load(R/'comparisons.json');baselines=load(R/'old_baseline_differences.json');assert len(cases)==9 and len(cmp)==6 and len(baselines)==3
max_ctc=0.
for z in cases:
    p=z['array_prefix'];loss,g=loss_gradient(a[p+'_logits'],z['target']);f=max(1,len(z['target']));delta=max(abs(loss/f-z['loss']),float(np.max(np.abs(g/f-a[p+'_logit_gradient']))));max_ctc=max(max_ctc,delta);assert delta<=1e-4 if z['method']!='CPU64' else delta<=1e-10
for z in cmp:
    p=by[z['case'],'CPU64']['array_prefix'];q=by[z['case'],z['method']]['array_prefix'];expected=dict(loss=abs(by[z['case'],'CPU64']['loss']-by[z['case'],z['method']]['loss']))
    for k in ['logits','logit_gradient','input_gradient']:expected[k]=float(np.max(np.abs(a[p+'_'+k]-a[q+'_'+k])))
    for key in a:
        if key.startswith(p+'_parameter_'):k=key[len(p+'_parameter_'):];expected['parameter_'+k]=float(np.max(np.abs(a[key]-a[q+'_parameter_'+k])))
    assert expected==z['differences'] and z['pass_at_fixed_tolerance']==(max(expected.values())<=1e-4)
for z in baselines:
    p='case_'+str(z['case'])+'_CPU64';oldloss=next(x['loss'] for x in load('results/E403/v1/case_records.json') if x['case']==z['case'] and x['method']=='CPU64');expected=dict(loss=abs(by[z['case'],'CPU64']['loss']-oldloss))
    for k in ['logits','logit_gradient','input_gradient']:expected[k]=float(np.max(np.abs(a[p+'_'+k]-old[p+'_'+k])))
    for key in old:
        if key.startswith(p+'_parameter_'):k=key[len(p+'_parameter_'):];expected['parameter_'+k]=float(np.max(np.abs(a[key]-old[key])))
    assert expected==z['differences'] and z['within1e_12']==(max(expected.values())<=1e-12)
pred=dict(C1='SUPPORTED' if diag[2]['values']['CPU32']['gradient_error']>1e-6 and diag[2]['values']['CPU64']['gradient_error']<=1e-10 else 'UNSUPPORTED',C2='PASS' if all(z['pass_at_fixed_tolerance'] for z in cmp) and all(z['within1e_12'] for z in baselines) else 'FAIL',C3='NOT_RUN',C4='PASS')
if pred['C2']=='PASS':
    t=load(R/'timing.json');assert t['source_free'] and len(t['steps'])==2 and all(z['seconds']>0 and z['preclip_gradient_norm']>0 for z in t['steps']);pred['C3']='PASS'
else:assert not (R/'timing.json').exists()
assert pred==load(R/'summary.json')['predictions'];dump(R/'independent_validation.json',dict(status='pass',predictions=pred,nine_chains_six_comparisons_and_same_input_diagnostics_recomputed=True,old_CPU64_baselines_rechecked=True,maximum_CTC_difference=max_ctc,old_E403_failure_not_regraded=True,no_reading_key_or_language_claim=True));print(dict(status='pass',predictions=pred,max_CTC_difference=max_ctc))
