from pathlib import Path
import sys,time,math,subprocess,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
import torch.nn.functional as F
from src.imaging.context_pixel_reference import chain_reference
from src.imaging.context_pixel_reader import functional_context
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E196/v1');assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists();r=load('data/metadata/E196_preregistration.json');start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];configure(torch);q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 20 tests' in q.stderr;prior=prior_checks();rng=np.random.default_rng(196003);P={}
for n,inc,out in ((1,1,8),(2,8,16),(3,16,16)):
 P[f'conv{n}.weight']=rng.normal(0,1/math.sqrt(inc*9),(out,inc,3,3)).astype(np.float32).astype(np.float64);P[f'conv{n}.bias']=np.zeros(out)
P['head.weight']=rng.normal(0,1/math.sqrt(128),(32,128)).astype(np.float32).astype(np.float64);P['head.bias']=np.zeros(32);initial=np.load(O/'initial_parameters.npz',allow_pickle=False);assert set(initial.files)=={k.replace('.','_') for k in P}
for k,v in P.items():np.testing.assert_array_equal(v,initial[k.replace('.','_')])
widths=(8,34,338);inputs={W:np.random.default_rng(196001+W).uniform(0,1,(1,1,32,W)) for W in widths};targets={8:[2,2],34:[2,3,3,4],338:[2,3,4]*13};records=load(O/'point_records.json');directions=load(O/'finite_directions.json');assert len(records['CPU'])==len(records['GPU'])==12 and len(directions)==48;maxdouble=maxgpu=maxfinite=0.;arrayschecked=0;dirpos=0

def objective(logits,target):
 T=logits.shape[0];assert T>=len(target)+sum(a==b for a,b in zip(target,target[1:]));return F.ctc_loss(logits.to('cpu',dtype=torch.float64).log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.long),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T)
