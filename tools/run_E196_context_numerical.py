from pathlib import Path
import sys,time,json,math
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.context_pixel_reference import chain_reference
from src.imaging.local_pixel_reader import ctc_objective,optimizer,update
from src.imaging.native_checkpoint_io import native_verified_npz
from tools.E190_pixel_geometry_helpers import checkpoint_arrays
O=Path('results/E196/v1');r=load('data/metadata/E196_preregistration.json');assert not (O/'point_records.json').exists();start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];configure(torch);targets={8:[2,2],34:[2,3,3,4],338:[2,3,4]*13};inputs={W:np.ascontiguousarray(np.random.default_rng(196001+W).uniform(0,1,(1,1,32,W))) for W in targets};points=[(c,W,k) for c in ('near','wide') for W in targets for k in ('positive','empty')];refs={};CPU=[];directions=[];P0=None

def actual_case(context,W,target,device,dtype):
 m=ContextPixelReader(context).to(device=device,dtype=dtype);x=torch.tensor(inputs[W],dtype=dtype,device=device,requires_grad=True);a=m(x);v=ctc_objective(a,target);v.backward();arrays=dict(logits=a.detach().cpu().numpy().copy(),input_gradient=x.grad.detach().cpu().numpy().copy());arrays.update({'gradient_'+k.replace('.','_'):p.grad.detach().cpu().numpy().copy() for k,p in m.named_parameters()});return float(v.detach()),arrays,{k:np.array(p.detach().cpu().numpy(),dtype=np.float64,order='C',copy=True) for k,p in m.named_parameters()}
def reference_arrays(z):return dict(logits=z['logits'],input_gradient=z['input_gradient'],**{'gradient_'+k.replace('.','_'):v for k,v in z['gradients'].items()})
def cap():
 if time.perf_counter()-start>900:dump(O/'incomplete.json',dict(reason='900second_operational_cap',seconds=time.perf_counter()-start));raise RuntimeError('Qualification incomplete; noPASS')
for i,(c,W,kind) in enumerate(points):
 target=targets[W] if kind=='positive' else [];loss,actual,P=actual_case(c,W,target,'cpu',torch.float64)
 if P0 is None:P0=P
 else:assert all(np.array_equal(P[k],P0[k]) for k in P)
 z=chain_reference(c,inputs[W],P,target);ref=reference_arrays(z);delta=max([abs(loss-z['loss'])]+[float(np.max(np.abs(actual[k]-ref[k]))) for k in ref]);native_verified_npz(O/f'point_{i:02d}_cpu.npz',{'source_input':inputs[W],**{'reference_'+k:v for k,v in ref.items()},**{'actual_'+k:v for k,v in actual.items()}});rec=dict(index=i,context=c,width=W,target_kind=kind,target=target,frames=W//2,CPU_double_loss=loss,reference_loss=z['loss'],maximum_double_difference=delta);CPU.append(rec);dump(O/'CPU_progress.json',dict(completed_points=len(CPU),records=CPU));assert delta<=1e-10;refs[i]=ref
 for d in range(4):
  rng=np.random.default_rng(196100+100*i+d);V={k:rng.normal(size=P[k].shape) if d<2 else np.zeros_like(P[k]) for k in sorted(P)};dx=rng.normal(size=inputs[W].shape) if d>=2 else np.zeros_like(inputs[W]);norm=math.sqrt(sum(float(np.sum(v*v)) for v in V.values())+float(np.sum(dx*dx)));V={k:v/norm for k,v in V.items()};dx/=norm;eps=1e-6;plus=chain_reference(c,inputs[W]+eps*dx,{k:P[k]+eps*V[k] for k in P},target)['loss'];minus=chain_reference(c,inputs[W]-eps*dx,{k:P[k]-eps*V[k] for k in P},target)['loss'];analytic=sum(float(np.sum(z['gradients'][k]*V[k])) for k in sorted(P))+float(np.sum(z['input_gradient']*dx));numeric=(plus-minus)/(2*eps);error=abs(analytic-numeric)/(1+abs(analytic));directions.append(dict(point=i,direction=d,kind='parameter' if d<2 else 'input',analytic=analytic,numeric=numeric,scaled_error=error));assert error<=1e-6
 print(dict(phase='CPU_double',completed_points=i+1,finite_directions=len(directions),seconds=time.perf_counter()-start),flush=True);cap()
native_verified_npz(O/'initial_parameters.npz',{k.replace('.','_'):v for k,v in P0.items()});dump(O/'finite_directions.json',directions);assert len(CPU)==12 and len(directions)==48;print(dict(phase='GPU_float32_begins',CPU_double_complete=True),flush=True);torch.cuda.reset_peak_memory_stats();GPU=[]
for i,(c,W,kind) in enumerate(points):
 target=targets[W] if kind=='positive' else [];loss,actual,P=actual_case(c,W,target,'cuda',torch.float32);delta=max([abs(loss-CPU[i]['reference_loss'])]+[float(np.max(np.abs(actual[k].astype(float)-refs[i][k]))) for k in refs[i]]);native_verified_npz(O/f'point_{i:02d}_gpu.npz',actual);GPU.append(dict(index=i,GPU_float32_loss=loss,maximum_float32_difference=delta));dump(O/'GPU_progress.json',dict(completed_points=len(GPU),records=GPU));assert delta<=1e-5;cap()
M={f'{c}_W{W}':ContextPixelReader(c).to('cuda') for c in ('near','wide') for W in targets};A={k:optimizer(m.parameters()) for k,m in M.items()};native_verified_npz(O/'trajectory_0.npz',checkpoint_arrays(M,A));updates=[]
for step in range(1,4):
 for name,m in M.items():
  c,Wstr=name.split('_W');W=int(Wstr);target=[] if step==2 else targets[W];X=torch.tensor(inputs[W],dtype=torch.float32,device='cuda');loss,norm=update(m,A[name],X,target);updates.append(dict(model=name,step=step,target=target,loss=loss,unclipped_gradient_norm=norm))
 native_verified_npz(O/f'trajectory_{step}.npz',checkpoint_arrays(M,A));cap()
dump(O/'qualification_updates.json',updates);dump(O/'point_records.json',dict(CPU=CPU,GPU=GPU));dump(O/'summary.json',dict(status='complete_pending_independent_verification',double_points=len(CPU),float32_GPU_points=len(GPU),finite_directions=len(directions),maximum_double_difference=max(z['maximum_double_difference'] for z in CPU),maximum_float32_difference=max(z['maximum_float32_difference'] for z in GPU),maximum_finite_direction_error=max(z['scaled_error'] for z in directions),qualification_optimizer_updates=len(updates),full_global_trajectory_states=4,parameter_count_per_model=7696,near_horizontal_span=7,wide_horizontal_span=15,source_free_only=True,CPU_CTC_only=True,historical_native_heldout_exposed=False,peak_allocated_CUDA_bytes=torch.cuda.max_memory_allocated(),seconds=time.perf_counter()-start));print(load(O/'summary.json'))
