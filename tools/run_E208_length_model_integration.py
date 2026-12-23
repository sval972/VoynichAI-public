from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.local_pixel_reader import optimizer,update as oldupdate
from src.imaging.ctc_expected_length import combined_objective,expected_collapsed_length
from src.imaging.expected_length_update import update_length
from src.imaging.native_checkpoint_io import native_verified_npz
from tools.E190_pixel_geometry_helpers import checkpoint_arrays
from tools.E208_length_integration_helpers import cases
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E208/v1');r=load('data/metadata/E208_preregistration.json');assert not (O/'cases.json').exists() and all(sha(x)==h for x,h in r['code'].items());assert sha(r['protocol'])==r['sha256'];configure(torch);q=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_expected_length','tests.test_expected_length_update'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 23 tests' in q.stderr;start=time.perf_counter();rows=cases();dump(O/'cases.json',rows);points=[]
for row in rows:
 X=torch.tensor(row['input'],dtype=torch.float32,device='cuda')
 for w in (0.,.25):
  m=ContextPixelReader('wide',191003).cuda();z=m(X);loss=combined_objective(z,row['target'],w);loss.backward();grad={k:p.grad.detach().cpu().numpy().tolist() for k,p in m.named_parameters()};norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in m.parameters())).detach().cpu());points.append(dict(id=row['id'],weight=w,logits=z.detach().cpu().numpy().tolist(),loss=float(loss),norm=norm,parameter_gradients=grad));del m,z,loss
dump(O/'fresh_gradient_points.json',points);models={a:ContextPixelReader('wide',191003).cuda() for a in ('zero','length','oldzero')};opts={a:optimizer(m.parameters()) for a,m in models.items()};native_verified_npz(O/'checkpoints/cycle_000.npz',checkpoint_arrays(models,opts));updates=[]
for cycle in range(1,21):
 for row in rows:
  X=torch.tensor(row['input'],dtype=torch.float32,device='cuda')
  for a,w in (('zero',0.),('length',.25),('oldzero',None)):
   value,norm=oldupdate(models[a],opts[a],X,row['target']) if w is None else update_length(models[a],opts[a],X,row['target'],w);step=int(next(iter(opts[a].state.values()))['step']);updates.append(dict(cycle=cycle,id=row['id'],arm=a,step=step,loss=value,norm=norm))
 if cycle%5==0:native_verified_npz(O/f'checkpoints/cycle_{cycle:03d}.npz',checkpoint_arrays(models,opts))
dump(O/'updates.json',updates);outputs=[]
with torch.no_grad():
 for a in ('zero','length'):
  for row in rows:
   z=models[a](torch.tensor(row['input'],dtype=torch.float32,device='cuda'));outputs.append(dict(arm=a,id=row['id'],logits=z.cpu().numpy().tolist(),expected_length=float(expected_collapsed_length(z))))
dump(O/'endpoint_logits.json',outputs);dump(O/'summary.json',dict(fresh_gradient_points=16,cycles=20,updates=480,experimental_updates=320,oldzero_updates=160,states=5,endpoint_logits=16,fixture_tests=23,no_FIT_or_corpus=True,seconds=time.perf_counter()-start));print(load(O/'summary.json'))
