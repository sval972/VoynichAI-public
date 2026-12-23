from pathlib import Path
import sys,ast
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
def write(p,t):
 q=Path(p);assert not q.exists(),p;q.write_text(t,encoding='utf8')
write('src/imaging/context_pixel_replay.py','''"""Separately orchestrated context reader objective and clipped Adam replay."""
import math
import torch
import torch.nn.functional as F
from src.imaging.context_pixel_reader import functional_context

def replay_context_update(context,X,P,A,target):
 target=list(target);T=X.shape[-1]//2
 if any(type(k) is not int or not 1<=k<32 for k in target) or T<len(target)+sum(a==b for a,b in zip(target,target[1:])):raise ValueError('Feasible bounded opaque sequence required')
 A.zero_grad(set_to_none=True);Z=functional_context(context,X,P).to('cpu',dtype=torch.float64);loss=F.ctc_loss(Z.log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.long),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T)
 if not torch.isfinite(loss):raise ValueError('Finite loss required')
 loss.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in P.values())).detach().cpu())
 if not math.isfinite(norm):raise ValueError('Finite gradient required')
 if norm>5:
  for p in P.values():p.grad.mul_(5/norm)
 A.step();return float(loss.detach()),norm

def seed_parameters(seed=190003):
 import numpy as np
 rng=np.random.default_rng(seed);P={}
 for n,inc,out in ((1,1,8),(2,8,16),(3,16,16)):
  P[f'conv{n}.weight']=rng.normal(0,1/math.sqrt(inc*9),(out,inc,3,3)).astype(np.float32);P[f'conv{n}.bias']=np.zeros(out,dtype=np.float32)
 P['head.weight']=rng.normal(0,1/math.sqrt(128),(32,128)).astype(np.float32);P['head.bias']=np.zeros(32,dtype=np.float32)
 return P
''')
write('tests/test_context_pixel_replay.py','''import unittest
import numpy as np
import torch
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.context_pixel_replay import replay_context_update,seed_parameters
from src.imaging.local_pixel_reader import optimizer,update
class Replay(unittest.TestCase):
 def test_full_CPU_double_updates(self):
  torch.set_num_threads(1)
  for context in ('near','wide'):
   M=ContextPixelReader(context,190003).double();P={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float64)) for k,v in seed_parameters().items()};A=optimizer(M.parameters());B=optimizer(P.values())
   for k,v in M.named_parameters():np.testing.assert_array_equal(v.detach().numpy(),P[k].detach().numpy())
   X=torch.tensor(np.random.default_rng(197001).uniform(0,1,(1,1,32,34)),dtype=torch.float64)
   for target in ([2,3,3,4],[]):
    a=update(M,A,X,target);b=replay_context_update(context,X,P,B,target);self.assertEqual(a,b)
    for k,v in M.named_parameters():
     np.testing.assert_array_equal(v.detach().numpy(),P[k].detach().numpy())
     for key in ('exp_avg','exp_avg_sq'):np.testing.assert_array_equal(A.state[v][key].numpy(),B.state[P[k]][key].numpy())
 def test_no_infeasible_silent_erasure(self):
  P={k:torch.nn.Parameter(torch.tensor(v)) for k,v in seed_parameters().items()};A=optimizer(P.values());X=torch.zeros((1,1,32,4))
  for target in ([2,2],[0],[32]):
   with self.assertRaises(ValueError):replay_context_update('wide',X,P,A,target)
''')
write('tools/E197_context_learning_helpers.py','''"""E197 frozen same-parameter context by geometry; reused source-free rows."""
from tools.E190_pixel_geometry_helpers import dataset,order,checkpoint_arrays
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.local_pixel_reader import pixels,optimizer
import torch
ARMS={'near_wide':('near','wide'),'near_mixed':('near','mixed'),'wide_wide':('wide','wide'),'wide_mixed':('wide','mixed')}
def input_tensor(context,row,device='cuda'):
 return torch.tensor(pixels(row['raster']),dtype=torch.float32,device=device)
def models():return {a:ContextPixelReader(c,190003).to('cuda',dtype=torch.float32) for a,(c,_) in ARMS.items()}
''')
t=Path('tools/run_E190_pixel_geometry_learning.py').read_text(encoding='utf-8-sig');t=t.replace('E190','E197').replace('from tools.E197_pixel_geometry_helpers','from tools.E197_context_learning_helpers');t=t.replace("for kind in ('coarse','pixel'):","for kind in ('near','wide'):");t=t.replace('fixed four-arm source-free geometry training','fixed same-parameter context by geometry training');t=t.replace('dict(arms=metrics,predictions=predictions,','dict(arms=metrics,predictions=predictions,context_parameter_count=7696,near_span=7,wide_span=15,initial_seed=190003,');write('tools/run_E197_context_learning.py',t)
t=Path('tools/verify_E190_pixel_geometry_learning_v2.py').read_text(encoding='utf-8-sig');t=t.replace('E190','E197').replace("validation_v2.json","validation.json");t=t.replace('from src.imaging.local_pixel_reader import LocalReader','from src.imaging.context_pixel_replay import replay_context_update,seed_parameters');t=t.replace('from src.imaging.local_pixel_replay import functional,replay_update','from src.imaging.context_pixel_reader import functional_context');t=t.replace("q=subprocess.run([sys.executable,'-m','unittest','tests.test_local_pixel_reader','tests.test_E197_pixel_contract','tests.test_pixel_chain_reference','tests.test_recurrent_numerical_audit','tests.test_torch_pixel_chain','tests.test_synthetic_symbol_lines'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 31 tests' in q.stderr;", "q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 41 tests' in q.stderr;")
t=t.replace("arms={'coarse_wide':('coarse','wide'),'coarse_mixed':('coarse','mixed'),'pixel_wide':('pixel','wide'),'pixel_mixed':('pixel','mixed')}","arms={'near_wide':('near','wide'),'near_mixed':('near','mixed'),'wide_wide':('wide','wide'),'wide_mixed':('wide','mixed')}")
t=t.replace("prototype=LocalReader(kind);P[arm]={k:torch.nn.Parameter(p.detach().clone().cuda()) for k,p in prototype.named_parameters()}","P[arm]={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in seed_parameters(190003).items()}")
t=t.replace("inputs['coarse',id]=torch.tensor(X,dtype=torch.float32,device='cuda');",'')
t=t.replace("inputs['pixel',id]", "inputs['near',id]")
t=t.replace("torch.tensor(pix,dtype=torch.float32,device='cuda')", "torch.tensor(pix,dtype=torch.float32,device='cuda');inputs['wide',id]=inputs['near',id]")
t=t.replace('replay_update(kind,','replay_context_update(kind,').replace('functional(kind,','functional_context(kind,').replace("for kind in ('coarse','pixel'):","for kind in ('near','wide'):")
t=t.replace('dict(arms=metrics,predictions=predictions,','dict(arms=metrics,predictions=predictions,context_parameter_count=7696,near_span=7,wide_span=15,initial_seed=190003,')
t=t.replace('fixture_tests=31','fixture_tests=41').replace("original_v1_replay_gate_failed_preserved=True,amendment='preserve_original_numpy_tensor_strides_in_reconstruction_no_tolerance_change',", "inherited_order_preserving_array_contract=True,independent_seed_generation=True,")
# A bit-exact near reproduction control is an additional registered check, not a selected endpoint.
anchor="dump(O/'validation.json'"
pos=t.index(anchor)
addition='''oldO=Path('results/E190/v1');baseline_updates=0;new_updates=[]
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf8') as f:new_updates=[json.loads(line) for line in f]
with gzip.open(oldO/'updates.jsonl.gz','rt',encoding='utf8') as f:
 old_updates=[json.loads(line) for line in f if json.loads(line)['arm'].startswith('pixel_')]
near_updates=[z for z in new_updates if z['arm'].startswith('near_')]
assert len(near_updates)==len(old_updates)==28800
for a,b in zip(near_updates,old_updates):
 b={**b,'arm':b['arm'].replace('pixel_','near_',1)};assert a==b;baseline_updates+=1
for n in range(0,301,20):
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as a,np.load(oldO/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as b:
  for key in a.files:
   if key.startswith('near_'):np.testing.assert_array_equal(a[key],b[key.replace('near_','pixel_',1)])
with np.load(O/'endpoint_emissions.npz',allow_pickle=False) as a,np.load(oldO/'endpoint_emissions.npz',allow_pickle=False) as b:
 for key in a.files:
  if key.startswith('near_'):np.testing.assert_array_equal(a[key],b[key.replace('near_','pixel_',1)])
'''
t=t[:pos]+addition+t[pos:];t=t.replace('independent_seed_generation=True,','independent_seed_generation=True,bit_exact_E190_near_reproduction_updates=baseline_updates,bit_exact_E190_near_reproduction_states=16,bit_exact_E190_near_reproduction_emissions=404,');write('tools/verify_E197_context_learning.py',t)
for p in ('src/imaging/context_pixel_replay.py','tests/test_context_pixel_replay.py','tools/E197_context_learning_helpers.py','tools/run_E197_context_learning.py','tools/verify_E197_context_learning.py'):ast.parse(Path(p).read_text(encoding='utf8'))
print('Prepared E197 code; unregistered/unrun')