for i,(context,W,kind) in enumerate(itertools.product(('near','wide'),widths,('positive','empty'))):
 target=targets[W] if kind=='positive' else [];ref=chain_reference(context,inputs[W],P,target);expected=dict(logits=ref['logits'],input_gradient=ref['input_gradient'],**{'gradient_'+k.replace('.','_'):v for k,v in ref['gradients'].items()});savedCPU=np.load(O/f'point_{i:02d}_cpu.npz',allow_pickle=False);np.testing.assert_array_equal(savedCPU['source_input'],inputs[W]);assert set(savedCPU.files)=={'source_input'}|{'reference_'+k for k in expected}|{'actual_'+k for k in expected}
 for k,v in expected.items():np.testing.assert_array_equal(v,savedCPU['reference_'+k]);arrayschecked+=1
 for device,dtype,tag in (('cpu',torch.float64,'CPU'),('cuda',torch.float32,'GPU')):
  parameters={k:torch.nn.Parameter(torch.tensor(v,dtype=dtype,device=device)) for k,v in P.items()};x=torch.tensor(inputs[W],dtype=dtype,device=device,requires_grad=True);z=functional_context(context,x,parameters);loss=objective(z,target);loss.backward();actual=dict(logits=z.detach().cpu().numpy(),input_gradient=x.grad.detach().cpu().numpy(),**{'gradient_'+k.replace('.','_'):p.grad.detach().cpu().numpy() for k,p in parameters.items()});archive=savedCPU if tag=='CPU' else np.load(O/f'point_{i:02d}_gpu.npz',allow_pickle=False);delta=max([abs(float(loss.detach())-ref['loss'])]+[float(np.max(np.abs(actual[k].astype(float)-expected[k]))) for k in expected]);tolerance=1e-10 if tag=='CPU' else 1e-5;assert delta<=tolerance
  for k,v in actual.items():np.testing.assert_array_equal(v,archive[('actual_' if tag=='CPU' else '')+k]);arrayschecked+=1
  row=records[tag][i]
  if tag=='CPU':assert row==dict(index=i,context=context,width=W,target_kind=kind,target=target,frames=W//2,CPU_double_loss=float(loss.detach()),reference_loss=ref['loss'],maximum_double_difference=delta);maxdouble=max(maxdouble,delta)
  else:assert row==dict(index=i,GPU_float32_loss=float(loss.detach()),maximum_float32_difference=delta);maxgpu=max(maxgpu,delta)
 for d in range(4):
  random=np.random.default_rng(196100+100*i+d);V={k:random.normal(size=P[k].shape) if d<2 else np.zeros_like(P[k]) for k in sorted(P)};dx=random.normal(size=inputs[W].shape) if d>=2 else np.zeros_like(inputs[W]);scale=math.sqrt(sum(float(np.sum(v*v)) for v in V.values())+float(np.sum(dx*dx)));dx=dx/scale;V={k:v/scale for k,v in V.items()};epsilon=1e-6;left=chain_reference(context,inputs[W]+epsilon*dx,{k:P[k]+epsilon*V[k] for k in P},target)['loss'];right=chain_reference(context,inputs[W]-epsilon*dx,{k:P[k]-epsilon*V[k] for k in P},target)['loss'];num=(left-right)/(2*epsilon);ana=sum(float(np.sum(ref['gradients'][k]*V[k])) for k in sorted(P))+float(np.sum(ref['input_gradient']*dx));error=abs(ana-num)/(1+abs(ana));assert error<=1e-6;assert directions[dirpos]==dict(point=i,direction=d,kind='parameter' if d<2 else 'input',analytic=ana,numeric=num,scaled_error=error);maxfinite=max(maxfinite,error);dirpos+=1
 print(dict(verified_point=i+1,arrays=arrayschecked,directions=dirpos,seconds=time.perf_counter()-start),flush=True)
models={f'{c}_W{W}':{k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in P.items()} for c in ('near','wide') for W in widths};optimizers={name:torch.optim.Adam(params.values(),lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,fused=False,amsgrad=False) for name,params in models.items()};updates=load(O/'qualification_updates.json');assert len(updates)==18

def check_state(step):
 ck=np.load(O/f'trajectory_{step}.npz',allow_pickle=False);keys=set()
 for name,params in models.items():
  for k,p in params.items():
   prefix=name+'_'+k.replace('.','_');state=optimizers[name].state.get(p,{});values=dict(P=p.detach().cpu().numpy(),m=state['exp_avg'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),v=state['exp_avg_sq'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),steps=np.array(int(state['step']) if state else 0,dtype=np.int64))
   for field,v in values.items():key=prefix+'_'+field;keys.add(key);np.testing.assert_array_equal(v,ck[key])
 assert set(ck.files)==keys
check_state(0);pos=0
for step in range(1,4):
 for name,params in models.items():
  c,Wstr=name.split('_W');W=int(Wstr);target=[] if step==2 else targets[W];optimizers[name].zero_grad(set_to_none=True);x=torch.tensor(inputs[W],dtype=torch.float32,device='cuda');value=objective(functional_context(c,x,params),target);value.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in params.values())).detach().cpu())
  if norm>5:
   for p in params.values():p.grad.mul_(5/norm)
  optimizers[name].step();assert updates[pos]==dict(model=name,step=step,target=target,loss=float(value.detach()),unclipped_gradient_norm=norm);pos+=1
 check_state(step)
s=load(O/'summary.json');assert s['double_points']==12 and s['float32_GPU_points']==12 and s['finite_directions']==48 and s['qualification_optimizer_updates']==18 and s['full_global_trajectory_states']==4 and s['parameter_count_per_model']==7696 and s['near_horizontal_span']==7 and s['wide_horizontal_span']==15 and s['source_free_only'] and s['CPU_CTC_only'] and not s['historical_native_heldout_exposed'];assert s['maximum_double_difference']==maxdouble and s['maximum_float32_difference']==maxgpu and s['maximum_finite_direction_error']==maxfinite;dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=20,independent_old_seed_parameters=7696,regenerated_input_widths=3,double_points_verified=12,float32_GPU_points_verified=12,arrays_verified=arrayschecked,finite_directions_verified=dirpos,bit_exact_qualification_updates=pos,bit_exact_global_states=4,maximum_double_difference=maxdouble,maximum_float32_difference=maxgpu,maximum_finite_direction_error=maxfinite,shared_recomputed_NumPy_reference_crosschecked_with_separate_Torch_graph=True,shared_Torch_Adam_for_state_replay=True,source_free_only=True,historical_native_heldout_exposed=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start));print(load(O/'validation.json'))
