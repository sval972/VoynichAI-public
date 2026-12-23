from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.E190_pixel_geometry_helpers import dataset,input_tensor,ARMS,order
from src.imaging.local_pixel_reader import LocalReader,ctc_objective,optimizer
from src.imaging.local_pixel_replay import functional
from tools.run_positional_inventory import dump,sha
configure(torch);rows=dataset();B={z['id']:z for z in rows};X={(kind,z['id']):input_tensor(kind,z) for kind in ('coarse','pixel') for z in rows};M={a:LocalReader(k).cuda() for a,(k,_) in ARMS.items()};P={a:{k:torch.nn.Parameter(p.detach().clone()) for k,p in m.named_parameters()} for a,m in M.items()};A={a:optimizer(m.parameters()) for a,m in M.items()};Q={a:optimizer(p.values()) for a,p in P.items()};count=0

def diff(u,v):
 aa=u.detach().cpu().numpy();bb=v.detach().cpu().numpy();return dict(equal=bool(np.array_equal(aa,bb)),max_absolute=float(np.max(np.abs(aa.astype(float)-bb.astype(float)))),different_elements=int(np.count_nonzero(aa!=bb)),shape=list(aa.shape),stride_left=list(u.stride()),stride_right=list(v.stride()))
for n in range(1,3):
 for i in order(n):
  for a,(kind,geometry) in ARMS.items():
   real=B[f'FIT_variable_{i:03d}' if geometry=='mixed' and n%2==0 else f'FIT_{i:03d}'];blank=B[f"EMPTY_white_{len(real['X']):03d}"]
   for row in (real,blank):
    count+=1;A[a].zero_grad(set_to_none=True);Q[a].zero_grad(set_to_none=True);v=M[a](X[kind,row['id']]);w=functional(kind,X[kind,row['id']],P[a]);left=ctc_objective(v,row['target']);right=ctc_objective(w,row['target']);left.backward();right.backward();d={'logits':diff(v,w),'loss':diff(left,right)}
    for k,p in M[a].named_parameters():d['gradient_'+k]=diff(p.grad,P[a][k].grad)
    norms=[]
    for params,opt in [(dict(M[a].named_parameters()),A[a]),(P[a],Q[a])]:
     norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in params.values())).detach().cpu());norms.append(norm)
     if norm>5:
      for p in params.values():p.grad.mul_(5/norm)
     opt.step()
    for k,p in M[a].named_parameters():
     d['parameter_'+k]=diff(p,P[a][k]);d['Adam_m_'+k]=diff(A[a].state[p]['exp_avg'],Q[a].state[P[a][k]]['exp_avg']);d['Adam_v_'+k]=diff(A[a].state[p]['exp_avg_sq'],Q[a].state[P[a][k]]['exp_avg_sq'])
    if any(not z['equal'] for z in d.values()):
     out=dict(status='first_bitwise_discrepancy',round=n,index=i,arm=a,row=row['id'],update=count,norms=norms,comparisons=d,script_sha256=sha(__file__),original_acceptance_remains_failed=True);dump(Path('logs/research_continuation_to_5pct/E190_module_functional_first_gradient_discrepancy_v1.json'),out);print(json.dumps(out));sys.exit(0)
dump(Path('logs/research_continuation_to_5pct/E190_module_functional_first_gradient_discrepancy_v1.json'),dict(status='all_equal_in_bounded384updates',updates=count,script_sha256=sha(__file__),original_acceptance_remains_failed=True));print(count)
