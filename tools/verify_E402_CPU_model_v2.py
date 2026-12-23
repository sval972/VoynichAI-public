from pathlib import Path
import sys,os,time
ROOT=Path.cwd();os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader
from src.imaging.ctc_numpy import loss_gradient,greedy_decode,edit_distance
verify_bindings(load('data/metadata/E402_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E402/v1');assert load(R/'source_independent_validation.json')['status']=='pass';torch.set_num_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(402001);start=time.perf_counter()
records=load(R/'training_records.json');alphabet=load(R/'alphabet.json');views=dict(np.load(R/'training_views.npz'));cps=load(R/'checkpoint_manifest.json');steps=load(R/'update_records.json');assert len(cps)==5 and [z['step'] for z in cps]==[0,4,8,12,16] and len(steps)==16
for z in cps:assert sha(z['path'])==z['sha256']
m=Reader(len(alphabet));opt=torch.optim.Adam(m.parameters(),lr=0.001);loaded={z['step']:torch.load(z['path'],map_location='cpu',weights_only=True) for z in cps}
assert all(torch.equal(v,loaded[0]['model'][k]) for k,v in m.state_dict().items())
inputs={z['row_index']:torch.from_numpy(1-views['row_'+str(z['row_index'])].astype(np.float32)/255)[None,None,:,:] for z in records if z['status']=='READY'}
for n,logged in enumerate(steps,1):
    z=records[(n-1)%4];assert logged['step']==n and logged['row_index']==z['row_index'];m.train();opt.zero_grad(set_to_none=True);logits=m(inputs[z['row_index']]);lp=logits.log_softmax(2);target=z['target_labels'];cost=torch.nn.functional.ctc_loss(lp,torch.tensor(target),torch.tensor([len(lp)]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)/len(target);cost.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),5);assert abs(float(cost.detach())-logged['loss_per_target'])<=1e-6 and abs(float(norm)-logged['preclip_gradient_norm'])<=1e-6;opt.step()
    if n in loaded:assert all(torch.equal(v,loaded[n]['model'][k]) for k,v in m.state_dict().items())
    if time.perf_counter()-start>300:raise TimeoutError('audit cap300')
recalc={};max_loss_difference=0.;max_logit_difference=0.
for stage,step in [('initial',0),('endpoint',16)]:
    m.load_state_dict(loaded[step]['model']);m.eval();saved=dict(np.load(R/(stage+'_logits.npz')));out=load(R/(stage+'_outputs.json'));assert len(out)==32
    with torch.no_grad():
        for z,r in zip(records,out):
            assert r['row_index']==z['row_index'] and r['status']==z['status']
            if z['status']!='READY':continue
            a=m(inputs[z['row_index']])[:,0,:].double().numpy();delta=float(np.max(np.abs(a-saved['row_'+str(z['row_index'])])));max_logit_difference=max(max_logit_difference,delta);assert delta<=1e-6
            ids=greedy_decode(a);cp=[alphabet[k] for k in ids];assert r['predicted_codepoints']==cp and r['target_codepoints']==z['target_codepoints'];assert r['edit_errors']==edit_distance(z['target_codepoints'],cp) and r['exact']==(cp==z['target_codepoints'])
            loss=loss_gradient(a,z['target_labels'])[0]/len(z['target_labels']);delta=abs(loss-r['CTC_loss_per_target']);max_loss_difference=max(max_loss_difference,delta);assert delta<=0.001
    ready=[z for z in out if z['status']=='READY'];total=sum(z['target_length'] for z in ready);errors=sum(z['edit_errors'] for z in ready);recalc[stage]=dict(nominal_lines=32,ready_lines=len(ready),target_codepoints=total,edit_errors=errors,CER=errors/total,exact_lines=sum(z['exact'] for z in ready),first4_mean_CTC_loss=sum(z['CTC_loss_per_target'] for z in ready[:4])/4)
summary=load(R/'summary.json');assert summary['initial']==recalc['initial'] and summary['endpoint']==recalc['endpoint'] and summary['parameter_count']==sum(p.numel() for p in m.parameters())
pred=dict(S1='PASS' if recalc['endpoint']['ready_lines']==32 else 'FAIL',S2='PASS',S3='PASS' if recalc['endpoint']['first4_mean_CTC_loss']<recalc['initial']['first4_mean_CTC_loss'] else 'FAIL',S4='PASS');assert pred==summary['predictions']
dump(R/'model_independent_validation.json',dict(status='pass',replayed_updates=16,all5_model_checkpoints_exact=True,endpoint_initial_logits_replayed=True,maximum_logit_difference=max_logit_difference,maximum_CPU_float32_to_NumPy_float64_CTC_per_target_difference=max_loss_difference,metrics=recalc,predictions=pred,training_only_no_generalization_or_translation=True,seconds=time.perf_counter()-start));print(dict(status='pass',replayed_updates=16,maximum_logit_difference=max_logit_difference,maximum_CTC_difference=max_loss_difference,predictions=pred,seconds=time.perf_counter()-start))
