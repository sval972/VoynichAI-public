from pathlib import Path
import sys,math,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from src.imaging.context_pixel_reader import functional_context
from src.imaging.context_pixel_replay import seed_parameters
from src.imaging.expected_length_replay import replay_length_update
from src.imaging.ctc_numpy import loss_gradient
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E208/v1');r=load('data/metadata/E208_preregistration.json');assert not (O/'validation.json').exists() and all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];configure(torch);start=time.perf_counter();q=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_expected_length','tests.test_expected_length_update'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 23 tests' in q.stderr;rows=load(O/'cases.json');points=load(O/'fresh_gradient_points.json');lossdiff=graddiff=normdiff=0.;pos=0

def seeded():return {k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in seed_parameters(191003).items()}
def count(a):
 b=a-a.max(1,keepdims=True);p=np.exp(b);p/=p.sum(1,keepdims=True);T,K=p.shape;e=sum(sum(p[t,k] for k in range(1,K)) for t in range(T))-sum(p[t,k]*p[t-1,k] for t in range(1,T) for k in range(1,K));d=np.zeros_like(p)
 for t in range(T):
  for k in range(1,K):d[t,k]=1-(p[t-1,k] if t else 0)-(p[t+1,k] if t+1<T else 0)
 return e,p*(d-(d*p).sum(1,keepdims=True))
for i,row in enumerate(rows):
 T=(8,12,16,20)[i//2];assert row['id']==f'generated_{i//2}_{i%2}' and row['T']==T and row['target']==([] if i%2==0 else [1,2,1])
 if i//2==0:a=np.full((32,2*T),.1)
 elif i//2==1:a=np.random.default_rng(208003).uniform(0,1,(32,2*T))
 elif i//2==2:a=np.zeros((32,2*T));a[:,2::6]=1
 else:a=np.tile(np.linspace(0,1,2*T),(32,1))
 np.testing.assert_array_equal(a[None,None],row['input']);X=torch.tensor(a[None,None],dtype=torch.float32,device='cuda')
 for w in (0.,.25):
  rec=points[pos];pos+=1;P=seeded();z=functional_context('wide',X,P);arr=z.detach().cpu().double().numpy();np.testing.assert_array_equal(arr,rec['logits']);target=row['target'];value,g=loss_gradient(arr,target);factor=1/len(target) if target else 4/T;value*=factor;g*=factor;e,eg=count(arr);value+=w*(e-len(target))**2/max(len(target),1)**2;g+=w*2*(e-len(target))/max(len(target),1)**2*eg;z.backward(torch.tensor(g,dtype=torch.float32,device='cuda'));delta=abs(value-rec['loss']);assert delta<=1e-12;lossdiff=max(lossdiff,delta);norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in P.values())).cpu());delta=abs(norm-rec['norm']);assert delta<=2e-6;normdiff=max(normdiff,delta)
  for k,p in P.items():delta=float(np.max(np.abs(p.grad.cpu().numpy()-rec['parameter_gradients'][k])));assert delta<=2e-6;graddiff=max(graddiff,delta);delta=float(np.max(np.abs(p.grad.cpu().numpy()*min(1,5/norm)-np.array(rec['parameter_gradients'][k])*min(1,5/rec['norm']))));assert delta<=2e-6
P={a:seeded() for a in ('zero','length')};A={a:torch.optim.Adam(P[a].values(),lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,fused=False,amsgrad=False) for a in P};checks=0;oldchecks=0

def checkpoint(cycle):
 global checks,oldchecks
 with np.load(O/f'checkpoints/cycle_{cycle:03d}.npz',allow_pickle=False) as z:
  for arm in P:
   for k,p in P[arm].items():prefix=arm+'_'+k.replace('.','_');st=A[arm].state.get(p,{});vals=dict(P=p.detach().cpu().numpy(),m=st['exp_avg'].cpu().numpy() if st else np.zeros_like(p.detach().cpu().numpy()),v=st['exp_avg_sq'].cpu().numpy() if st else np.zeros_like(p.detach().cpu().numpy()),steps=np.array(int(st['step']) if st else 0,dtype=np.int64))
   # Full dictionary check is deliberately nested by every parameter.
   for k,p in P[arm].items():
    prefix=arm+'_'+k.replace('.','_');st=A[arm].state.get(p,{});vals=dict(P=p.detach().cpu().numpy(),m=st['exp_avg'].cpu().numpy() if st else np.zeros_like(p.detach().cpu().numpy()),v=st['exp_avg_sq'].cpu().numpy() if st else np.zeros_like(p.detach().cpu().numpy()),steps=np.array(int(st['step']) if st else 0,dtype=np.int64))
    for suf,v in vals.items():np.testing.assert_array_equal(z[prefix+'_'+suf],v)
  for k in z.files:
   if k.startswith('zero_'):np.testing.assert_array_equal(z[k],z['old'+k]);oldchecks+=1
 checks+=1
checkpoint(0);updates=load(O/'updates.json');assert len(updates)==480;pos=0;total=0
for cycle in range(1,21):
 for row in rows:
  X=torch.tensor(row['input'],dtype=torch.float32,device='cuda');old=None
  for arm,w in (('zero',0.),('length',.25)):
   value,norm=replay_length_update(X,P[arm],A[arm],row['target'],w);rec=updates[pos];pos+=1;expected=dict(cycle=cycle,id=row['id'],arm=arm,step=int(next(iter(A[arm].state.values()))['step']),loss=value,norm=norm)
   if rec!=expected:
    dump(O/'replay_failure_v1.json',dict(status='fail',first_record_index=pos-1,recorded=rec,replayed=expected,loss_difference=value-rec['loss'],norm_difference=norm-rec['norm'],fresh_gradient_points_passed=16,maximum_fresh_loss_difference=lossdiff,maximum_fresh_gradient_difference=graddiff,maximum_fresh_norm_difference=normdiff,original_replay_sha256=sha('src/imaging/expected_length_replay.py'),production_objective_sha256=sha('src/imaging/ctc_expected_length.py'),production_and_outcomes_unchanged=True));raise AssertionError('Recorded exact replay failure')
   total+=1
   if arm=='zero':old=rec
  rec=updates[pos];pos+=1;assert rec=={**old,'arm':'oldzero'}
 if cycle%5==0:checkpoint(cycle)
for z in load(O/'endpoint_logits.json'):
 row=next(x for x in rows if x['id']==z['id']);X=torch.tensor(row['input'],dtype=torch.float32,device='cuda');a=functional_context('wide',X,P[z['arm']]).detach().cpu().double().numpy();np.testing.assert_array_equal(a,z['logits']);e,_=count(a);assert abs(e-z['expected_length'])<=1e-12
assert total==320 and checks==5;prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=23,fresh_parameter_gradient_points=16,maximum_loss_difference=lossdiff,maximum_complete_parameter_gradient_difference=graddiff,maximum_global_norm_difference=normdiff,bit_exact_experimental_updates=total,bit_exact_full_states=checks,bit_exact_oldzero_updates=160,bit_exact_oldzero_state_arrays=oldchecks,endpoint_logits=16,independent_NumPy_CTC_and_count_gradient=True,shared_Torch_CTC_count_arithmetic_for_replay=True,no_FIT_or_corpus=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start));print(load(O/'validation.json'))

