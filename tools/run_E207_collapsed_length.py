from pathlib import Path
import sys,time,json,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha
from src.imaging.ctc_expected_length import expected_collapsed_length as E,length_penalty as P,combined_objective as C
torch.set_num_threads(1);O=Path('results/E207/v1');r=load('data/metadata/E207_preregistration.json');assert not (O/'short_cases.json').exists();assert all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];start=time.perf_counter();q=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_expected_length'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 15 tests' in q.stderr;dump(O/'fixture_run.json',dict(returncode=q.returncode,stdout=q.stdout,stderr=q.stderr));cases=[]
for T in range(1,6):
 for seed in range(207003,207009):
  a=np.random.default_rng(seed+100*T).normal(0,2,(T,3));z=torch.tensor(a,dtype=torch.float64,requires_grad=True);e=E(z);g=torch.autograd.grad(e,z)[0].numpy();n=min(T,2);v=P(z,n);pg=torch.autograd.grad(v,z)[0].numpy();directions=[]
  for j in range(2):
   d=np.random.default_rng(seed+10000*j+T).normal(size=a.shape);d/=np.linalg.norm(d);h=1e-6;finite=(float(P(torch.tensor(a+h*d),n))-float(P(torch.tensor(a-h*d),n)))/(2*h);directions.append(dict(direction=d.tolist(),central_difference=finite,autograd=float(np.sum(pg*d))))
  cases.append(dict(T=T,seed=seed,logits=a.tolist(),target_length=n,expected_length=float(e),length_gradient=g.tolist(),penalty=float(v),penalty_gradient=pg.tolist(),directions=directions))
dump(O/'short_cases.json',cases);long=[]
for T in (8,32,128):
 a=np.random.default_rng(207003+T).normal(0,2,(T,32));z=torch.tensor(a,dtype=torch.float64,requires_grad=True);e=E(z);g=torch.autograd.grad(e,z)[0].numpy();f=torch.tensor(a,dtype=torch.float32,device='cuda',requires_grad=True);ge=E(f);gg=torch.autograd.grad(ge,f)[0].cpu().numpy();long.append(dict(T=T,logits=a.tolist(),expected_length=float(e),gradient=g.tolist(),GPU_float32_input_CPUdouble_expected_length=float(ge),GPU_float32_input_gradient=gg.tolist(),scalar_difference=abs(float(ge)-float(e)),gradient_difference=float(np.max(np.abs(gg-g)))))
dump(O/'long_cases.json',long);integration=[]
for target in ([],[1],[1,1],[1,2]):
 a=np.random.default_rng(207003+len(target)).normal(size=(4,3));z=torch.tensor(a,dtype=torch.float64,requires_grad=True);o=C(z,target,0);n=C(z,target,.25);og=torch.autograd.grad(o,z,retain_graph=True)[0];ng=torch.autograd.grad(n,z)[0];integration.append(dict(logits=a.tolist(),target=target,old_CTC=float(o),combined=float(n),old_gradient=og.numpy().tolist(),combined_gradient=ng.numpy().tolist()))
dump(O/'integration_cases.json',integration);dump(O/'summary.json',dict(short_cases=len(cases),long_cases=len(long),integration_cases=len(integration),fixture_tests=15,generating_paths_expected=2178,weight=.25,means_not_output_guarantee=True,no_corpus_or_FIT_used=True,seconds=time.perf_counter()-start));print(load(O/'summary.json'),flush=True)
